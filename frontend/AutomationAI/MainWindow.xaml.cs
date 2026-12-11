using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Windows;
using AutomationAI.Services;
using AutomationAI.ViewModels;
using Microsoft.Win32;

namespace AutomationAI
{
    /// <summary>
    /// The v1.0 launcher window (decision <c>0055</c> decision 1).
    ///
    /// The shell used to host five placeholder views; P6-B deleted them and
    /// reduced this window to the only job v1.0 needs from the executable the
    /// installer's single shortcut points at: report backend state, show the
    /// per-launch session token, and open the served page on the port the
    /// backend actually reported.
    ///
    /// Why the launcher's logic lives in code-behind rather than a view model:
    /// <c>0055</c> decision 2 unfroze exactly four things for this block -
    /// this window and its code-behind, <c>App</c> and its code-behind,
    /// <c>Views/**</c> to delete, and <c>installer.iss</c>. Everything else
    /// under <c>frontend/**</c>, including <c>ViewModels/**</c> and
    /// <c>Services/BackendSupervisor.cs</c>, stays frozen. Nothing here changes
    /// the supervisor: every value below is read from its existing public
    /// surface.
    ///
    /// The token is displayed and copyable and never leaves this window by any
    /// other route. <see cref="FormatUiAddress"/> takes a port and nothing else,
    /// so the Open action is structurally incapable of putting a live credential
    /// into browser history - which is the refusal <c>0055</c> decision 3 makes
    /// and <c>LauncherTests</c> pins.
    /// </summary>
    public partial class MainWindow : Window, INotifyPropertyChanged
    {
        /// <summary>Selects the LLM provider; read by the backend at generate time.</summary>
        public const string ProviderEnvironmentVariable = "AUTOMATIONAI_LLM_PROVIDER";

        /// <summary>
        /// Mirrors <c>DEFAULT_PROVIDER</c> in <c>backend/app/routes/generate.py:147</c>.
        /// Shown so a tester can tell at a glance which provider they are about
        /// to exercise, because an unset variable and a deliberately chosen
        /// default look identical from the outside.
        /// </summary>
        public const string DefaultProviderName = "anthropic_cli";

        private readonly BackendSupervisor? _supervisor;
        private readonly ConnectionStatusViewModel _connection;
        private string _actionMessage = string.Empty;
        private string? _selectedProject;

        /// <summary>
        /// The connection view model and the supervisor are both injected by
        /// <see cref="App"/> so the window never constructs its own state blind;
        /// the shell and the supervisor observe exactly the same objects.
        /// </summary>
        public MainWindow(
            ConnectionStatusViewModel? connection = null,
            BackendSupervisor? supervisor = null)
        {
            _connection = connection ?? new ConnectionStatusViewModel();
            _supervisor = supervisor;

            // Assigned before InitializeComponent so the XAML bindings that
            // target this property resolve on first evaluation.
            Connection = _connection;

            InitializeComponent();
            DataContext = new MainViewModel(_connection);

            // The supervisor raises no property notifications of its own, but
            // every transition that changes the port or the token also publishes
            // a ConnectionStatus, and the view model marshals that to the UI
            // thread before raising. Riding on it keeps this window free of any
            // threading concern of its own.
            _connection.PropertyChanged += OnConnectionPropertyChanged;
            Closed += OnWindowClosed;
        }

        public event PropertyChangedEventHandler? PropertyChanged;

        public ConnectionStatusViewModel Connection { get; }

        /// <summary>The per-launch bearer token, or empty before the supervisor mints one.</summary>
        public string SessionToken => _supervisor?.BearerToken ?? string.Empty;

        public bool HasToken => SessionToken.Length > 0;

        /// <summary>Loopback port from the bootstrap handshake; 0 before it arrives.</summary>
        public int BoundPort => _supervisor?.BoundPort ?? 0;

        /// <summary>The page address, or empty while the port is unknown.</summary>
        public string UiAddress => FormatUiAddress(BoundPort);

        public string UiAddressDisplay =>
            UiAddress.Length > 0
                ? "Address: " + UiAddress
                : "Waiting for the backend to report its port.";

        /// <summary>
        /// Open is gated on a live connection and a real port. Handing a user a
        /// button that opens a dead address is the failure this block exists to
        /// remove.
        /// </summary>
        public bool CanOpen => _connection.IsConnected && BoundPort > 0;

        public string ProviderText =>
            "LLM provider: "
            + DescribeProvider(Environment.GetEnvironmentVariable(ProviderEnvironmentVariable));

        /// <summary>
        /// Projects currently in the workspace, as one line for the window
        /// (<c>0058</c> decision 1). The page takes a path relative to the
        /// projects root, so a project copied in as <c>MyPlant</c> is typed as
        /// <c>MyPlant</c> - showing the list is what turns that from a guess
        /// into a reading.
        /// </summary>
        public string WorkspaceProjectsText
        {
            get
            {
                IReadOnlyList<string> names =
                    ProjectImport.ListProjects(BackendSupervisor.ResolveProjectsDirectory());

                return names.Count == 0
                    ? "No projects yet. Use Add project to copy one in."
                    : "In the workspace: " + string.Join(", ", names);
            }
        }

