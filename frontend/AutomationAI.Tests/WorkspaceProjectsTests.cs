using System;
using System.IO;
using System.Linq;
using AutomationAI;
using AutomationAI.Services;
using Xunit;

namespace AutomationAI.Tests
{
    /// <summary>
    /// Pins the DEF-45 fix: the installed product resolves a writable workspace,
    /// hands the backend a projects root inside it, and copies a chosen folder in
    /// without ever writing to the engineer's own directory.
    ///
    /// Every test here mutates process environment variables, so they all live in
    /// ONE class deliberately - xUnit parallelises across classes but never within
    /// one, and a sibling class flipping AUTOMATIONAI_WORKSPACE_DIR mid-assertion
    /// would produce a failure nobody could reproduce. Each test restores what it
    /// set in a finally block for the same reason.
    ///
    /// The override exists for exactly this: record 0058 decision 9 keeps it so
    /// the suite can run against a temporary directory instead of the developer's
    /// real profile, which is why AUTOMATIONAI_DATA_DIR has one too.
    /// </summary>
    public class WorkspaceProjectsTests : IDisposable
    {
        private readonly string _temp;
        private readonly string? _workspaceBefore;
        private readonly string? _projectsBefore;

        public WorkspaceProjectsTests()
        {
            _workspaceBefore = Environment.GetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable);
            _projectsBefore = Environment.GetEnvironmentVariable(
                BackendSupervisor.ProjectsDirectoryEnvironmentVariable);

            _temp = Path.Combine(Path.GetTempPath(), "p6e-" + Path.GetRandomFileName());
            Directory.CreateDirectory(_temp);
        }

        public void Dispose()
        {
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, _workspaceBefore);
            Environment.SetEnvironmentVariable(
                BackendSupervisor.ProjectsDirectoryEnvironmentVariable, _projectsBefore);

