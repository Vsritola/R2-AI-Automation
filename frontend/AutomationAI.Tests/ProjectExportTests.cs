using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using AutomationAI;
using Xunit;

namespace AutomationAI.Tests
{
    /// <summary>
    /// Pins <c>P7-A</c>: the round trip out of the workspace (record <c>0059</c>).
    ///
    /// The product works on its own copy (<c>0058</c> decision 3), so after an
    /// Apply the changed .TcPOU sits in the workspace and not in the directory the
    /// engineer opens in TwinCAT. Export is the way back, and it is the product's
    /// FIRST write outside its own directories - so everything protective about it
    /// is in the refusals and the confirmation, not in the copy loop. Every
    /// refusal is tested here before any write is exercised at all.
    ///
    /// Unlike <see cref="WorkspaceProjectsTests"/> nothing here mutates process
    /// environment variables: every static under test takes its roots as
    /// parameters, so this file is free of the cross-class interference that
    /// forced that one into a single class.
    /// </summary>
    public class ProjectExportTests : IDisposable
    {
        private static readonly DateTimeOffset Stamp =
            new DateTimeOffset(2026, 8, 18, 14, 30, 5, TimeSpan.Zero);

        private readonly string _temp;
        private readonly string _projectsRoot;
        private readonly string _dataDirectory;

        public ProjectExportTests()
        {
            _temp = Path.Combine(Path.GetTempPath(), "p7a-" + Path.GetRandomFileName());
            _projectsRoot = Path.Combine(_temp, "workspace", "projects");
            _dataDirectory = Path.Combine(_temp, "data");
            Directory.CreateDirectory(_projectsRoot);
            Directory.CreateDirectory(_dataDirectory);
        }

        public void Dispose()
        {
            DeleteTree(_temp);
            GC.SuppressFinalize(this);
        }

        // ---- refusal 4: no project chosen, or the workspace holds none ----

        [Theory]
        [InlineData("")]
        [InlineData("   ")]
        [InlineData(null)]
        public void Plan_RefusesWhenNoProjectIsChosen(string? blank)
        {
            string destination = MakeDirectory("out");

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan(blank!, _projectsRoot, destination, _dataDirectory, Stamp));

            Assert.Contains("No project", refused.Message);
        }

        [Fact]
        public void Plan_RefusesAProjectThatIsNotInTheWorkspace()
        {
            // The selector is built from ListProjects, but a stale selection
            // survives a project being removed under the launcher's feet.
            string destination = MakeDirectory("out");

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan("Ghost", _projectsRoot, destination, _dataDirectory, Stamp));