        /// <summary>
        /// The same list <see cref="WorkspaceProjectsText"/> renders, as items for
        /// the export selector. Deliberately the same
        /// <see cref="ProjectImport.ListProjects"/> call and not a second source:
        /// a selector that could disagree with the line above it would send an
        /// engineer looking for a project the product had already forgotten.
        /// </summary>
        public IReadOnlyList<string> WorkspaceProjects =>
            ProjectImport.ListProjects(BackendSupervisor.ResolveProjectsDirectory());

        /// <summary>The project the export acts on; null until one is picked.</summary>
        public string? SelectedProject
        {
            get => _selectedProject;
            set
            {
                if (_selectedProject == value)
                {
                    return;
                }

                _selectedProject = value;
                RaiseChanged(nameof(SelectedProject));
                RaiseChanged(nameof(CanExport));
            }
        }

        /// <summary>
        /// Export is gated on a chosen project, for the same reason
        /// <see cref="CanOpen"/> is gated on a live port: a button that can only
        /// produce an error message is worse than one that is visibly not ready.
        /// </summary>
        public bool CanExport => !string.IsNullOrWhiteSpace(SelectedProject);

        /// <summary>Outcome of the last Copy or Open click; empty until one is used.</summary>
        public string ActionMessage
        {
            get => _actionMessage;
            private set
            {
                if (_actionMessage == value)
                {
                    return;
                }

                _actionMessage = value;
                RaiseChanged(nameof(ActionMessage));
            }
        }

        /// <summary>
        /// Build the page address from the handshake port. Takes a port and
        /// nothing else: there is deliberately no parameter through which a
        /// token could reach the URL (<c>0055</c> decision 3).
        /// </summary>
        public static string FormatUiAddress(int port) =>
            port > 0
                ? string.Format(CultureInfo.InvariantCulture, "http://127.0.0.1:{0}/ui", port)
                : string.Empty;

        /// <summary>
        /// Name the provider the backend will actually use. An unset variable
        /// is reported as the default rather than as blank, because "nothing
        /// configured" and "Claude CLI configured" produce the same generation
        /// behaviour and must not produce the same display.
        /// </summary>
        public static string DescribeProvider(string? configured)
        {
            string trimmed = (configured ?? string.Empty).Trim();
            return trimmed.Length == 0
                ? DefaultProviderName + " (default)"
                : trimmed;
        }

        private void OnCopyToken(object sender, RoutedEventArgs e)
        {
            string token = SessionToken;
            if (token.Length == 0)
            {
                ActionMessage = "No session token yet - the backend has not started.";
                return;
            }

            try
            {
                Clipboard.SetText(token);
                ActionMessage = "Session token copied. Paste it into the page's Session token field.";
            }
            catch (Exception ex)
            {
                // The clipboard is a shared OS resource and another process can
                // hold it. Say so and point at the fallback rather than failing
                // silently: the token is selectable in the box above.
                ActionMessage =
                    "Could not copy to the clipboard (" + ex.Message
                    + "). Select the token above and copy it by hand.";
            }
        }

        /// <summary>
        /// The <c>DEF-45</c> action. Picks a folder and copies it into the
        /// product's own workspace; the chosen folder is only ever read.
        ///
        /// Microsoft.Win32.OpenFolderDialog is the .NET 8 WPF folder picker, so
        /// this needs neither a WindowsForms reference nor COM interop. The
        /// alternatives were checked by compiling against them before this was
        /// written, not by reading documentation.
        /// </summary>
        private void OnAddProject(object sender, RoutedEventArgs e)
        {
            var dialog = new OpenFolderDialog
            {
                Title = "Choose the project folder to copy in",
                Multiselect = false
            };

            if (dialog.ShowDialog(this) != true)
            {
                return;
            }

            try
            {
                ProjectImportResult result = ProjectImport.Copy(
                    dialog.FolderName,
                    BackendSupervisor.ResolveProjectsDirectory());

                ActionMessage = result.Summary;
                RefreshWorkspaceProjects();
            }
            catch (ProjectImportRefusedException refused)
            {
                // A named refusal, not a fault. Say what it was and stop.
                ActionMessage = refused.Message;
            }
            catch (Exception ex) when (ex is IOException || ex is UnauthorizedAccessException)
            {
                ActionMessage =
                    "Could not copy that folder (" + ex.Message
                    + "). Check that it is readable and not open in another program.";
            }
        }