            DeleteTree(_temp);
        }

        /// <summary>
        /// Remove a fixture tree that may contain an NTFS junction.
        /// <c>Directory.Delete(recursive: true)</c> throws
        /// UnauthorizedAccessException on one, so each reparse point is unlinked
        /// first with a NON-recursive delete - which removes the link and leaves
        /// whatever it pointed at alone.
        /// </summary>
        private static void DeleteTree(string path)
        {
            if (!Directory.Exists(path))
            {
                return;
            }

            foreach (DirectoryInfo child in new DirectoryInfo(path).EnumerateDirectories())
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

        // ---- the resolver's three branches (0058 decision 9) ----

        [Fact]
        public void ResolveWorkspaceDirectory_HonoursTheOverride()
        {
            string chosen = Path.Combine(_temp, "chosen-workspace");
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, chosen);

            Assert.Equal(chosen, BackendSupervisor.ResolveWorkspaceDirectory());
        }

        [Theory]
        [InlineData(null)]
        [InlineData("")]
        [InlineData("   ")]
        public void ResolveWorkspaceDirectory_FallsBackToLocalAppDataWhenTheOverrideIsBlank(string? blank)
        {
            // Blank is not a choice. Treating "   " as an override would point the
            // backend at the process working directory and the failure would
            // surface as an unrelated ingest error much later.
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, blank);

            string resolved = BackendSupervisor.ResolveWorkspaceDirectory();

            Assert.Equal(
                Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "AutomationAI",
                    "workspace"),
                resolved);
        }

        [Fact]
        public void ResolveWorkspaceDirectory_IsASiblingOfTheDataDirectoryAndNotAChild()
        {
            // 0058 decision 2, and it is the load-bearing one. P6-C's
            // write-containment test asserts the backend writes nothing outside
            // the UNION of the data directory and the project directory. Nesting
            // the workspace inside the data directory would collapse that union
            // into a single term, and the test would keep passing while asserting
            // materially less - a containment test that cannot fail is the exact
            // shape of DEF-43, DEF-44 and DEF-45.
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, null);

            string workspace = BackendSupervisor.ResolveWorkspaceDirectory();
            string data = BackendSupervisor.ResolveDataDirectory();

            Assert.False(ProjectImport.IsSameOrBeneath(workspace, data));
            Assert.False(ProjectImport.IsSameOrBeneath(data, workspace));
            Assert.Equal(Path.GetDirectoryName(data), Path.GetDirectoryName(workspace));
        }

        [Fact]
        public void ResolveProjectsDirectory_SitsInsideTheWorkspace()
        {
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, _temp);

            string projects = BackendSupervisor.ResolveProjectsDirectory();

            Assert.Equal(Path.Combine(_temp, "projects"), projects);
            Assert.True(ProjectImport.IsSameOrBeneath(projects, _temp));
        }

        // ---- the working directory and the projects root are a matched pair ----

        [Fact]
        public void ResolveChildWorkingDirectory_FrozenWithNoRequestUsesTheWorkspaceAndCreatesIt()
        {
            // The whole of DEF-45 in one assertion. Before this, a frozen backend
            // with no working directory named landed in {app}\backend - the
            // read-only install payload - and could not hold a project at all.
            string workspace = Path.Combine(_temp, "ws");
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, workspace);

            string? resolved = BackendSupervisor.ResolveChildWorkingDirectory(null, isFrozen: true);

            Assert.Equal(workspace, resolved);
            Assert.True(Directory.Exists(workspace), "the workspace is created if absent");
            Assert.True(
                Directory.Exists(Path.Combine(workspace, "projects")),
                "the projects root is created if absent (0058 decision 1)");
        }

        [Fact]
        public void ResolveChildWorkingDirectory_KeepsACallerSuppliedDirectory()
        {
            // The seam the xUnit suite has always used. Five existing call sites
            // pass a working directory; none of them may change behaviour.
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, Path.Combine(_temp, "ws"));

            Assert.Equal(_temp, BackendSupervisor.ResolveChildWorkingDirectory(_temp, isFrozen: true));
            Assert.Equal(_temp, BackendSupervisor.ResolveChildWorkingDirectory(_temp, isFrozen: false));
        }

        [Fact]
        public void ResolveChildWorkingDirectory_NonFrozenWithNoRequestInheritsAsBefore()
        {
            // A development checkout runs python -m backend.app.main, which
            // resolves against the current directory. Forcing the workspace here
            // would break it, and no part of DEF-45 asks for that.
            Assert.Null(BackendSupervisor.ResolveChildWorkingDirectory(null, isFrozen: false));
        }

        [Fact]
        public void ResolveChildProjectsDirectory_IsAlwaysInsideTheChildWorkingDirectory()
        {
            // project_walk.py:96-100 refuses a projects root that is not inside
            // the backend's working directory. Deriving one from the other is
            // what makes that refusal unreachable by construction.
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, _temp);

            string supplied = BackendSupervisor.ResolveChildProjectsDirectory(_temp);
            Assert.Equal(Path.Combine(_temp, "projects"), supplied);
            Assert.True(ProjectImport.IsSameOrBeneath(supplied, _temp));

            string fallback = BackendSupervisor.ResolveChildProjectsDirectory(null);
            Assert.True(
                ProjectImport.IsSameOrBeneath(fallback, BackendSupervisor.ResolveWorkspaceDirectory()));
        }

        [Fact]
        public void ResolveChildProjectsDirectory_OverridesAPreExistingUserScopeValue()
        {
            // 0058 decision 9. Runbook section 6 used to call the relative
            // "projects" and the absolute <INSTALL>\backend\projects equivalent,
            // and after the workspace move only the relative form still resolves.
            // The launcher cannot tell which shape the engineer used and one of
            // them is now wrong, so a pre-existing value is not consulted at all.
            Environment.SetEnvironmentVariable(
                BackendSupervisor.ProjectsDirectoryEnvironmentVariable,
                @"C:\some\stale\path\from\the\old\runbook");
            Environment.SetEnvironmentVariable(
                BackendSupervisor.WorkspaceDirectoryEnvironmentVariable, _temp);

            Assert.Equal(
                Path.Combine(_temp, "projects"),
                BackendSupervisor.ResolveChildProjectsDirectory(null));
        }

        [Fact]
        public void ProjectsDirectoryEnvironmentVariable_MatchesTheNameTheBackendReads()
        {
            // backend/app/graph/project_walk.py:42. A mismatch would leave the
            // backend refusing ingest while the launcher believed it had
            // configured one - which is DEF-45 wearing a different face.
            Assert.Equal(
                "AUTOMATIONAI_PROJECTS_DIR",
                BackendSupervisor.ProjectsDirectoryEnvironmentVariable);
        }

        // ---- Add project: the four refusals of 0058 decision 3 ----

        [Fact]
        public void Copy_TakesTheContainersAndReportsWhatItSkipped()
        {
            string source = Path.Combine(_temp, "PlantLine");
            Directory.CreateDirectory(Path.Combine(source, "POUs"));
            File.WriteAllText(Path.Combine(source, "POUs", "Main.TcPOU"), "<pou/>");
            File.WriteAllText(Path.Combine(source, "Types.TcDUT"), "<dut/>");
            File.WriteAllText(Path.Combine(source, "Globals.TcGVL"), "<gvl/>");
            File.WriteAllText(Path.Combine(source, "notes.txt"), "not a container");
            File.WriteAllText(Path.Combine(source, "PlantLine.tsproj"), "not a container");

            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            ProjectImportResult result = ProjectImport.Copy(source, projectsRoot);

            Assert.Equal("PlantLine", result.ProjectName);
            Assert.Equal(4, result.Copied.Count);
            Assert.Single(result.Skipped);

            // RE-AIMED at P9-H2, not weakened. Until DEF-57 this test asserted
            // that PlantLine.tsproj was SKIPPED, which pinned P6-E's shortfall
            // against 0058 decision 3 requirement 3's own words - "plus whatever
            // a project needs to be coherent". The negative assertion is replaced
            // by a POSITIVE one, so the requirement is now pinned as written
            // rather than merely no longer contradicted (0076 decision 2).
            Assert.True(
                File.Exists(Path.Combine(projectsRoot, "PlantLine", "PlantLine.tsproj")),
                "the project file is what the backend reads the PLC project name out of");

            // Requirement 4 is untouched: the skipped half is still reported, not
            // swallowed. A silent partial copy presents later as an ingest that
            // finds fewer files than the engineer expects.
            Assert.Contains(result.Skipped, s => s.Contains("notes.txt"));
            Assert.DoesNotContain(result.Skipped, s => s.Contains("PlantLine.tsproj"));
            Assert.Contains("4 file(s) copied, 1 skipped", result.Summary);

            // The tree shape survives, because the backend records a project
            // relative path and the store requires the relative form.
            Assert.True(File.Exists(Path.Combine(projectsRoot, "PlantLine", "POUs", "Main.TcPOU")));
            Assert.True(File.Exists(Path.Combine(projectsRoot, "PlantLine", "Types.TcDUT")));
            Assert.False(File.Exists(Path.Combine(projectsRoot, "PlantLine", "notes.txt")));
        }

        [Fact]
        public void Copy_RefusesAFolderHoldingOnlyAProjectFileWithNoContainers()
        {
            // Decided in flight under master plan section 6.4 and pinned here.
            // 0076 decision 4 puts the project files into `copied`, so a refusal
            // keyed on `copied.Count == 0` would stop firing for a folder holding
            // a .tsproj and no POUs - creating a workspace project that ingests
            // to nothing, which is precisely what the refusal exists to prevent.
            // The refusal counts CONTAINERS, and this is the test that says so.
            string source = Path.Combine(_temp, "DescriptorOnly");
            Directory.CreateDirectory(source);
            File.WriteAllText(Path.Combine(source, "PlantLine.tsproj"), "<project/>");

            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            var refused = Assert.Throws<ProjectImportRefusedException>(
                () => ProjectImport.Copy(source, projectsRoot));

            Assert.Contains(".TcPOU", refused.Message);
            Assert.False(
                Directory.Exists(Path.Combine(projectsRoot, "DescriptorOnly")),
                "a refusal must leave nothing behind");
        }

        [Fact]
        public void Copy_MirrorsTheProjectFileExtensionsTheParserLaddersOver()
        {
            // st_parser.py:480. _derive_project globs *.plcproj then *.tsproj up
            // the ancestor chain; a set that drifts from those two patterns would
            // present as the DEF-57 nine-names failure again, with nothing
            // pointing here.
            Assert.Equal(
                new[] { ".tsproj", ".plcproj" },
                ProjectImport.ProjectFileSuffixes);

            // And the two lists stay disjoint: one is the walker's set and moves
            // both ways, the other is import-only (0076 decision 4).
            Assert.Empty(ProjectImport.SourceSuffixes.Intersect(
                ProjectImport.ProjectFileSuffixes, StringComparer.OrdinalIgnoreCase));
        }

        [Fact]
        public void Copy_TakesTheProjectFilesSoTheNameCanBeDerived()
        {
            // DEF-57, record 0076 decisions 2 and 4. 0058 decision 3
            // requirement 3 reads "copy only the three container extensions PLUS
            // WHATEVER A PROJECT NEEDS TO BE COHERENT"; P6-E implemented the
            // first clause only, so PlantLine.tsproj and
            // PlantLine_PLC/PlantLine_PLC.plcproj never reached the workspace and
            // the backend's _derive_project had nothing to read a PLC project
            // name out of. It then fell back to each file's immediate parent
            // folder and told the engineer their one solution held nine PLC
            // projects.
            //
            // The REAL committed corpus is the subject deliberately: a synthetic
            // two-file tree would pin the extension list and nothing else, and
            // what shipped broken was this exact shape - a .tsproj at the root
            // and a .plcproj one level down, each of which the ladder walks to
            // from a different depth.
            string corpus = Path.Combine(
                FindRepositoryRoot(), "testdata", "project", "PlantLine");
            Assert.True(
                Directory.Exists(corpus),
                "the committed corpus is the subject of this test: " + corpus);

            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            ProjectImportResult result = ProjectImport.Copy(corpus, projectsRoot);

            // Both project files land, at their ORIGINAL relative paths. The
            // ladder walks from the file being parsed up through its ancestors,
            // so a project file flattened into the root would answer for files
            // it does not govern.
            string destination = Path.Combine(projectsRoot, "PlantLine");
            Assert.True(
                File.Exists(Path.Combine(destination, "PlantLine.tsproj")),
                "the .tsproj is what names the solution; withholding it is half of DEF-57");
            Assert.True(
                File.Exists(Path.Combine(
                    destination, "PlantLine_PLC", "PlantLine_PLC.plcproj")),
                "the .plcproj is what names the PLC project, and it must keep its depth");

            // Counted from disk rather than transcribed. Every file in the corpus
            // is now either a container or a project file, so the launcher's
            // summary line loses its skipped half entirely - the "45 file(s)
            // copied, 2 skipped" P9-H captured on the installed product becomes
            // 47 copied, 0 skipped.
            int onDisk = Directory
                .GetFiles(corpus, "*", SearchOption.AllDirectories)
                .Length;
            Assert.Equal(onDisk, result.Copied.Count);
            Assert.Empty(result.Skipped);
            Assert.Contains(
                onDisk.ToString(System.Globalization.CultureInfo.InvariantCulture)
                    + " file(s) copied, 0 skipped",
                result.Summary);
        }

        [Fact]
        public void Copy_NeverWritesIntoTheChosenFolder()
        {
            // 0058 decision 3's central promise: the engineer's own directory is
            // never opened for writing at any point.
            string source = Path.Combine(_temp, "Untouched");
            Directory.CreateDirectory(source);
            File.WriteAllText(Path.Combine(source, "Main.TcPOU"), "<pou/>");

            string[] before = Directory
                .GetFileSystemEntries(source, "*", SearchOption.AllDirectories)
                .OrderBy(p => p, StringComparer.Ordinal)
                .ToArray();
            DateTime stamp = File.GetLastWriteTimeUtc(Path.Combine(source, "Main.TcPOU"));

            ProjectImport.Copy(source, Path.Combine(_temp, "workspace", "projects"));

            string[] after = Directory
                .GetFileSystemEntries(source, "*", SearchOption.AllDirectories)
                .OrderBy(p => p, StringComparer.Ordinal)
                .ToArray();

            Assert.Equal(before, after);
            Assert.Equal(stamp, File.GetLastWriteTimeUtc(Path.Combine(source, "Main.TcPOU")));
        }

        [Fact]
        public void Copy_RefusesAnExistingProjectNameRatherThanMergingOrOverwriting()
        {
            // Requirement 1. Merging would leave one directory holding two
            // projects with no record of which file came from where; overwriting
            // would discard an Apply the tester had already made.
            string source = Path.Combine(_temp, "PlantLine");
            Directory.CreateDirectory(source);
            File.WriteAllText(Path.Combine(source, "Main.TcPOU"), "<pou/>");

            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            ProjectImport.Copy(source, projectsRoot);

            var refused = Assert.Throws<ProjectImportRefusedException>(
                () => ProjectImport.Copy(source, projectsRoot));

            Assert.Contains("already in the workspace", refused.Message);
        }

        [Fact]
        public void Copy_DoesNotFollowADirectoryJunctionOutOfTheChosenTree()
        {
            // Requirement 2. A junction can point anywhere on the machine,
            // including at a parent of itself, so following one would copy a tree
            // the engineer never chose and could recurse without end.
            string outside = Path.Combine(_temp, "outside");
            Directory.CreateDirectory(outside);
            File.WriteAllText(Path.Combine(outside, "Secret.TcPOU"), "<pou/>");

            string source = Path.Combine(_temp, "WithJunction");
            Directory.CreateDirectory(source);
            File.WriteAllText(Path.Combine(source, "Main.TcPOU"), "<pou/>");

            string junction = Path.Combine(source, "escape");
            CreateJunction(junction, outside);

            // Directory.CreateSymbolicLink was tried first and threw "A required
            // privilege is not held by the client" - creating a symlink needs
            // SeCreateSymbolicLinkPrivilege, so the test would have passed only on
            // an elevated or Developer-Mode machine. An NTFS junction needs no
            // privilege and is the same reparse point as far as the walk is
            // concerned. This assert is what stops the test going green because
            // the fixture silently failed to be a reparse point at all.
            Assert.True(
                (new DirectoryInfo(junction).Attributes & FileAttributes.ReparsePoint) != 0,
                "the fixture must actually be a reparse point or this proves nothing");

            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            ProjectImportResult result = ProjectImport.Copy(source, projectsRoot);

            Assert.Single(result.Copied);
            Assert.Contains(result.Skipped, s => s.Contains("symlink or junction"));
            Assert.False(
                File.Exists(Path.Combine(projectsRoot, "WithJunction", "escape", "Secret.TcPOU")),
                "nothing from beyond the junction may reach the workspace");
        }

        [Fact]
        public void Copy_RefusesAFolderWithNoContainersRatherThanCreatingAnEmptyProject()
        {
            // Requirement 3 seen from the other side. An empty project directory
            // would ingest to nothing, and that reads as a product fault rather
            // than as the wrong folder having been chosen.
            string source = Path.Combine(_temp, "NotAProject");
            Directory.CreateDirectory(source);
            File.WriteAllText(Path.Combine(source, "readme.md"), "nothing to see");

            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            var refused = Assert.Throws<ProjectImportRefusedException>(
                () => ProjectImport.Copy(source, projectsRoot));

            Assert.Contains(".TcPOU", refused.Message);
            Assert.False(
                Directory.Exists(Path.Combine(projectsRoot, "NotAProject")),
                "a refusal must leave nothing behind");
        }

        [Fact]
        public void Copy_RefusesAFolderAlreadyInsideTheWorkspace()
        {
            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            string inside = Path.Combine(projectsRoot, "Existing");
            Directory.CreateDirectory(inside);
            File.WriteAllText(Path.Combine(inside, "Main.TcPOU"), "<pou/>");

            var refused = Assert.Throws<ProjectImportRefusedException>(
                () => ProjectImport.Copy(inside, projectsRoot));

            Assert.Contains("already inside the workspace", refused.Message);
        }

        [Fact]
        public void Copy_MirrorsTheBackendsContainerExtensions()
        {
            // project_walk.py:47. If the walker's SOURCE_SUFFIXES ever changes,
            // the picker starts copying the wrong set and the failure shows up as
            // a short ingest rather than as anything pointing here.
            Assert.Equal(
                new[] { ".TcPOU", ".TcDUT", ".TcGVL" },
                ProjectImport.SourceSuffixes);
        }

        [Theory]
        [InlineData("main.tcpou")]
        [InlineData("MAIN.TCPOU")]
        [InlineData("Main.TcPou")]
        public void Copy_MatchesTheExtensionCaseInsensitively(string fileName)
        {
            // The backend folds case (project_walk.py:50), and Windows file names
            // are case-insensitive anyway. A case-sensitive picker would silently
            // copy nothing from a project authored on a different tool.
            string source = Path.Combine(_temp, "CaseTest");
            Directory.CreateDirectory(source);
            File.WriteAllText(Path.Combine(source, fileName), "<pou/>");

            ProjectImportResult result = ProjectImport.Copy(
                source, Path.Combine(_temp, "workspace", "projects"));

            Assert.Single(result.Copied);
            Assert.Empty(result.Skipped);
        }

        [Fact]
        public void ListProjects_NamesWhatIsInTheWorkspaceAndNothingWhenItIsAbsent()
        {
            string projectsRoot = Path.Combine(_temp, "workspace", "projects");
            Assert.Empty(ProjectImport.ListProjects(projectsRoot));

            Directory.CreateDirectory(Path.Combine(projectsRoot, "Zeta"));
            Directory.CreateDirectory(Path.Combine(projectsRoot, "Alpha"));

            Assert.Equal(new[] { "Alpha", "Zeta" }, ProjectImport.ListProjects(projectsRoot));
        }

        /// <summary>
        /// The repository root, found by walking up from the test binary.
        /// A third private copy of the walk <c>BackendIntegrationTests.cs:14</c>
        /// and <c>BackendSupervisorLifecycleTests.cs:359</c> already carry: the
        /// two existing ones are private and this file may not widen either,
        /// because <c>0076</c> decision 3 unfroze exactly two paths and a shared
        /// helper class is neither of them.
        /// </summary>
        private static string FindRepositoryRoot()
        {
            var dir = new DirectoryInfo(AppContext.BaseDirectory);
            while (dir != null)
            {
                if (File.Exists(Path.Combine(dir.FullName, "BLUEPRINT_V2_4.md")))
                {
                    return dir.FullName;
                }
                dir = dir.Parent;
            }
            throw new InvalidOperationException("Could not locate repository root.");
        }

        /// <summary>
        /// Create an NTFS junction with <c>mklink /J</c>, which needs no special
        /// privilege, unlike <see cref="Directory.CreateSymbolicLink"/>.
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

        [Fact]
        public void IsSameOrBeneath_DoesNotTreatASiblingPrefixAsContainment()
        {
            // "workspaceX" is not inside "workspace". Getting this wrong would
            // make the inside-the-workspace refusal fire on innocent folders.
            string ws = Path.Combine(_temp, "workspace");

            Assert.True(ProjectImport.IsSameOrBeneath(ws, ws));
            Assert.True(ProjectImport.IsSameOrBeneath(Path.Combine(ws, "projects"), ws));
            Assert.False(ProjectImport.IsSameOrBeneath(Path.Combine(_temp, "workspaceX"), ws));
        }
    }
}
