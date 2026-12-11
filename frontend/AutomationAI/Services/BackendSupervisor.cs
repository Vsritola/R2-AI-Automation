using System;
using System.Diagnostics;
using System.IO;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using AutomationAI.Native;

namespace AutomationAI.Services
{
    public class BootstrapHandshake
    {
        public int port { get; set; }
        public int pid { get; set; }
        public string api_version { get; set; } = string.Empty;

        public static BootstrapHandshake Parse(string jsonLine)
        {
            if (string.IsNullOrWhiteSpace(jsonLine))
            {
                throw new ArgumentException("Handshake JSON line cannot be null or empty.", nameof(jsonLine));
            }

            var handshake = JsonSerializer.Deserialize<BootstrapHandshake>(jsonLine.Trim());
            if (handshake == null || handshake.port <= 0)
            {
                throw new InvalidOperationException($"Invalid bootstrap handshake payload: {jsonLine}");
            }

            return handshake;
        }
    }

    /// <summary>
    /// Raised when the freshly spawned backend could not be assigned to the
    /// Windows Job Object.
    ///
    /// This is deliberately fatal and non-retryable. A backend outside the job
    /// has no <c>KILL_ON_JOB_CLOSE</c> backstop, so a hard kill of the frontend
    /// would orphan it -- exactly the guarantee acceptance criterion 6 proves.
    /// Silently discarding the <c>AddProcess</c> return value (the previous
    /// behaviour) would keep working right up until the moment it mattered.
    /// </summary>
    public sealed class JobObjectAssignmentException : Exception
    {
        public JobObjectAssignmentException(int processId, int win32Error)
            : base($"Failed to assign backend process {processId} to the Job Object "
                   + $"(Win32 error {win32Error}). Refusing to run an unsupervised backend.")
        {
            ProcessId = processId;
            Win32Error = win32Error;
        }

        public int ProcessId { get; }

        public int Win32Error { get; }
    }

    /// <summary>
    /// Timeouts and bounded-backoff limits for the supervisor. Tests tighten
    /// these; production uses <see cref="Default"/>.
    /// </summary>
    public sealed record SupervisorPolicy
    {
        public static SupervisorPolicy Default { get; } = new SupervisorPolicy();

        /// <summary>Total launch attempts (initial or post-crash) before landing in Failed.</summary>
        public int MaxAttempts { get; init; } = 5;

        public TimeSpan InitialBackoff { get; init; } = TimeSpan.FromMilliseconds(250);

        public TimeSpan MaxBackoff { get; init; } = TimeSpan.FromSeconds(4);

        public TimeSpan HandshakeTimeout { get; init; } = TimeSpan.FromSeconds(20);

        public TimeSpan HealthTimeout { get; init; } = TimeSpan.FromSeconds(20);

        public TimeSpan GracefulShutdownTimeout { get; init; } = TimeSpan.FromSeconds(3);

        public TimeSpan KillTimeout { get; init; } = TimeSpan.FromSeconds(3);
    }

    /// <summary>
    /// Owns the lifetime of the local Python backend process: launch, bootstrap
    /// handshake, health verification, pipe draining, crash-restart with bounded
    /// backoff, and graceful-then-kill shutdown.
    ///
    /// Threading contract (DEF-02): every public operation is asynchronous and
    /// never blocks the calling thread on I/O. There is no
    /// <c>.GetAwaiter().GetResult()</c> in this file. The one synchronous path
    /// that remains, <see cref="Stop"/>, is deliberately implemented with
    /// synchronous primitives (<c>HttpClient.Send</c>, <c>WaitForExit</c>)
    /// rather than by blocking on a task, so <see cref="Dispose"/> stays usable
    /// from synchronous call sites without sync-over-async.
    /// </summary>
    public sealed class BackendSupervisor : IDisposable
    {
        public const string DataDirectoryEnvironmentVariable = "AUTOMATIONAI_DATA_DIR";
        public const string TokenEnvironmentVariable = "AUTOMATIONAI_IPC_TOKEN";
        public const string WorkspaceDirectoryEnvironmentVariable = "AUTOMATIONAI_WORKSPACE_DIR";
        public const string ProjectsDirectoryEnvironmentVariable = "AUTOMATIONAI_PROJECTS_DIR";

        /// <summary>Leaf name of the projects root inside the workspace.</summary>
        public const string ProjectsDirectoryName = "projects";

        private readonly BackendLog _log;
        private readonly SupervisorPolicy _policy;
        private readonly object _sync = new object();