        /// <summary>
        /// The <c>P7-A</c> action, and the other half of the round trip
        /// (record <c>0059</c> decision 1). Picks a destination and copies the
        /// chosen workspace project's container files out to it.
        ///
        /// Thin on purpose: every decidable part - the four refusals, the
        /// overwrite set, the backup location - is settled by
        /// <see cref="ProjectExport.Plan"/> before this method can write
        /// anything, so the tests reach all of it without a live WPF window.
        /// This handler only picks the folder, asks the question, and reports.
        /// </summary>
        private void OnExportProject(object sender, RoutedEventArgs e)
        {
            string? project = SelectedProject;
            if (string.IsNullOrWhiteSpace(project))
            {
                ActionMessage = "Choose a project from the list beside Export project first.";
                return;
            }

            var dialog = new OpenFolderDialog
            {
                Title = "Choose the folder to export \"" + project + "\" into",
                Multiselect = false
            };

            if (dialog.ShowDialog(this) != true)
            {
                return;
            }

            try
            {
                ProjectExportPlan plan = ProjectExport.Plan(
                    project,
                    BackendSupervisor.ResolveProjectsDirectory(),
                    dialog.FolderName,
                    BackendSupervisor.ResolveDataDirectory());

                // Nothing has been written at this point and nothing will be
                // unless the answer is Yes. The default button is No: this is the
                // product's first write outside its own directories, and the
                // engineer's working files are what it is about to replace.
                if (plan.RequiresConfirmation
                    && MessageBox.Show(
                        this,
                        plan.ConfirmationText,
                        "Replace existing files?",
                        MessageBoxButton.YesNo,
                        MessageBoxImage.Warning,
                        MessageBoxResult.No) != MessageBoxResult.Yes)
                {
                    ActionMessage =
                        "Export cancelled. Nothing was written to " + plan.Destination + ".";
                    return;
                }

                ActionMessage = ProjectExport.Write(plan).Summary;
            }
            catch (ProjectExportRefusedException refused)
            {
                // A named refusal, not a fault - same treatment as the import's.
                ActionMessage = refused.Message;
            }
            catch (ProjectExportInterruptedException interrupted)
            {
                // Already says what was written, what was not, and where the
                // originals are. Do not summarise it into something shorter.
                ActionMessage = interrupted.Message;
            }
            catch (Exception ex) when (ex is IOException || ex is UnauthorizedAccessException)
            {
                ActionMessage =
                    "Could not export that project (" + ex.Message
                    + "). Check that the destination is writable and not open in another program.";
            }
        }

        /// <summary>
        /// Re-read the workspace after it changes. The selector and the line
        /// beside it are both derived from the same call, so they refresh
        /// together or they disagree.
        /// </summary>
        private void RefreshWorkspaceProjects()
        {
            RaiseChanged(nameof(WorkspaceProjectsText));
            RaiseChanged(nameof(WorkspaceProjects));
        }

        private void OnOpenUi(object sender, RoutedEventArgs e)
        {
            string address = UiAddress;
            if (address.Length == 0)
            {
                ActionMessage = "The backend has not reported a port yet.";
                return;
            }

            try
            {
                // UseShellExecute = true is what hands a URL to the user's
                // default browser. The supervisor's UseShellExecute = false
                // (BackendSupervisor.cs:763) is a different case: it spawns the
                // backend with redirected pipes.
                Process.Start(new ProcessStartInfo(address) { UseShellExecute = true });
                ActionMessage = "Opened " + address + " in your browser.";
            }
            catch (Exception ex)
            {
                ActionMessage =
                    "Could not open a browser (" + ex.Message
                    + "). Enter this address manually: " + address;
            }
        }

        private void OnConnectionPropertyChanged(object? sender, PropertyChangedEventArgs e)
        {
            // Every derived value here reads through the supervisor, and any
            // status transition can change any of them, so refresh the set
            // rather than trying to map view-model properties onto window ones.
            RaiseChanged(nameof(SessionToken));
            RaiseChanged(nameof(HasToken));
            RaiseChanged(nameof(BoundPort));
            RaiseChanged(nameof(UiAddress));
            RaiseChanged(nameof(UiAddressDisplay));
            RaiseChanged(nameof(CanOpen));
            RaiseChanged(nameof(ProviderText));
        }

        private void OnWindowClosed(object? sender, EventArgs e)
        {
            _connection.PropertyChanged -= OnConnectionPropertyChanged;
            Closed -= OnWindowClosed;
        }

        private void RaiseChanged(string propertyName) =>
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    /// <summary>
    /// Raised when <see cref="ProjectImport"/> declines to import. Every one of
    /// these is a deliberate refusal named by <c>0058</c> decision 3, not an
    /// unexpected failure, so the launcher renders the message as guidance
    /// rather than as an error.
    /// </summary>
    public sealed class ProjectImportRefusedException : Exception
    {
        public ProjectImportRefusedException(string message)
            : base(message)
        {
        }
    }

    /// <summary>What an import copied and what it declined to copy.</summary>
    public sealed class ProjectImportResult
    {
        public ProjectImportResult(
            string projectName,
            string destination,
            IReadOnlyList<string> copied,
            IReadOnlyList<string> skipped)
        {
            ProjectName = projectName;
            Destination = destination;
            Copied = copied;
            Skipped = skipped;
        }

        public string ProjectName { get; }

        public string Destination { get; }

        /// <summary>Project-relative paths of the container files copied.</summary>
        public IReadOnlyList<string> Copied { get; }

        /// <summary>Project-relative paths passed over, each with its reason.</summary>
        public IReadOnlyList<string> Skipped { get; }

        /// <summary>
        /// One line for the launcher. States the skipped count as well as the
        /// copied count, because a silent partial copy presents later as an
        /// ingest that finds fewer files than the engineer expects
        /// (<c>0058</c> decision 3 requirement 4).
        /// </summary>
        public string Summary =>
            string.Format(
                CultureInfo.InvariantCulture,
                "Added \"{0}\": {1} file(s) copied, {2} skipped. Type {0} into the page's project field.",
                ProjectName,
                Copied.Count,
                Skipped.Count);
    }