            Assert.Contains("Ghost", refused.Message);
            Assert.Contains("no longer in the workspace", refused.Message);
        }

        [Theory]
        [InlineData("..")]
        [InlineData(@"..\..\Windows")]
        [InlineData("sub/PlantLine")]
        [InlineData(@"C:\Windows")]
        public void Plan_RefusesAProjectNameThatTriesToEscapeTheWorkspace(string escaping)
        {
            // The static takes a NAME and derives the directory rather than
            // taking a directory, so no caller can hand it a path outside the
            // workspace at all. This asserts the derivation is guarded instead of
            // trusting the selector to only ever offer real names.
            string destination = MakeDirectory("out");

            Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan(escaping, _projectsRoot, destination, _dataDirectory, Stamp));
        }

        // ---- refusal 3: the destination is missing, or is not a directory ----

        [Theory]
        [InlineData("")]
        [InlineData("   ")]
        [InlineData(null)]
        public void Plan_RefusesWhenNoDestinationIsChosen(string? blank)
        {
            MakeProject("PlantLine");

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan("PlantLine", _projectsRoot, blank!, _dataDirectory, Stamp));

            Assert.Contains("No destination", refused.Message);
        }

        [Fact]
        public void Plan_RefusesADestinationThatDoesNotExist()
        {
            MakeProject("PlantLine");
            string missing = Path.Combine(_temp, "not-there");

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan("PlantLine", _projectsRoot, missing, _dataDirectory, Stamp));

            Assert.Contains("no longer exists", refused.Message);
        }

        [Fact]
        public void Plan_RefusesADestinationThatIsAFileNotAFolder()
        {
            MakeProject("PlantLine");
            string file = Path.Combine(_temp, "a-file.txt");
            File.WriteAllText(file, "not a folder");

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan("PlantLine", _projectsRoot, file, _dataDirectory, Stamp));

            Assert.Contains("not a folder", refused.Message);
        }

        // ---- refusals 1 and 2: containment, decided by ProjectImport.IsSameOrBeneath ----

        [Fact]
        public void Plan_RefusesADestinationInsideTheWorkspaceProjectsRoot()
        {
            MakeProject("PlantLine");
            string inside = Path.Combine(_projectsRoot, "SomewhereElse");
            Directory.CreateDirectory(inside);

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan("PlantLine", _projectsRoot, inside, _dataDirectory, Stamp));

            Assert.Contains("inside the product's own workspace", refused.Message);
        }

        [Fact]
        public void Plan_RefusesTheProjectsOwnDirectoryAsTheDestination()
        {
            // Exporting a project onto itself would back up every file only to
            // replace it with an identical copy: a no-op dressed as a destructive
            // act. The message must say which of the two containment cases fired
            // rather than the generic one, exactly as ProjectImport.Copy already
            // orders its own two overlapping refusals.
            string project = MakeProject("PlantLine");

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan("PlantLine", _projectsRoot, project, _dataDirectory, Stamp));

            Assert.Contains("the project's own folder", refused.Message);
        }

        [Fact]
        public void Plan_RefusesADestinationThatContainsTheProjectsOwnDirectory()
        {
            // The ancestor case, and it reaches OUTSIDE the projects root - the
            // workspace directory, %LOCALAPPDATA%\AutomationAI and C:\ are all
            // ancestors of the project and none of them is caught by the
            // inside-the-projects-root refusal.
            MakeProject("PlantLine");
            string ancestor = Path.Combine(_temp, "workspace");

            var refused = Assert.Throws<ProjectExportRefusedException>(
                () => ProjectExport.Plan("PlantLine", _projectsRoot, ancestor, _dataDirectory, Stamp));

            Assert.Contains("contains the product's own copy", refused.Message);
        }

        [Fact]
        public void Plan_DoesNotTreatASiblingPrefixAsContainment()
        {
            // 0059 decision 4 reuses ProjectImport.IsSameOrBeneath rather than
            // reimplementing containment, because two helpers ship two subtly
            // different answers. "workspaceX" is not inside "workspace" on the
            // export side either, and a wrong answer here would refuse an
            // innocent destination.
            MakeProject("PlantLine");
            string sibling = MakeDirectory("workspaceX");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, sibling, _dataDirectory, Stamp);

            Assert.Equal("PlantLine", plan.ProjectName);
            Assert.Equal(3, plan.ToCopy.Count);
        }

        // ---- what a plan says, and that it says it without writing ----

        [Fact]
        public void Plan_NamesWhatWouldBeCopiedAndWritesNothing()
        {
            MakeProject("PlantLine");
            string destination = MakeDirectory("out");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, destination, _dataDirectory, Stamp);

            Assert.Equal(
                new[] { "Globals.TcGVL", Path.Combine("POUs", "Main.TcPOU"), "Types.TcDUT" },
                plan.ToCopy.OrderBy(p => p, StringComparer.Ordinal).ToArray());
            Assert.Empty(plan.ToReplace);
            Assert.False(plan.RequiresConfirmation);

            // Nothing at all may reach the disk before the confirmation.
            Assert.Empty(Directory.GetFileSystemEntries(destination));
            Assert.False(Directory.Exists(plan.BackupDirectory));
        }

        [Fact]
        public void Plan_NamesTheFilesItWouldReplaceBeforeAnythingIsWritten()
        {
            MakeProject("PlantLine");
            string destination = MakeDirectory("out");
            Directory.CreateDirectory(Path.Combine(destination, "POUs"));
            File.WriteAllText(Path.Combine(destination, "POUs", "Main.TcPOU"), "<old/>");
            File.WriteAllText(Path.Combine(destination, "Types.TcDUT"), "<old/>");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, destination, _dataDirectory, Stamp);

            Assert.Equal(3, plan.ToCopy.Count);
            Assert.Equal(
                new[] { Path.Combine("POUs", "Main.TcPOU"), "Types.TcDUT" },
                plan.ToReplace.OrderBy(p => p, StringComparer.Ordinal).ToArray());
            Assert.True(plan.RequiresConfirmation);

            // The confirmation names them, and names where the originals go.
            Assert.Contains("Types.TcDUT", plan.ConfirmationText);
            Assert.Contains(Path.Combine("POUs", "Main.TcPOU"), plan.ConfirmationText);
            Assert.Contains(plan.BackupDirectory, plan.ConfirmationText);

            // And the destination is still exactly as it was.
            Assert.Equal("<old/>", File.ReadAllText(Path.Combine(destination, "Types.TcDUT")));
        }

        [Fact]
        public void Plan_EnumeratesExactlyWhatTheImporterWouldCopy()
        {
            // RE-SCOPED at P9-H2, not weakened: two limbs are asserted where one
            // was. 0076 decision 4 amends 0059 decision 3's "export and import
            // move the same set" - after DEF-57 they deliberately differ by the
            // two project files, so the property that survives is stated exactly:
            //
            //   1. the CONTAINER sets are identical - still pinned by running
            //      both walks over one tree rather than by trusting the shared
            //      constant, because the two walks are separate code; and
            //   2. the project files are IMPORT-ONLY.
            //
            // Limb 2 is a hazard, not a preference. A .tsproj in the workspace is
            // an input the product never modifies. Export replaces what it finds
            // in a directory the engineer chose, so carrying one back out would
            // overwrite their own project descriptor - possibly edited in TwinCAT
            // since the import - with a stale copy no generation ever touched.
            string source = Path.Combine(_temp, "Mixed");
            Directory.CreateDirectory(Path.Combine(source, "POUs"));
            File.WriteAllText(Path.Combine(source, "POUs", "Main.TcPOU"), "<pou/>");
            File.WriteAllText(Path.Combine(source, "Types.TcDUT"), "<dut/>");
            File.WriteAllText(Path.Combine(source, "Globals.TcGVL"), "<gvl/>");
            File.WriteAllText(Path.Combine(source, "notes.txt"), "no");
            File.WriteAllText(Path.Combine(source, "Mixed.tsproj"), "no");

            ProjectImportResult imported = ProjectImport.Copy(source, _projectsRoot);
            ProjectExportPlan plan = ProjectExport.Plan(
                "Mixed", _projectsRoot, MakeDirectory("out"), _dataDirectory, Stamp);

            bool IsProjectFile(string path) => ProjectImport.ProjectFileSuffixes.Any(
                s => string.Equals(Path.GetExtension(path), s, StringComparison.OrdinalIgnoreCase));

            string[] importedContainers = imported.Copied
                .Where(p => !IsProjectFile(p))
                .OrderBy(p => p, StringComparer.Ordinal)
                .ToArray();

            // Limb 1 - the sets a change can land in are the same both ways.
            Assert.Equal(
                importedContainers,
                plan.ToCopy.OrderBy(p => p, StringComparer.Ordinal).ToArray());

            // Limb 2 - and the divergence is deliberate, in one direction only.
            Assert.Contains(imported.Copied, IsProjectFile);
            Assert.DoesNotContain(plan.ToCopy, IsProjectFile);
            Assert.Contains(plan.Skipped, s => s.Contains("Mixed.tsproj"));
        }

        [Fact]
        public void Plan_SkipsWhatIsNotAContainerAndReportsIt()
        {
            string project = MakeProject("PlantLine");
            File.WriteAllText(Path.Combine(project, "stray.txt"), "not a container");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, MakeDirectory("out"), _dataDirectory, Stamp);

            Assert.Equal(3, plan.ToCopy.Count);
            Assert.Contains(plan.Skipped, s => s.Contains("stray.txt"));
        }

        [Fact]
        public void Plan_DoesNotFollowAJunctionOutOfTheWorkspaceCopy()
        {
            string project = MakeProject("PlantLine");
            string outside = Path.Combine(_temp, "outside");
            Directory.CreateDirectory(outside);
            File.WriteAllText(Path.Combine(outside, "Secret.TcPOU"), "<pou/>");

            string junction = Path.Combine(project, "escape");
            CreateJunction(junction, outside);
            Assert.True(
                (new DirectoryInfo(junction).Attributes & FileAttributes.ReparsePoint) != 0,
                "the fixture must actually be a reparse point or this proves nothing");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, MakeDirectory("out"), _dataDirectory, Stamp);

            Assert.Equal(3, plan.ToCopy.Count);
            Assert.Contains(plan.Skipped, s => s.Contains("symlink or junction"));
            Assert.DoesNotContain(plan.ToCopy, p => p.Contains("Secret.TcPOU"));
        }

        [Fact]
        public void Plan_DatesTheBackupDirectoryAndPutsItUnderTheDataDirectory()
        {
            // The backup is the export's OWN (0059 decision 4): apply.py's backup
            // covers the workspace copy and cannot reach a destination the
            // backend has never seen.
            MakeProject("PlantLine");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, MakeDirectory("out"), _dataDirectory, Stamp);

            Assert.True(ProjectImport.IsSameOrBeneath(plan.BackupDirectory, _dataDirectory));
            Assert.Contains("PlantLine", plan.BackupDirectory);
            Assert.Contains("20260818", plan.BackupDirectory);
        }

        // ---- the write, and its backup ----

        [Fact]
        public void Write_CopiesEveryContainerAndTheBytesMatchTheWorkspaceCopy()
        {
            string project = MakeProject("PlantLine");
            string destination = MakeDirectory("out");

            ProjectExportResult result = ProjectExport.Write(ProjectExport.Plan(
                "PlantLine", _projectsRoot, destination, _dataDirectory, Stamp));

            Assert.Equal(3, result.Copied.Count);
            Assert.Empty(result.Replaced);
            Assert.Equal(string.Empty, result.BackupDirectory);

            foreach (string relative in result.Copied)
            {
                Assert.Equal(
                    Digest(Path.Combine(project, relative)),
                    Digest(Path.Combine(destination, relative)));
            }

            // The project-relative tree shape survives. The backend records a
            // project-relative source_file, and the trip is only a round trip if
            // the engineer's tree comes back the shape it went out.
            Assert.True(File.Exists(Path.Combine(destination, "POUs", "Main.TcPOU")));
        }

        [Fact]
        public void Write_BacksUpEveryReplacedOriginalBeforeWritingOverIt()
        {
            MakeProject("PlantLine");
            string destination = MakeDirectory("out");
            Directory.CreateDirectory(Path.Combine(destination, "POUs"));
            File.WriteAllText(Path.Combine(destination, "POUs", "Main.TcPOU"), "<original-main/>");
            File.WriteAllText(Path.Combine(destination, "Types.TcDUT"), "<original-types/>");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, destination, _dataDirectory, Stamp);
            ProjectExportResult result = ProjectExport.Write(plan);

            Assert.Equal(2, result.Replaced.Count);
            Assert.Equal(plan.BackupDirectory, result.BackupDirectory);

            // Every replaced original is recoverable, byte for byte.
            Assert.Equal(
                "<original-main/>",
                File.ReadAllText(Path.Combine(result.BackupDirectory, "POUs", "Main.TcPOU")));
            Assert.Equal(
                "<original-types/>",
                File.ReadAllText(Path.Combine(result.BackupDirectory, "Types.TcDUT")));

            // And the destination now holds the workspace copy.
            Assert.Equal("<pou/>", File.ReadAllText(Path.Combine(destination, "POUs", "Main.TcPOU")));
        }

        [Fact]
        public void Write_TakesNoBackupWhenItReplacesNothing()
        {
            // An empty dated directory left behind by every clean export would
            // train the engineer to ignore the one that matters.
            MakeProject("PlantLine");

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, MakeDirectory("out"), _dataDirectory, Stamp);
            ProjectExport.Write(plan);

            Assert.False(Directory.Exists(plan.BackupDirectory));
        }

        [Fact]
        public void Write_LeavesTheWorkspaceCopyCompletelyUntouched()
        {
            string project = MakeProject("PlantLine");
            string destination = MakeDirectory("out");
            File.WriteAllText(Path.Combine(destination, "Types.TcDUT"), "<original/>");

            string[] before = Directory
                .GetFileSystemEntries(project, "*", SearchOption.AllDirectories)
                .OrderBy(p => p, StringComparer.Ordinal)
                .ToArray();
            DateTime stamp = File.GetLastWriteTimeUtc(Path.Combine(project, "Types.TcDUT"));

            ProjectExport.Write(ProjectExport.Plan(
                "PlantLine", _projectsRoot, destination, _dataDirectory, Stamp));

            Assert.Equal(
                before,
                Directory.GetFileSystemEntries(project, "*", SearchOption.AllDirectories)
                    .OrderBy(p => p, StringComparer.Ordinal)
                    .ToArray());
            Assert.Equal(stamp, File.GetLastWriteTimeUtc(Path.Combine(project, "Types.TcDUT")));
        }

        [Fact]
        public void Write_ReportsBothHalvesTheWayTheImporterDoes()
        {
            // 0058 decision 3 requirement 4. A silent partial result presents
            // later as a project that is not quite what the engineer expected.
            string project = MakeProject("PlantLine");
            File.WriteAllText(Path.Combine(project, "stray.txt"), "no");
            string destination = MakeDirectory("out");
            File.WriteAllText(Path.Combine(destination, "Types.TcDUT"), "<original/>");

            ProjectExportResult result = ProjectExport.Write(ProjectExport.Plan(
                "PlantLine", _projectsRoot, destination, _dataDirectory, Stamp));

            Assert.Contains("3 file(s) copied", result.Summary);
            Assert.Contains("1 replaced", result.Summary);
            Assert.Contains("1 skipped", result.Summary);
            Assert.Contains(result.BackupDirectory, result.Summary);
        }

        [Fact]
        public void Write_LeavesTheBackupCompleteWhenACopyFailsPartWayAndSaysSo()
        {
            // Follows write_into_project's honesty about best-effort rollback
            // (apply.py:531-536): this is NOT a transaction and must not claim to
            // be one. What it does guarantee is that every original it was going
            // to replace is already in the backup before the first byte is
            // written over anything.
            MakeProject("PlantLine");
            string destination = MakeDirectory("out");
            Directory.CreateDirectory(Path.Combine(destination, "POUs"));
            File.WriteAllText(Path.Combine(destination, "POUs", "Main.TcPOU"), "<original-main/>");
            File.WriteAllText(Path.Combine(destination, "Types.TcDUT"), "<original-types/>");
            File.WriteAllText(Path.Combine(destination, "Globals.TcGVL"), "<original-globals/>");

            // Read-only is what makes File.Copy(overwrite: true) throw on exactly
            // one of the three, so the failure lands part way through the loop.
            string blocked = Path.Combine(destination, "Types.TcDUT");
            File.SetAttributes(blocked, FileAttributes.ReadOnly);

            ProjectExportPlan plan = ProjectExport.Plan(
                "PlantLine", _projectsRoot, destination, _dataDirectory, Stamp);

            var interrupted = Assert.Throws<ProjectExportInterruptedException>(
                () => ProjectExport.Write(plan));

            File.SetAttributes(blocked, FileAttributes.Normal);

            Assert.Equal(plan.BackupDirectory, interrupted.BackupDirectory);
            Assert.Contains(plan.BackupDirectory, interrupted.Message);

            // The backup is COMPLETE even though the write is not.
            foreach (string relative in plan.ToReplace)
            {
                Assert.True(
                    File.Exists(Path.Combine(plan.BackupDirectory, relative)),
                    relative + " must be recoverable even though the export failed");
            }

            Assert.Equal(
                "<original-types/>",
                File.ReadAllText(Path.Combine(plan.BackupDirectory, "Types.TcDUT")));
        }

        // ---- fixtures ----

        private string MakeProject(string name)
        {
            string project = Path.Combine(_projectsRoot, name);
            Directory.CreateDirectory(Path.Combine(project, "POUs"));
            File.WriteAllText(Path.Combine(project, "POUs", "Main.TcPOU"), "<pou/>");
            File.WriteAllText(Path.Combine(project, "Types.TcDUT"), "<dut/>");
            File.WriteAllText(Path.Combine(project, "Globals.TcGVL"), "<gvl/>");
            return project;
        }

        private string MakeDirectory(string name)
        {
            string path = Path.Combine(_temp, name);
            Directory.CreateDirectory(path);
            return path;
        }

        private static string Digest(string path)
        {
            using var sha = SHA256.Create();
            return Convert.ToHexString(sha.ComputeHash(File.ReadAllBytes(path)));
        }

        /// <summary>
        /// Create an NTFS junction with <c>mklink /J</c>, which needs no special
        /// privilege - the same fixture <see cref="WorkspaceProjectsTests"/> uses,
        /// and for the same reason.
        /// </summary>
        private static void CreateJunction(string link, string target)
        {
            using var process = System.Diagnostics.Process.Start(
                new System.Diagnostics.ProcessStartInfo("cmd.exe")
                {
                    Arguments = "/c mklink /J \"" + link + "\" \"" + target + "\"",
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                });

            process!.WaitForExit();
        }

        /// <summary>
        /// Remove a fixture tree that may hold an NTFS junction or a read-only
        /// file. Junctions are unlinked with a NON-recursive delete so whatever
        /// they point at is left alone.
        /// </summary>
        private static void DeleteTree(string path)
        {
            if (!Directory.Exists(path))
            {
                return;
            }

            var here = new DirectoryInfo(path);

            foreach (FileInfo file in here.EnumerateFiles())
            {
                if ((file.Attributes & FileAttributes.ReadOnly) != 0)
                {
                    file.Attributes = FileAttributes.Normal;
                }
            }

            foreach (DirectoryInfo child in here.EnumerateDirectories())
            {
                if ((child.Attributes & FileAttributes.ReparsePoint) != 0)
                {
                    Directory.Delete(child.FullName, recursive: false);
                }
                else
                {
                    DeleteTree(child.FullName);
                }
            }

            Directory.Delete(path, recursive: true);
        }
    }
}