        private Process? _process;
        private JobObject? _jobObject;
        private Task? _stdoutDrain;
        private Task? _restartTask;
        private CancellationTokenSource? _lifetimeCts;
        private LaunchRequest _launchRequest = new LaunchRequest(null, null, null);
        private bool _supervising;
        private bool _stopRequested;
        private bool _disposed;

        public BackendSupervisor(BackendLog? log = null, SupervisorPolicy? policy = null)
        {
            _log = log ?? BackendLog.Default;
            _policy = policy ?? SupervisorPolicy.Default;
            Status = ConnectionStatus.Stopped(_log.CurrentLogPath);
        }

        /// <summary>Raised on every connection state transition. Not marshalled to any thread.</summary>
        public event EventHandler<ConnectionStatus>? StatusChanged;

        public ConnectionStatus Status { get; private set; }

        public int BoundPort { get; private set; }

        public int BackendPid { get; private set; }

        public string ApiVersion { get; private set; } = string.Empty;

        public string BearerToken { get; private set; } = string.Empty;

        /// <summary>Authenticated client for the currently connected backend, rebuilt on every restart.</summary>
        public IpcClient? Client { get; private set; }

        public string LogFilePath => _log.CurrentLogPath;

        /// <summary>True when the launched backend was the frozen PyInstaller bundle.</summary>
        public bool IsFrozenBackend { get; private set; }

        /// <summary>Number of crash-triggered restart sequences begun since construction.</summary>
        public int RestartCount { get; private set; }

        /// <summary>True when the last stop exited the backend via POST /shutdown, not Kill.</summary>
        public bool LastShutdownUsedGracefulEndpoint { get; private set; }

        /// <summary>True when the last stop had to fall back to Kill(entireProcessTree).</summary>
        public bool LastShutdownUsedKill { get; private set; }

        public bool IsRunning
        {
            get
            {
                Process? process;
                lock (_sync)
                {
                    process = _process;
                }

                if (process == null)
                {
                    return false;
                }

                try
                {
                    return !process.HasExited;
                }
                catch (InvalidOperationException)
                {
                    return false;
                }
            }
        }

        /// <summary>
        /// Resolve the backend executable. Returns an explicit <c>IsFrozen</c>
        /// flag instead of forcing callers to compare the executable against the
        /// string "python", which was a sentinel waiting to break.
        /// </summary>
        public static (string Executable, string Arguments, bool IsFrozen) ResolveBackendLaunch(string baseDirectory)
        {
            string frozenExecutable = Path.Combine(baseDirectory, "backend", "AutomationAIBackend.exe");
            if (File.Exists(frozenExecutable))
            {
                return (frozenExecutable, string.Empty, true);
            }

            return ("python", "-m backend.app.main", false);
        }

        /// <summary>
        /// Per-user data directory handed to the child process, completing the
        /// DEF-05 fix on the frontend side rather than relying on the backend's
        /// own fallback. Never points inside the hash-manifested install payload.
        /// </summary>
        public static string ResolveDataDirectory()
        {
            string? overridden = Environment.GetEnvironmentVariable(DataDirectoryEnvironmentVariable);
            if (!string.IsNullOrWhiteSpace(overridden))
            {
                return overridden!;
            }

            string localAppData = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (string.IsNullOrEmpty(localAppData))
            {
                localAppData = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
                    "AppData",
                    "Local");
            }

            return Path.Combine(localAppData, "AutomationAI", "data");
        }

        /// <summary>
        /// Per-user workspace the backend runs in, and the parent of the projects
        /// root (DEF-45, record 0058 decisions 1 and 9). Resolves exactly as
        /// <see cref="ResolveDataDirectory"/> does, and is a deliberate SIBLING of
        /// it rather than a child: P6-C's write-containment test asserts the
        /// backend writes nothing outside the union of the data directory and the
        /// project directory, and nesting one inside the other would collapse that
        /// union to a single term and leave the test passing while asserting less
        /// (0058 decision 2).
        /// </summary>
        public static string ResolveWorkspaceDirectory()
        {
            string? overridden = Environment.GetEnvironmentVariable(WorkspaceDirectoryEnvironmentVariable);
            if (!string.IsNullOrWhiteSpace(overridden))
            {
                return overridden!;
            }

            string localAppData = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (string.IsNullOrEmpty(localAppData))
            {
                localAppData = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
                    "AppData",
                    "Local");
            }