    /// <summary>
    /// Copies a chosen project folder into the product's own workspace
    /// (<c>DEF-45</c>, record <c>0058</c> decision 3).
    ///
    /// The product works on its own copy and the engineer's directory is never
    /// opened for writing at any point. That is the honest description of what
    /// v1.0 can do: <c>P6-D</c> already worked this way by hand, and the
    /// repository's own <c>testdata/project/PlantLine</c> was verifiably
    /// untouched by a drill that applied a real model-authored change.
    ///
    /// This lives in the window's code-behind and not under <c>Services/</c> for
    /// the same reason <see cref="MainWindow.FormatUiAddress"/> does:
    /// <c>0058</c> decision 4 unfroze this file by name and did not unfreeze the
    /// rest of <c>frontend/**</c>. The decidable parts are static so the tests
    /// reach them without an STA thread or a live WPF window.
    ///
    /// A folder picker's output is user-supplied input, so all four of
    /// <c>0058</c> decision 3's requirements are enforced here rather than
    /// assumed: refuse an existing name, do not follow a reparse point out of
    /// the chosen tree, copy only the container extensions, and report both
    /// halves of what happened.
    /// </summary>
    public static class ProjectImport
    {
        /// <summary>
        /// The container extensions collected, mirroring <c>SOURCE_SUFFIXES</c>
        /// in <c>backend/app/graph/project_walk.py:47</c>. Copying anything the
        /// walker will not read would only inflate the workspace; copying less
        /// would present as a short ingest.
        /// </summary>
        public static readonly string[] SourceSuffixes = { ".TcPOU", ".TcDUT", ".TcGVL" };

        /// <summary>
        /// The TwinCAT project files, collected alongside the containers because
        /// <c>0058</c> decision 3 requirement 3 reads "copy only the three
        /// container extensions <b>plus whatever a project needs to be
        /// coherent</b>" and <c>P6-E</c> implemented only the first clause
        /// (<c>DEF-57</c>, record <c>0076</c> decision 2).
        ///
        /// These two files are what <c>_derive_project</c>
        /// (<c>backend/app/parsers/st_parser.py:480</c>) reads a PLC project name
        /// out of. Withheld, its ladder falls through to a folder name and the
        /// page tells the engineer their one solution holds nine PLC projects.
        ///
        /// A SEPARATE list rather than three more entries in
        /// <see cref="SourceSuffixes"/>: that array mirrors the backend walker's
        /// <c>SOURCE_SUFFIXES</c> exactly and is asserted against it, and
        /// <see cref="ProjectExport"/> deliberately moves only the containers
        /// (<c>0076</c> decision 4). One list cannot mean both things.
        /// </summary>
        public static readonly string[] ProjectFileSuffixes = { ".tsproj", ".plcproj" };

        /// <summary>
        /// Copy <paramref name="sourceDirectory"/> into
        /// <paramref name="projectsRoot"/> under its own leaf name.
        /// </summary>
        /// <exception cref="ProjectImportRefusedException">
        /// On any of the refusals <c>0058</c> decision 3 names.
        /// </exception>
        public static ProjectImportResult Copy(string sourceDirectory, string projectsRoot)
        {
            if (string.IsNullOrWhiteSpace(sourceDirectory))
            {
                throw new ProjectImportRefusedException("No folder was chosen.");
            }

            var source = new DirectoryInfo(Path.GetFullPath(sourceDirectory));
            if (!source.Exists)
            {
                throw new ProjectImportRefusedException(
                    "That folder no longer exists: " + source.FullName);
            }

            string projectName = source.Name;
            if (projectName.Length == 0 || projectName.IndexOfAny(Path.GetInvalidFileNameChars()) >= 0)
            {
                throw new ProjectImportRefusedException(
                    "\"" + projectName + "\" cannot be used as a project name.");
            }

            string root = Path.GetFullPath(projectsRoot);
            string destination = Path.Combine(root, projectName);

            // Checked BEFORE the existing-name refusal below, because when the
            // chosen folder IS a project already in the workspace both refusals
            // are true and only this one describes what actually happened.
            // Telling someone who picked the product's own copy that "a project
            // of that name already exists" is technically correct and useless.
            if (IsSameOrBeneath(source.FullName, root))
            {
                throw new ProjectImportRefusedException(
                    "That folder is already inside the workspace; choose a folder from outside it.");
            }

            // Refusal 1 (0058 decision 3 requirement 1): never merge into or
            // overwrite an existing project. Merging would leave a directory
            // holding two projects' files with no record of which came from
            // where; overwriting would discard an Apply the tester had already
            // made. Replacing is an explicit act, and v1.0 asks for it by hand.
            if (Directory.Exists(destination))
            {
                throw new ProjectImportRefusedException(
                    "A project named \"" + projectName + "\" is already in the workspace. "
                    + "Remove or rename it first: " + destination);
            }

            var copied = new List<string>();
            var skipped = new List<string>();
            Plan(source, source.FullName, copied, skipped);

            // CONTAINERS, not `copied.Count`. Since 0076 decision 4 `copied` also
            // holds the two project files, and a folder holding a .tsproj and no
            // POUs would otherwise slip past this refusal and create a project
            // that ingests to nothing - the exact outcome the refusal exists to
            // prevent. Decided in flight under master plan section 6.4 (reversible,
            // no public contract) and pinned by
            // Copy_RefusesAFolderHoldingOnlyAProjectFileWithNoContainers.
            if (!copied.Any(c => HasSuffixIn(c, SourceSuffixes)))
            {
                // Nothing the walker can read. Creating the directory anyway
                // would leave an empty project that ingests to nothing, which
                // reads as a product fault rather than as the wrong folder.
                throw new ProjectImportRefusedException(
                    "No .TcPOU, .TcDUT or .TcGVL files were found in \"" + projectName
                    + "\", so nothing was added. Choose the folder that holds the project's POUs."
                    + (skipped.Count > 0
                        ? " (" + skipped.Count + " item(s) were passed over.)"
                        : string.Empty));
            }

            foreach (string relative in copied)
            {
                string target = Path.Combine(destination, relative);
                Directory.CreateDirectory(Path.GetDirectoryName(target)!);
                File.Copy(Path.Combine(source.FullName, relative), target);
            }

            return new ProjectImportResult(projectName, destination, copied, skipped);
        }

        /// <summary>
        /// Walk the chosen tree and decide, without writing anything, what would
        /// be copied. Separated from the copy so a refusal cannot leave a
        /// half-populated project behind.
        /// </summary>
        private static void Plan(
            DirectoryInfo directory,
            string sourceRoot,
            List<string> copied,
            List<string> skipped)
        {
            foreach (FileSystemInfo entry in directory.EnumerateFileSystemInfos().OrderBy(e => e.FullName, StringComparer.OrdinalIgnoreCase))
            {
                string relative = Path.GetRelativePath(sourceRoot, entry.FullName);

                // Refusal 2 (0058 decision 3 requirement 2): a directory symlink
                // or an NTFS junction can point anywhere on the machine,
                // including at a parent of itself. Following one would copy a
                // tree the engineer never chose and could recurse forever, so
                // reparse points are not traversed at all - stricter than
                // "do not follow it out of the chosen tree", and simpler to be
                // sure of than resolving each target and re-checking it.
                if ((entry.Attributes & FileAttributes.ReparsePoint) != 0)
                {
                    skipped.Add(relative + " (symlink or junction - not followed)");
                    continue;
                }

                if (entry is DirectoryInfo child)
                {
                    Plan(child, sourceRoot, copied, skipped);
                    continue;
                }

                // Refusal 3 (0058 decision 3 requirement 3): copy the container
                // extensions AND the project files, rather than blind-copying an
                // arbitrary tree. A chosen folder can hold anything at all, and
                // the workspace is the product's own storage.
                if (!IsCollected(entry.Name))
                {
                    skipped.Add(relative + " (not a TwinCAT container)");
                    continue;
                }

                copied.Add(relative);
            }
        }

        /// <summary>
        /// True when <paramref name="fileName"/> is one this import collects -
        /// a container, or one of the two project files.
        /// </summary>
        private static bool IsCollected(string fileName)
        {
            return HasSuffixIn(fileName, SourceSuffixes)
                || HasSuffixIn(fileName, ProjectFileSuffixes);
        }

        /// <summary>
        /// True when <paramref name="fileName"/>'s extension is in
        /// <paramref name="suffixes"/>, folding case. The backend folds case too
        /// (<c>project_walk.py:50</c>), and a case-sensitive match would silently
        /// copy nothing from a project authored on a different tool.
        /// </summary>
        private static bool HasSuffixIn(string fileName, string[] suffixes)
        {
            return suffixes.Any(s => string.Equals(
                Path.GetExtension(fileName), s, StringComparison.OrdinalIgnoreCase));
        }

        /// <summary>
        /// True when <paramref name="candidate"/> is <paramref name="ancestor"/>
        /// or sits beneath it. Compares full paths with a trailing separator so
        /// "workspaceX" is not read as being inside "workspace".
        /// </summary>
        public static bool IsSameOrBeneath(string candidate, string ancestor)
        {
            string a = Path.TrimEndingDirectorySeparator(Path.GetFullPath(ancestor));
            string c = Path.TrimEndingDirectorySeparator(Path.GetFullPath(candidate));

            return string.Equals(a, c, StringComparison.OrdinalIgnoreCase)
                || c.StartsWith(a + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase);
        }

        /// <summary>Project names already present in the workspace, sorted.</summary>
        public static IReadOnlyList<string> ListProjects(string projectsRoot)
        {
            if (!Directory.Exists(projectsRoot))
            {
                return Array.Empty<string>();
            }

            return new DirectoryInfo(projectsRoot)
                .EnumerateDirectories()
                .Select(d => d.Name)
                .OrderBy(n => n, StringComparer.OrdinalIgnoreCase)
                .ToArray();
        }
    }

    /// <summary>
    /// Raised when <see cref="ProjectExport"/> declines to export. Like
    /// <see cref="ProjectImportRefusedException"/> every one of these is a
    /// deliberate refusal named by <c>0059</c> decision 4, not an unexpected
    /// failure, so the launcher renders the message as guidance.
    /// </summary>
    public sealed class ProjectExportRefusedException : Exception
    {
        public ProjectExportRefusedException(string message)
            : base(message)
        {
        }
    }

    /// <summary>
    /// Raised when the copy fails part way through. Deliberately NOT presented as
    /// a rollback: <c>write_into_project</c> is honest that its own rollback is
    /// best-effort (<c>apply.py:531-536</c>) and this is weaker still. What it
    /// does carry is the one guarantee the export can make - every original it was
    /// going to replace reached <see cref="BackupDirectory"/> before the first
    /// byte was written over anything.
    /// </summary>
    public sealed class ProjectExportInterruptedException : Exception
    {
        public ProjectExportInterruptedException(
            string message,
            string backupDirectory,
            IReadOnlyList<string> written,
            Exception inner)
            : base(message, inner)
        {
            BackupDirectory = backupDirectory;
            Written = written;
        }