            return Path.Combine(localAppData, "AutomationAI", "workspace");
        }

        /// <summary>
        /// The projects root handed to the backend: always
        /// <c>&lt;workspace&gt;\projects</c>. The backend refuses a root that is
        /// not inside its own working directory (project_walk.py:96-100), so this
        /// and the working directory are only meaningful as a pair -- see
        /// <see cref="EnsureWorkspaceDirectories"/> and BuildStartInfo.
        /// </summary>
        public static string ResolveProjectsDirectory()
        {
            return Path.Combine(ResolveWorkspaceDirectory(), ProjectsDirectoryName);
        }

        /// <summary>
        /// Creates the workspace and its projects root if absent and returns the
        /// workspace (0058 decision 1: "Both directories are created if absent").
        /// Creating the projects root creates the workspace as its parent.
        /// </summary>
        public static string EnsureWorkspaceDirectories()
        {
            Directory.CreateDirectory(ResolveProjectsDirectory());
            return ResolveWorkspaceDirectory();
        }

        /// <summary>
        /// The working directory the child process actually gets.
        ///
        /// A caller that named one keeps it -- that is the seam the xUnit suite
        /// has always used, and it is untouched. What changed for DEF-45 is the
        /// FALLBACK: it used to be the frozen executable's own folder, which is
        /// <c>{app}\backend</c>, the read-only hash-manifested install payload.
        /// The backend therefore had nowhere to keep a project, and ingest was
        /// refused outright in every installed product. It is now a writable
        /// per-user workspace, which is what lets someone who cannot set an
        /// environment variable get past step one (0058 decision 1).
        ///
        /// A non-frozen backend with no working directory named still inherits
        /// the launcher's, exactly as before: a development checkout runs
        /// <c>python -m backend.app.main</c>, which resolves against the current
        /// directory, and pointing that at the workspace would break it.
        /// </summary>
        public static string? ResolveChildWorkingDirectory(string? requested, bool isFrozen)
        {
            if (!string.IsNullOrEmpty(requested))
            {
                return requested;
            }

            return isFrozen ? EnsureWorkspaceDirectories() : null;
        }

        /// <summary>
        /// The projects root for a child running in
        /// <paramref name="childWorkingDirectory"/>.
        ///
        /// Derived from the working directory rather than resolved
        /// independently, because the backend refuses a root that is not inside
        /// its own working directory (project_walk.py:96-100) -- so the two
        /// values are only meaningful together and a single expression produces
        /// both. A caller-supplied directory is NOT created here: it belongs to
        /// the caller and this method does not write into it.
        /// </summary>
        public static string ResolveChildProjectsDirectory(string? childWorkingDirectory)
        {
            return string.IsNullOrEmpty(childWorkingDirectory)
                ? ResolveProjectsDirectory()
                : Path.Combine(childWorkingDirectory!, ProjectsDirectoryName);
        }

        public Task<bool> StartAsync(CancellationToken cancellationToken)
        {
            return StartAsync(null, null, null, cancellationToken);
        }

        /// <summary>
        /// Launch the backend and wait for it to become healthy, without ever
        /// blocking the calling thread. Returns true on success; on failure it
        /// publishes a <see cref="ConnectionState.Failed"/> status carrying the
        /// reason and the log path rather than throwing, so the shell can render
        /// an honest error state instead of swallowing the exception (DEF-01).
        /// </summary>
        public async Task<bool> StartAsync(
            string? pythonExecutable = null,
            string? moduleName = null,
            string? workingDirectory = null,
            CancellationToken cancellationToken = default)
        {
            ThrowIfDisposed();

            CancellationTokenSource lifetimeCts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
            CancellationTokenSource? previous;
            lock (_sync)
            {
                _stopRequested = false;
                _supervising = false;
                _launchRequest = new LaunchRequest(pythonExecutable, moduleName, workingDirectory);
                previous = _lifetimeCts;
                _lifetimeCts = lifetimeCts;
            }

            previous?.Dispose();
            _log.Info("Backend startup requested.");
            return await RunAttemptLoopAsync(TimeSpan.Zero, lifetimeCts.Token).ConfigureAwait(false);
        }

        /// <summary>
        /// Re-run the launch sequence after a terminal failure, at the user's
        /// request (the Retry affordance in the failure banner).
        /// </summary>
        public Task<bool> RetryAsync(CancellationToken cancellationToken = default)
        {
            LaunchRequest request;
            lock (_sync)
            {
                request = _launchRequest;
            }

            return StartAsync(
                request.PythonExecutable,
                request.ModuleName,
                request.WorkingDirectory,
                cancellationToken);
        }

        /// <summary>
        /// Graceful-then-kill shutdown: POST /shutdown with a short deadline,
        /// then Kill(entireProcessTree), then wait. The Job Object stays the
        /// backstop for abnormal frontend termination -- it is never the primary
        /// mechanism, which is the distinction acceptance criterion 6 tests.
        /// </summary>
        public async Task StopAsync(CancellationToken cancellationToken = default)
        {
            Process? process;
            Task? restartTask;
            lock (_sync)
            {
                _stopRequested = true;
                _supervising = false;
                process = _process;
                restartTask = _restartTask;
            }

            CancelLifetime();

            if (restartTask != null)
            {
                try
                {
                    await restartTask.ConfigureAwait(false);
                }
                catch (Exception ex)
                {
                    _log.Warn("Restart task ended with an error during stop: " + BackendLog.Describe(ex));
                }
            }

            lock (_sync)
            {
                process = _process;
            }

            LastShutdownUsedGracefulEndpoint = false;
            LastShutdownUsedKill = false;

            if (process == null || HasExitedSafely(process))
            {
                Publish(ConnectionStatus.Stopped(_log.CurrentLogPath));
                return;
            }

            bool accepted = await TryPostShutdownAsync(cancellationToken).ConfigureAwait(false);
            if (accepted
                && await WaitForExitAsync(process, _policy.GracefulShutdownTimeout, cancellationToken).ConfigureAwait(false))
            {
                LastShutdownUsedGracefulEndpoint = true;
                _log.Info($"Backend exited gracefully via /shutdown. exitCode={TryGetExitCode(process)}");
            }
            else
            {
                LastShutdownUsedKill = true;
                _log.Warn("Graceful shutdown unavailable or timed out; killing the backend process tree.");
                TryKill(process);
                await WaitForExitAsync(process, _policy.KillTimeout, CancellationToken.None).ConfigureAwait(false);
            }

            await DrainStdoutTaskAsync().ConfigureAwait(false);
            Publish(ConnectionStatus.Stopped(_log.CurrentLogPath));
        }

        /// <summary>
        /// Synchronous graceful-then-kill stop for <see cref="Dispose"/> and the
        /// existing synchronous call sites. Implemented with synchronous
        /// primitives on purpose: blocking a thread on an async task here would
        /// reintroduce exactly the sync-over-async pattern DEF-02 names.
        /// </summary>
        public void Stop()
        {
            Process? process;
            lock (_sync)
            {
                _stopRequested = true;
                _supervising = false;
                process = _process;
            }

            CancelLifetime();

            LastShutdownUsedGracefulEndpoint = false;
            LastShutdownUsedKill = false;

            if (process == null || HasExitedSafely(process))
            {
                return;
            }

            int gracefulMs = (int)_policy.GracefulShutdownTimeout.TotalMilliseconds;
            int killMs = (int)_policy.KillTimeout.TotalMilliseconds;

            if (TryPostShutdownSynchronously() && process.WaitForExit(gracefulMs))
            {
                LastShutdownUsedGracefulEndpoint = true;
                _log.Info($"Backend exited gracefully via /shutdown. exitCode={TryGetExitCode(process)}");
                return;
            }

            LastShutdownUsedKill = true;
            _log.Warn("Graceful shutdown unavailable or timed out; killing the backend process tree.");
            TryKill(process);
            process.WaitForExit(killMs);
        }

        public void Dispose()
        {
            lock (_sync)
            {
                if (_disposed)
                {
                    return;
                }

                _disposed = true;
            }

            try
            {
                Stop();
            }
            catch (Exception ex)
            {
                _log.Warn("Error while stopping the backend during dispose: " + BackendLog.Describe(ex));
            }

            Process? process;
            JobObject? jobObject;
            CancellationTokenSource? lifetimeCts;
            lock (_sync)
            {
                process = _process;
                jobObject = _jobObject;
                lifetimeCts = _lifetimeCts;
                _process = null;
                _jobObject = null;
                _lifetimeCts = null;
            }

            if (process != null)
            {
                process.ErrorDataReceived -= OnErrorDataReceived;
                process.Exited -= OnProcessExited;
                process.Dispose();
            }

            // Closing the Job Object handle last keeps KILL_ON_JOB_CLOSE as the
            // final backstop for anything the explicit stop above missed.
            jobObject?.Dispose();
            lifetimeCts?.Dispose();
        }

        private async Task<bool> RunAttemptLoopAsync(TimeSpan initialDelay, CancellationToken cancellationToken)
        {
            int maxAttempts = Math.Max(1, _policy.MaxAttempts);
            TimeSpan backoff = _policy.InitialBackoff;

            if (initialDelay > TimeSpan.Zero
                && !await DelayAsync(initialDelay, cancellationToken).ConfigureAwait(false))
            {
                Publish(ConnectionStatus.Stopped(_log.CurrentLogPath));
                return false;
            }

            for (int attempt = 1; attempt <= maxAttempts; attempt++)
            {
                if (IsStopRequested() || cancellationToken.IsCancellationRequested)
                {
                    Publish(ConnectionStatus.Stopped(_log.CurrentLogPath));
                    return false;
                }

                Publish(ConnectionStatus.Connecting(_log.CurrentLogPath, attempt, maxAttempts));

                try
                {
                    await LaunchOnceAsync(cancellationToken).ConfigureAwait(false);
                    Publish(ConnectionStatus.Connected(_log.CurrentLogPath, BoundPort, BackendPid, ApiVersion));
                    _log.Info(
                        $"Backend connected. attempt={attempt} port={BoundPort} pid={BackendPid} "
                        + $"api={ApiVersion} frozen={IsFrozenBackend}");
                    return true;
                }
                catch (JobObjectAssignmentException ex)
                {
                    _log.Error("Job Object assignment failed; refusing to supervise an unreapable backend.", ex);
                    Publish(ConnectionStatus.Failed(
                        _log.CurrentLogPath, attempt, maxAttempts, BackendLog.Describe(ex)));
                    return false;
                }
                catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
                {
                    _log.Info("Backend launch cancelled.");
                    CleanUpFailedAttempt();
                    Publish(ConnectionStatus.Stopped(_log.CurrentLogPath));
                    return false;
                }
                catch (Exception ex)
                {
                    CleanUpFailedAttempt();
                    _log.Error($"Backend launch attempt {attempt} of {maxAttempts} failed.", ex);

                    if (attempt >= maxAttempts)
                    {
                        Publish(ConnectionStatus.Failed(
                            _log.CurrentLogPath, attempt, maxAttempts, BackendLog.Describe(ex)));
                        return false;
                    }

                    Publish(ConnectionStatus.Retrying(
                        _log.CurrentLogPath, attempt + 1, maxAttempts, backoff, BackendLog.Describe(ex)));

                    if (!await DelayAsync(backoff, cancellationToken).ConfigureAwait(false))
                    {
                        Publish(ConnectionStatus.Stopped(_log.CurrentLogPath));
                        return false;
                    }

                    backoff = NextBackoff(backoff);
                }
            }

            return false;
        }

        private async Task LaunchOnceAsync(CancellationToken cancellationToken)
        {
            CleanUpFailedAttempt();

            string bearerToken = GenerateSecureBearerToken();
            ProcessStartInfo startInfo = BuildStartInfo(bearerToken);
            JobObject jobObject = EnsureJobObject();

            var process = new Process { StartInfo = startInfo, EnableRaisingEvents = true };
            process.ErrorDataReceived += OnErrorDataReceived;
            process.Exited += OnProcessExited;

            lock (_sync)
            {
                _process = process;
            }

            BearerToken = bearerToken;
            Client = null;
            BoundPort = 0;
            BackendPid = 0;
            ApiVersion = string.Empty;

            // Process creation, pipe setup, and Job Object assignment are
            // synchronous Win32 calls. Pushing them to the thread pool keeps the
            // caller's thread -- the WPF dispatcher in production -- free to pump
            // messages for the entire startup sequence (DEF-02).
            await Task.Run(
                () =>
                {
                    process.Start();

                    // Drain stderr from the first instant: an undrained
                    // redirected pipe fills its OS buffer and blocks the backend
                    // mid-write, which the health poll then misdiagnoses as a
                    // hang (F-08).
                    process.BeginErrorReadLine();

                    if (!jobObject.AddProcess(process))
                    {
                        int win32Error = Marshal.GetLastWin32Error();

                        // Kill the child we just spawned before surfacing the
                        // failure, so a lost KILL_ON_JOB_CLOSE can never leak an
                        // unsupervised backend (F-09).
                        TryKill(process);
                        throw new JobObjectAssignmentException(process.Id, win32Error);
                    }
                },
                cancellationToken).ConfigureAwait(false);

            _log.Info($"Backend process started. pid={process.Id} frozen={IsFrozenBackend}");

            string? handshakeLine = await ReadHandshakeLineAsync(process, cancellationToken).ConfigureAwait(false);
            if (string.IsNullOrWhiteSpace(handshakeLine))
            {
                throw new InvalidOperationException(
                    "Failed to read bootstrap handshake from backend stdout: the stream closed first "
                    + $"(process exit code {TryGetExitCode(process)}). See {_log.CurrentLogPath} for backend output.");
            }

            BootstrapHandshake handshake = BootstrapHandshake.Parse(handshakeLine!);
            BoundPort = handshake.port;
            BackendPid = handshake.pid;
            ApiVersion = handshake.api_version;

            // Keep consuming stdout after the handshake line for the same
            // buffer-pressure reason the stderr drain exists.
            _stdoutDrain = Task.Run(() => DrainStandardOutputAsync(process));

            await VerifyBackendReadinessAsync(process, BoundPort, cancellationToken).ConfigureAwait(false);

            Client = new IpcClient(BoundPort, bearerToken);
            lock (_sync)
            {
                _supervising = !_stopRequested;
            }
        }

        private async Task<string?> ReadHandshakeLineAsync(Process process, CancellationToken cancellationToken)
        {
            Task<string?> readTask = process.StandardOutput.ReadLineAsync();
            using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
            Task timeoutTask = Task.Delay(_policy.HandshakeTimeout, timeoutCts.Token);

            Task completed = await Task.WhenAny(readTask, timeoutTask).ConfigureAwait(false);
            timeoutCts.Cancel();

            if (!ReferenceEquals(completed, readTask))
            {
                // Kill first so the abandoned read observes EOF rather than
                // leaking a pending pipe read for the process lifetime.
                TryKill(process);
                cancellationToken.ThrowIfCancellationRequested();
                throw new TimeoutException(
                    "Backend did not emit a bootstrap handshake within "
                    + $"{_policy.HandshakeTimeout.TotalSeconds:0.##}s.");
            }

            return await readTask.ConfigureAwait(false);
        }

        private async Task DrainStandardOutputAsync(Process process)
        {
            try
            {
                StreamReader reader = process.StandardOutput;
                string? line;
                while ((line = await reader.ReadLineAsync().ConfigureAwait(false)) != null)
                {
                    _log.Info("[backend-stdout] " + line);
                }
            }
            catch (Exception ex)
            {
                _log.Warn("Backend stdout drain ended: " + BackendLog.Describe(ex));
            }
        }

        private async Task VerifyBackendReadinessAsync(Process process, int port, CancellationToken cancellationToken)
        {
            using var client = new HttpClient
            {
                BaseAddress = new Uri($"http://127.0.0.1:{port}/"),
                Timeout = TimeSpan.FromSeconds(5)
            };

            var deadline = DateTimeOffset.UtcNow + _policy.HealthTimeout;
            TimeSpan backoff = TimeSpan.FromMilliseconds(100);
            Exception? lastError = null;

            while (DateTimeOffset.UtcNow < deadline)
            {
                cancellationToken.ThrowIfCancellationRequested();

                if (HasExitedSafely(process))
                {
                    throw new InvalidOperationException(
                        $"Backend exited during health verification with exit code {TryGetExitCode(process)}.");
                }

                try
                {
                    using HttpResponseMessage response =
                        await client.GetAsync("health", cancellationToken).ConfigureAwait(false);
                    if (response.IsSuccessStatusCode)
                    {
                        return;
                    }

                    lastError = new HttpRequestException($"/health returned {(int)response.StatusCode}.");
                }
                catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
                {
                    throw;
                }
                catch (Exception ex)
                {
                    // Connection refused / transient startup lag.
                    lastError = ex;
                }

                await Task.Delay(backoff, cancellationToken).ConfigureAwait(false);
                backoff = TimeSpan.FromMilliseconds(Math.Min(backoff.TotalMilliseconds * 2, 1000));
            }

            throw new TimeoutException(
                $"Backend health check failed on port {port} after {_policy.HealthTimeout.TotalSeconds:0.##}s."
                + (lastError == null ? string.Empty : " Last error: " + BackendLog.Describe(lastError)));
        }

        private void OnErrorDataReceived(object sender, DataReceivedEventArgs e)
        {
            if (!string.IsNullOrEmpty(e.Data))
            {
                _log.BackendStdErr(e.Data!);
            }
        }

        private void OnProcessExited(object? sender, EventArgs e)
        {
            if (sender is not Process process)
            {
                return;
            }

            int exitCode = TryGetExitCode(process);
            bool shouldRestart;
            lock (_sync)
            {
                shouldRestart = _supervising
                    && !_stopRequested
                    && !_disposed
                    && ReferenceEquals(process, _process);
                if (shouldRestart)
                {
                    _supervising = false;
                }
            }

            _log.Warn($"Backend process exited unexpectedly. exitCode={exitCode} restart={shouldRestart}");

            if (!shouldRestart)
            {
                return;
            }

            CancellationToken token;
            lock (_sync)
            {
                if (_restartTask != null && !_restartTask.IsCompleted)
                {
                    return;
                }

                token = _lifetimeCts?.Token ?? CancellationToken.None;
                RestartCount++;
                _restartTask = Task.Run(() => RunAttemptLoopAsync(_policy.InitialBackoff, token));
            }
        }

        private ProcessStartInfo BuildStartInfo(string bearerToken)
        {
            LaunchRequest request;
            lock (_sync)
            {
                request = _launchRequest;
            }

            string executable;
            string arguments;
            bool isFrozen = false;
            string? resolvedWorkingDirectory = request.WorkingDirectory;

            if (request.PythonExecutable == null && request.ModuleName == null)
            {
                var resolved = ResolveBackendLaunch(AppContext.BaseDirectory);
                executable = resolved.Executable;
                arguments = resolved.Arguments;
                isFrozen = resolved.IsFrozen;
            }
            else
            {
                executable = request.PythonExecutable ?? "python";
                arguments = $"-m {request.ModuleName ?? "backend.app.main"}";
            }

            IsFrozenBackend = isFrozen;
            resolvedWorkingDirectory = ResolveChildWorkingDirectory(resolvedWorkingDirectory, isFrozen);

            var startInfo = new ProcessStartInfo
            {
                FileName = executable,
                Arguments = arguments,
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true
            };

            if (!string.IsNullOrEmpty(resolvedWorkingDirectory))
            {
                startInfo.WorkingDirectory = resolvedWorkingDirectory;
            }

            startInfo.EnvironmentVariables[TokenEnvironmentVariable] = bearerToken;
            startInfo.EnvironmentVariables["PORT"] = "0";
            startInfo.EnvironmentVariables[DataDirectoryEnvironmentVariable] = ResolveDataDirectory();

            // 0058 decision 9. Declared here beside the other three rather than
            // inherited from the launcher's environment, even though inheritance
            // would work: BuildStartInfo is the one place that states what the
            // backend runs under, and a reader who finds three variables here and
            // a fourth arriving invisibly is the reader who wrote DEF-45.
            //
            // Set UNCONDITIONALLY, overriding any pre-existing value. A user-scope
            // AUTOMATIONAI_PROJECTS_DIR cannot be honoured safely: runbook section 6
            // used to call the relative "projects" and the absolute
            // <INSTALL>\backend\projects equivalent, and after the workspace move
            // only the relative form still resolves -- the launcher cannot tell
            // which the engineer used, and one of them is now wrong.
            //
            // Derived from the working directory the child will actually get, so
            // the pair the backend compares can never disagree.
            startInfo.EnvironmentVariables[ProjectsDirectoryEnvironmentVariable] =
                ResolveChildProjectsDirectory(resolvedWorkingDirectory);

            return startInfo;
        }

        private JobObject EnsureJobObject()
        {
            lock (_sync)
            {
                _jobObject ??= new JobObject("AutomationAI_Backend_Job");
                return _jobObject;
            }
        }

        private async Task<bool> TryPostShutdownAsync(CancellationToken cancellationToken)
        {
            int port = BoundPort;
            string token = BearerToken;
            if (port <= 0)
            {
                return false;
            }

            try
            {
                using HttpClient client = CreateShutdownClient(port, token);
                using HttpResponseMessage response =
                    await client.PostAsync("shutdown", null, cancellationToken).ConfigureAwait(false);
                _log.Info($"POST /shutdown returned {(int)response.StatusCode}.");
                return response.IsSuccessStatusCode;
            }
            catch (Exception ex)
            {
                _log.Warn("Graceful /shutdown request failed: " + BackendLog.Describe(ex));
                return false;
            }
        }

        private bool TryPostShutdownSynchronously()
        {
            int port = BoundPort;
            string token = BearerToken;
            if (port <= 0)
            {
                return false;
            }

            try
            {
                using HttpClient client = CreateShutdownClient(port, token);
                using var request = new HttpRequestMessage(HttpMethod.Post, "shutdown");
                using HttpResponseMessage response = client.Send(request);
                _log.Info($"POST /shutdown returned {(int)response.StatusCode}.");
                return response.IsSuccessStatusCode;
            }
            catch (Exception ex)
            {
                _log.Warn("Graceful /shutdown request failed: " + BackendLog.Describe(ex));
                return false;
            }
        }

        private HttpClient CreateShutdownClient(int port, string token)
        {
            var client = new HttpClient
            {
                BaseAddress = new Uri($"http://127.0.0.1:{port}/"),
                Timeout = _policy.GracefulShutdownTimeout
            };

            if (!string.IsNullOrEmpty(token))
            {
                client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", token);
            }

            return client;
        }

        private async Task<bool> WaitForExitAsync(Process process, TimeSpan timeout, CancellationToken cancellationToken)
        {
            using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
            timeoutCts.CancelAfter(timeout);

            try
            {
                await process.WaitForExitAsync(timeoutCts.Token).ConfigureAwait(false);
                return true;
            }
            catch (OperationCanceledException)
            {
                return HasExitedSafely(process);
            }
            catch (Exception ex)
            {
                _log.Warn("WaitForExit failed: " + BackendLog.Describe(ex));
                return HasExitedSafely(process);
            }
        }

        private async Task DrainStdoutTaskAsync()
        {
            Task? drain = _stdoutDrain;
            if (drain == null)
            {
                return;
            }

            try
            {
                await drain.ConfigureAwait(false);
            }
            catch (Exception ex)
            {
                _log.Warn("Backend stdout drain faulted: " + BackendLog.Describe(ex));
            }
        }

        private void CleanUpFailedAttempt()
        {
            Process? process;
            lock (_sync)
            {
                process = _process;
                _process = null;
                _supervising = false;
            }

            if (process == null)
            {
                return;
            }

            process.ErrorDataReceived -= OnErrorDataReceived;
            process.Exited -= OnProcessExited;

            if (!HasExitedSafely(process))
            {
                TryKill(process);
            }

            try
            {
                process.Dispose();
            }
            catch (Exception ex)
            {
                _log.Warn("Failed to dispose a backend process handle: " + BackendLog.Describe(ex));
            }

            Client = null;
        }

        private void CancelLifetime()
        {
            CancellationTokenSource? lifetimeCts;
            lock (_sync)
            {
                lifetimeCts = _lifetimeCts;
            }

            try
            {
                lifetimeCts?.Cancel();
            }
            catch (ObjectDisposedException)
            {
                // Already torn down.
            }
        }

        private bool IsStopRequested()
        {
            lock (_sync)
            {
                return _stopRequested || _disposed;
            }
        }

        private void ThrowIfDisposed()
        {
            lock (_sync)
            {
                if (_disposed)
                {
                    throw new ObjectDisposedException(nameof(BackendSupervisor));
                }
            }
        }

        private void Publish(ConnectionStatus status)
        {
            Status = status;
            StatusChanged?.Invoke(this, status);
        }

        private TimeSpan NextBackoff(TimeSpan current)
        {
            double doubled = current.TotalMilliseconds * 2;
            return TimeSpan.FromMilliseconds(Math.Min(doubled, _policy.MaxBackoff.TotalMilliseconds));
        }

        private static async Task<bool> DelayAsync(TimeSpan delay, CancellationToken cancellationToken)
        {
            try
            {
                await Task.Delay(delay, cancellationToken).ConfigureAwait(false);
                return true;
            }
            catch (OperationCanceledException)
            {
                return false;
            }
        }

        private static string GenerateSecureBearerToken()
        {
            byte[] bytes = new byte[32];
            using (var rng = RandomNumberGenerator.Create())
            {
                rng.GetBytes(bytes);
            }

            return Convert.ToHexString(bytes).ToLowerInvariant();
        }

        private static bool HasExitedSafely(Process process)
        {
            try
            {
                return process.HasExited;
            }
            catch (InvalidOperationException)
            {
                return true;
            }
        }

        private static int TryGetExitCode(Process process)
        {
            try
            {
                return process.HasExited ? process.ExitCode : int.MinValue;
            }
            catch (Exception)
            {
                return int.MinValue;
            }
        }

        private static void TryKill(Process process)
        {
            try
            {
                if (!process.HasExited)
                {
                    process.Kill(entireProcessTree: true);
                }
            }
            catch (Exception)
            {
                // The process may have exited between the check and the kill.
            }
        }

        private sealed record LaunchRequest(string? PythonExecutable, string? ModuleName, string? WorkingDirectory);
    }
}