        /// <summary>Where every replaced original was copied, complete.</summary>
        public string BackupDirectory { get; }

        /// <summary>Project-relative paths written before the failure.</summary>
        public IReadOnlyList<string> Written { get; }
    }

    /// <summary>
    /// What an export would do, decided in full before anything is written.
    /// Separating the decision from the write is what lets the overwrite set be
    /// named to the engineer while the destination is still untouched
    /// (<c>0059</c> decision 4 step 1).
    /// </summary>
    public sealed class ProjectExportPlan
    {
        public ProjectExportPlan(
            string projectName,
            string sourceDirectory,
            string destination,
            string backupDirectory,
            IReadOnlyList<string> toCopy,
            IReadOnlyList<string> toReplace,
            IReadOnlyList<string> skipped)
        {
            ProjectName = projectName;
            SourceDirectory = sourceDirectory;
            Destination = destination;
            BackupDirectory = backupDirectory;
            ToCopy = toCopy;
            ToReplace = toReplace;
            Skipped = skipped;
        }

        public string ProjectName { get; }

        /// <summary>The project's directory inside the workspace.</summary>
        public string SourceDirectory { get; }

        /// <summary>The folder the engineer chose.</summary>
        public string Destination { get; }

        /// <summary>
        /// Where replaced originals will go. Computed here rather than at write
        /// time so the confirmation can name it before the engineer says yes.
        /// </summary>
        public string BackupDirectory { get; }

        /// <summary>Project-relative paths that would be written.</summary>
        public IReadOnlyList<string> ToCopy { get; }

        /// <summary>The subset of <see cref="ToCopy"/> already at the destination.</summary>
        public IReadOnlyList<string> ToReplace { get; }

        /// <summary>Project-relative paths passed over, each with its reason.</summary>
        public IReadOnlyList<string> Skipped { get; }

        /// <summary>
        /// True when the export would replace something. An export that replaces
        /// nothing is additive and needs no gate.
        /// </summary>
        public bool RequiresConfirmation => ToReplace.Count > 0;

        /// <summary>
        /// The text the engineer says yes to. It names **every** file it would
        /// replace rather than a count with an ellipsis: the count alone is what
        /// makes a destructive confirmation something people click through, and
        /// truncating the list would be exactly the silent narrowing this
        /// repository keeps registering as a defect.
        /// </summary>
        public string ConfirmationText =>
            string.Format(
                CultureInfo.InvariantCulture,
                "Export \"{0}\" to:{1}{2}{1}{1}{3} file(s) will be copied.{1}"
                + "{4} file(s) already in that folder will be REPLACED:{1}{5}{1}{1}"
                + "Each one is copied here first, so nothing is lost:{1}{6}{1}{1}"
                + "Replace them?",
                ProjectName,
                Environment.NewLine,
                Destination,
                ToCopy.Count,
                ToReplace.Count,
                string.Join(
                    Environment.NewLine,
                    ToReplace
                        .OrderBy(p => p, StringComparer.OrdinalIgnoreCase)
                        .Select(p => "    " + p)),
                "    " + BackupDirectory);
    }

    /// <summary>What an export copied, replaced and passed over.</summary>
    public sealed class ProjectExportResult
    {
        public ProjectExportResult(
            string projectName,
            string destination,
            string backupDirectory,
            IReadOnlyList<string> copied,
            IReadOnlyList<string> replaced,
            IReadOnlyList<string> skipped)
        {
            ProjectName = projectName;
            Destination = destination;
            BackupDirectory = backupDirectory;
            Copied = copied;
            Replaced = replaced;
            Skipped = skipped;
        }

        public string ProjectName { get; }

        public string Destination { get; }

        /// <summary>Where replaced originals went, or empty when none were.</summary>
        public string BackupDirectory { get; }

        public IReadOnlyList<string> Copied { get; }

        public IReadOnlyList<string> Replaced { get; }

        public IReadOnlyList<string> Skipped { get; }

        /// <summary>
        /// One line for the launcher, reporting all three halves the way
        /// <see cref="ProjectImportResult.Summary"/> reports its two
        /// (<c>0058</c> decision 3 requirement 4).
        /// </summary>
        public string Summary =>
            string.Format(
                CultureInfo.InvariantCulture,
                "Exported \"{0}\" to {1}: {2} file(s) copied, {3} replaced, {4} skipped.{5}",
                ProjectName,
                Destination,
                Copied.Count,
                Replaced.Count,
                Skipped.Count,
                BackupDirectory.Length > 0
                    ? " The originals it replaced are in " + BackupDirectory
                    : string.Empty);
    }

    /// <summary>
    /// Copies a workspace project back out to a folder the engineer chooses
    /// (record <c>0059</c> decision 1).
    ///
    /// <c>0058</c> decision 3 made the product work on its own copy, which is why
    /// <c>P6-E</c> was safe and cheap - and its cost is that after an Apply the
    /// changed .TcPOU sits in <c>&lt;workspace&gt;\projects\&lt;name&gt;</c> and
    /// not in the directory the engineer opens in TwinCAT. This is the way back.
    ///
    /// It is the product's **first write outside its own directories**, so the
    /// protective part is the refusals and the confirmation, not the copy loop.
    /// Containment is decided by <see cref="ProjectImport.IsSameOrBeneath"/> and
    /// not by a second helper, because two helpers ship two subtly different
    /// answers about the same question.
    ///
    /// The export is whole-project because the launcher **cannot** know which
    /// files an Apply changed: it hands the address to the default browser
    /// (<see cref="MainWindow.OnOpenUi"/>) and never observes the traffic
    /// (<c>0059</c> decision 3). Inferring the set from timestamps would be a
    /// guess presented as a fact.
    ///
    /// Lives beside <see cref="ProjectImport"/> in this file for the reason
    /// <c>0059</c> decision 8 gives: that record unfroze this file by name and did
    /// not unfreeze the rest of <c>frontend/**</c>. The decidable parts are static
    /// so the tests reach them without an STA thread or a live WPF window.
    /// </summary>
    public static class ProjectExport
    {
        /// <summary>
        /// Replaced originals are kept under here, a sibling of the backend's own
        /// <c>backups/&lt;job id&gt;</c> (<c>apply.py:553-555</c>) and never the
        /// same directory: that one protects the workspace copy and cannot reach
        /// a destination the backend has never seen (<c>0059</c> decision 4).
        /// </summary>
        public const string BackupDirectoryName = "export-backups";

        /// <summary>
        /// Decide the whole export without writing anything.
        /// </summary>
        /// <param name="projectName">
        /// A workspace project name as <see cref="ProjectImport.ListProjects"/>
        /// reports it. A NAME and not a path: taking the name and deriving the
        /// directory is what makes it impossible for a caller to point the export
        /// at something outside the workspace.
        /// </param>
        /// <param name="timestampUtc">
        /// Dates the backup directory. Passed in rather than read from the clock
        /// so the plan and the write agree on one value, and so the tests can pin
        /// the name.
        /// </param>
        /// <exception cref="ProjectExportRefusedException">
        /// On any of the refusals <c>0059</c> decision 4 names.
        /// </exception>
        public static ProjectExportPlan Plan(
            string projectName,
            string projectsRoot,
            string destinationDirectory,
            string dataDirectory,
            DateTimeOffset timestampUtc)
        {
            // Refusal 4. Also covers the empty workspace: with no projects the
            // selector has nothing to select and the name arrives blank.
            if (string.IsNullOrWhiteSpace(projectName))
            {
                throw new ProjectExportRefusedException(
                    "No project was chosen. Pick one from the list beside Export project.");
            }

            if (projectName.IndexOfAny(Path.GetInvalidFileNameChars()) >= 0)
            {
                throw new ProjectExportRefusedException(
                    "\"" + projectName + "\" is not a workspace project name.");
            }

            string root = Path.GetFullPath(projectsRoot);
            var project = new DirectoryInfo(Path.GetFullPath(Path.Combine(root, projectName)));

            // Strictly beneath the projects root - both directions of the one
            // containment helper, so equality needs no second comparison of its
            // own. This is what stops "..", which is a perfectly valid file name
            // and so survives the invalid-character check above.
            bool insideTheWorkspace =
                ProjectImport.IsSameOrBeneath(project.FullName, root)
                && !ProjectImport.IsSameOrBeneath(root, project.FullName);

            if (!insideTheWorkspace)
            {
                throw new ProjectExportRefusedException(
                    "\"" + projectName + "\" is not a workspace project name.");
            }

            if (!project.Exists)
            {
                throw new ProjectExportRefusedException(
                    "\"" + projectName + "\" is no longer in the workspace: " + project.FullName);
            }

            // Refusal 3.
            if (string.IsNullOrWhiteSpace(destinationDirectory))
            {
                throw new ProjectExportRefusedException("No destination folder was chosen.");
            }

            string destination = Path.GetFullPath(destinationDirectory);

            // Checked before the existence test below, because a file path fails
            // both and only this message describes what is actually wrong.
            if (File.Exists(destination))
            {
                throw new ProjectExportRefusedException(
                    "That destination is a file, not a folder: " + destination);
            }

            if (!Directory.Exists(destination))
            {
                throw new ProjectExportRefusedException(
                    "That destination folder no longer exists: " + destination);
            }

            // Refusal 2, checked BEFORE refusal 1 for the reason
            // ProjectImport.Copy already records about its own overlapping pair:
            // when both are true only the more specific one describes what the
            // engineer actually did.
            if (ProjectImport.IsSameOrBeneath(project.FullName, destination))
            {
                bool destinationIsTheProject =
                    ProjectImport.IsSameOrBeneath(destination, project.FullName);

                throw new ProjectExportRefusedException(
                    destinationIsTheProject
                        ? "That is the project's own folder inside the product's workspace. "
                          + "Choose the folder where you keep " + projectName + " in TwinCAT."
                        : "That folder contains the product's own copy of \"" + projectName
                          + "\" (" + project.FullName
                          + "). Exporting into it would write over the product's own workspace. "
                          + "Choose a folder outside it.");
            }

            // Refusal 1.
            if (ProjectImport.IsSameOrBeneath(destination, root))
            {
                throw new ProjectExportRefusedException(
                    "That destination is inside the product's own workspace. Choose a folder "
                    + "outside it - getting the project out of the workspace is the point.");
            }

            var toCopy = new List<string>();
            var skipped = new List<string>();
            Enumerate(project, project.FullName, toCopy, skipped);

            List<string> toReplace = toCopy
                .Where(relative => File.Exists(Path.Combine(destination, relative)))
                .ToList();

            string backupDirectory = Path.Combine(
                Path.GetFullPath(dataDirectory),
                BackupDirectoryName,
                projectName + "-" + timestampUtc
                    .ToUniversalTime()
                    .ToString("yyyyMMdd-HHmmss", CultureInfo.InvariantCulture));

            return new ProjectExportPlan(
                projectName,
                project.FullName,
                destination,
                backupDirectory,
                toCopy,
                toReplace,
                skipped);
        }

        /// <summary>
        /// Decide the export against the clock. The launcher's entry point; the
        /// tests use the overload that takes an explicit timestamp.
        /// </summary>
        public static ProjectExportPlan Plan(
            string projectName,
            string projectsRoot,
            string destinationDirectory,
            string dataDirectory) =>
            Plan(projectName, projectsRoot, destinationDirectory, dataDirectory, DateTimeOffset.UtcNow);

        /// <summary>
        /// Carry out a plan the engineer has agreed to.
        ///
        /// The backup is taken **whole, first**. That ordering is the only
        /// guarantee on offer: a failure part way leaves a destination holding a
        /// mixture of old and new files, and the honest thing to do is say so and
        /// point at the backup rather than attempt an undo that could fail for
        /// the same reason the write did.
        /// </summary>
        /// <exception cref="ProjectExportInterruptedException">
        /// When a copy fails after the backup completed.
        /// </exception>
        public static ProjectExportResult Write(ProjectExportPlan plan)
        {
            foreach (string relative in plan.ToReplace)
            {
                string backupTarget = Path.Combine(plan.BackupDirectory, relative);
                Directory.CreateDirectory(Path.GetDirectoryName(backupTarget)!);
                File.Copy(Path.Combine(plan.Destination, relative), backupTarget, overwrite: false);
            }

            var written = new List<string>();

            foreach (string relative in plan.ToCopy)
            {
                string target = Path.Combine(plan.Destination, relative);

                try
                {
                    Directory.CreateDirectory(Path.GetDirectoryName(target)!);
                    File.Copy(Path.Combine(plan.SourceDirectory, relative), target, overwrite: true);
                    written.Add(relative);
                }
                catch (Exception ex) when (ex is IOException || ex is UnauthorizedAccessException)
                {
                    throw new ProjectExportInterruptedException(
                        string.Format(
                            CultureInfo.InvariantCulture,
                            "The export stopped at \"{0}\" ({1}). {2} of {3} file(s) had already "
                            + "been written to {4}, so that folder now holds a mixture of old and "
                            + "new. Every file this export was going to replace was copied to {5} "
                            + "before anything was written, so nothing is lost - but this is not "
                            + "an undo. Check that folder before exporting again.",
                            relative,
                            ex.Message,
                            written.Count,
                            plan.ToCopy.Count,
                            plan.Destination,
                            plan.BackupDirectory),
                        plan.BackupDirectory,
                        written,
                        ex);
                }
            }

            return new ProjectExportResult(
                plan.ProjectName,
                plan.Destination,
                plan.ToReplace.Count > 0 ? plan.BackupDirectory : string.Empty,
                written,
                plan.ToReplace,
                plan.Skipped);
        }

        /// <summary>
        /// Walk the workspace copy and decide, without writing anything, what
        /// would be exported.
        ///
        /// This deliberately mirrors <c>ProjectImport</c>'s own private walk
        /// rather than reusing it, because widening that method would refactor
        /// the importer and 20 passing tests to serve a new caller. What must not
        /// drift is the SET, and that is shared outright through
        /// <see cref="ProjectImport.SourceSuffixes"/> and pinned directly by
        /// <c>Plan_EnumeratesExactlyWhatTheImporterWouldCopy</c>, which runs a
        /// real import and a real plan over one tree and compares them.
        /// </summary>
        private static void Enumerate(
            DirectoryInfo directory,
            string sourceRoot,
            List<string> toCopy,
            List<string> skipped)
        {
            foreach (FileSystemInfo entry in directory
                .EnumerateFileSystemInfos()
                .OrderBy(e => e.FullName, StringComparer.OrdinalIgnoreCase))
            {
                string relative = Path.GetRelativePath(sourceRoot, entry.FullName);

                // A reparse point inside the workspace copy is not expected -
                // ProjectImport refuses to create one - but the workspace is a
                // directory on the engineer's machine and nothing stops them
                // putting one there. Not traversed, same as on the way in.
                if ((entry.Attributes & FileAttributes.ReparsePoint) != 0)
                {
                    skipped.Add(relative + " (symlink or junction - not followed)");
                    continue;
                }

                if (entry is DirectoryInfo child)
                {
                    Enumerate(child, sourceRoot, toCopy, skipped);
                    continue;
                }

                if (!ProjectImport.SourceSuffixes.Any(s =>
                    string.Equals(Path.GetExtension(entry.Name), s, StringComparison.OrdinalIgnoreCase)))
                {
                    skipped.Add(relative + " (not a TwinCAT container)");
                    continue;
                }

                toCopy.Add(relative);
            }
        }
    }
}
