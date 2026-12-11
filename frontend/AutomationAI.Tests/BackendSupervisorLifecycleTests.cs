using System;
using System.Collections.Concurrent;
using System.Diagnostics;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
using AutomationAI.Services;
using Xunit;

namespace AutomationAI.Tests
{
    /// <summary>
    /// Every suite that launches a real backend shares one named Job Object and
    /// one jobs database, so they must never run concurrently: a second live
    /// handle to the same named Job Object defeats KILL_ON_JOB_CLOSE and would
    /// break the acceptance-criterion-6 reap assertion.
    /// </summary>
    [CollectionDefinition(BackendProcessCollection.Name, DisableParallelization = true)]
    public class BackendProcessCollection
    {
        public const string Name = "BackendProcess";
    }

    [Collection(BackendProcessCollection.Name)]
    public class BackendSupervisorLifecycleTests : IDisposable
    {
        /// <summary>
        /// Longest single synchronous span the startup path may occupy on the
        /// calling (UI) thread. The pre-DEF-02 implementation blocked this
        /// thread for the entire multi-second launch sequence.
        /// </summary>
        private static readonly TimeSpan MaxAllowedBlockingSpan = TimeSpan.FromMilliseconds(250);

        private static readonly string StubBackendSource = string.Join(
            Environment.NewLine,
            "import json",
            "import os",
            "import sys",
            "from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer",
            "",
            "",
            "class Handler(BaseHTTPRequestHandler):",
            "    def _respond(self, code, body=b''):",
            "        self.send_response(code)",
            "        self.send_header('Content-Type', 'application/json')",
            "        self.send_header('Content-Length', str(len(body)))",
            "        self.end_headers()",
            "        if body:",
            "            self.wfile.write(body)",
            "",
            "    def do_GET(self):",
            "        if self.path.startswith('/health'):",
            "            self._respond(200, b'{\"status\": \"ok\"}')",
            "        else:",
            "            self._respond(404)",
            "",
            "    def do_POST(self):",
            "        self._respond(404)",
            "",
            "    def log_message(self, fmt, *args):",
            "        pass",
            "",
            "",
            "def main():",
            "    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)",
            "    handshake = {'port': server.server_address[1], 'pid': os.getpid(), 'api_version': 'stub'}",
            "    sys.stdout.write(json.dumps(handshake) + '\\n')",
            "    sys.stdout.flush()",
            "    server.serve_forever()",
            "",
            "",
            "main()",
            "");

        private readonly string _scratchDirectory;

        public BackendSupervisorLifecycleTests()
        {
            _scratchDirectory = Path.Combine(
                Path.GetTempPath(),
                "AutomationAI-lifecycle-" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(_scratchDirectory);
        }

        public void Dispose()
        {
            try
            {
                Directory.Delete(_scratchDirectory, recursive: true);
            }
            catch (IOException)
            {
                // Scratch cleanup is best effort; a held log handle must not fail a test.
            }
            catch (UnauthorizedAccessException)
            {
            }

            GC.SuppressFinalize(this);
        }

        /// <summary>
        /// DEF-02 proof. Startup is driven from a single-threaded message pump
        /// standing in for the WPF dispatcher; the assertion is that no single
        /// synchronous span on that thread exceeds
        /// <see cref="MaxAllowedBlockingSpan"/> while the launch completes, and
        /// that the pump kept processing messages throughout. "It eventually
        /// connected" would not prove anything.
        /// </summary>
        [Fact]
        public async Task StartAsync_NeverBlocksTheCallingThread_WhileTheBackendLaunches()
        {
            string repositoryRoot = FindRepositoryRoot();
            using BackendSupervisor supervisor = CreateSupervisor();

            SynchronizationContext? originalContext = SynchronizationContext.Current;
            var pump = new PumpingSynchronizationContext();
            using var heartbeatCts = new CancellationTokenSource();
            Task<bool>? startTask = null;
            TimeSpan longestBlockedSpan;
            var totalStopwatch = Stopwatch.StartNew();

            try
            {
                SynchronizationContext.SetSynchronizationContext(pump);

                // Simulated UI message traffic: if the startup path blocks the
                // thread, these stop being pumped and the gap is measured.
                Task heartbeat = Task.Run(() => PostHeartbeatsAsync(pump, heartbeatCts.Token));

                pump.Post(
                    _ =>
                    {
                        startTask = supervisor.StartAsync(RepositoryPython(repositoryRoot), workingDirectory: repositoryRoot);
                        startTask.ContinueWith(
                            _ => pump.Complete(),
                            CancellationToken.None,
                            TaskContinuationOptions.None,
                            TaskScheduler.Default);
                    },
                    null);

                longestBlockedSpan = pump.Run(TimeSpan.FromMinutes(2));
                totalStopwatch.Stop();
                heartbeatCts.Cancel();
            }
            finally
            {
                SynchronizationContext.SetSynchronizationContext(originalContext);
            }

            Assert.NotNull(startTask);
            bool started = await startTask!;

            Assert.True(started, $"Backend did not start. See {supervisor.LogFilePath}");
            Assert.True(supervisor.BoundPort > 0);
            Assert.True(supervisor.BackendPid > 0);
            Assert.True(
                longestBlockedSpan < MaxAllowedBlockingSpan,
                $"Longest synchronous span on the calling thread was {longestBlockedSpan.TotalMilliseconds:0} ms, "
                + $"limit {MaxAllowedBlockingSpan.TotalMilliseconds:0} ms.");
            Assert.True(
                pump.ProcessedCount >= 5,
                $"Only {pump.ProcessedCount} messages were pumped during startup.");
            Assert.True(
                totalStopwatch.Elapsed > longestBlockedSpan * 3,
                $"Startup took {totalStopwatch.Elapsed.TotalMilliseconds:0} ms but the longest blocked span was "
                + $"{longestBlockedSpan.TotalMilliseconds:0} ms, which is not credibly non-blocking.");

            await supervisor.StopAsync();
        }

        /// <summary>
        /// Restart-with-backoff: the backend is killed externally, so the
        /// supervisor must observe the exit, relaunch with a fresh token and a
        /// fresh handshake, and reach Connected again under a different pid.
        /// </summary>
        [Fact]
        public async Task BackendKilledExternally_IsRestarted_AndReconnectsUnderANewPid()
        {
            string repositoryRoot = FindRepositoryRoot();
            using BackendSupervisor supervisor = CreateSupervisor();

            bool started = await supervisor.StartAsync(RepositoryPython(repositoryRoot), workingDirectory: repositoryRoot);
            Assert.True(started, $"Backend did not start. See {supervisor.LogFilePath}");

            int firstPid = supervisor.BackendPid;
            string firstToken = supervisor.BearerToken;
            Assert.True(firstPid > 0);
            Assert.Equal(ConnectionState.Connected, supervisor.Status.State);

            using (Process backend = Process.GetProcessById(firstPid))
            {
                backend.Kill();
                backend.WaitForExit(15000);
            }

            bool reconnected = await WaitForConditionAsync(
                () => supervisor.Status.State == ConnectionState.Connected
                    && supervisor.BackendPid > 0
                    && supervisor.BackendPid != firstPid,
                TimeSpan.FromSeconds(90));

            Assert.True(
                reconnected,
                $"Supervisor never reconnected. state={supervisor.Status.State} "
                + $"message={supervisor.Status.Message} log={supervisor.LogFilePath}");
            Assert.True(supervisor.RestartCount >= 1);
            Assert.NotEqual(firstToken, supervisor.BearerToken);
            Assert.NotNull(supervisor.Client);

            string health = await supervisor.Client!.GetHealthAsync();
            Assert.Contains("ok", health);

            await supervisor.StopAsync();
        }

        /// <summary>
        /// DEF-01 proof. An unlaunchable executable must land in a described
        /// Failed state rather than hanging, throwing out of startup, or being
        /// swallowed by a bare catch.
        /// </summary>
        [Fact]
        public async Task UnlaunchableBackend_ReachesFailedState_WithoutHangingOrThrowing()
        {
            string missingExecutable = Path.Combine(_scratchDirectory, "definitely-not-a-backend.exe");
            Assert.False(File.Exists(missingExecutable));

            using BackendSupervisor supervisor = CreateSupervisor(new SupervisorPolicy
            {
                MaxAttempts = 2,
                InitialBackoff = TimeSpan.FromMilliseconds(50),
                MaxBackoff = TimeSpan.FromMilliseconds(100),
                HandshakeTimeout = TimeSpan.FromSeconds(5),
                HealthTimeout = TimeSpan.FromSeconds(5)
            });

            var observed = new ConcurrentQueue<ConnectionStatus>();
            supervisor.StatusChanged += (_, status) => observed.Enqueue(status);

            var stopwatch = Stopwatch.StartNew();
            bool started = await supervisor.StartAsync(missingExecutable, "backend.app.main");
            stopwatch.Stop();

            Assert.False(started);
            Assert.Equal(ConnectionState.Failed, supervisor.Status.State);
            Assert.True(supervisor.Status.IsFailed);
            Assert.False(string.IsNullOrWhiteSpace(supervisor.Status.Message));
            Assert.False(string.IsNullOrWhiteSpace(supervisor.Status.FailureDetail));
            Assert.False(string.IsNullOrWhiteSpace(supervisor.Status.LogFilePath));
            Assert.False(supervisor.IsRunning);
            Assert.Contains(observed, status => status.State == ConnectionState.Connecting);
            Assert.Contains(observed, status => status.State == ConnectionState.Retrying);
            Assert.Contains(observed, status => status.State == ConnectionState.Failed);
            Assert.True(
                stopwatch.Elapsed < TimeSpan.FromSeconds(30),
                $"Failure path took {stopwatch.Elapsed.TotalSeconds:0.##}s, which suggests a hang.");
        }

        /// <summary>
        /// Graceful shutdown: a healthy backend must exit through POST /shutdown,
        /// with Kill reserved as the fallback and the Job Object as the backstop.
        /// </summary>
        [Fact]
        public async Task StopAsync_ExitsViaShutdownEndpoint_WhenTheBackendIsHealthy()
        {
            string repositoryRoot = FindRepositoryRoot();
            using BackendSupervisor supervisor = CreateSupervisor();

            bool started = await supervisor.StartAsync(RepositoryPython(repositoryRoot), workingDirectory: repositoryRoot);
            Assert.True(started, $"Backend did not start. See {supervisor.LogFilePath}");

            int backendPid = supervisor.BackendPid;
            await supervisor.StopAsync();

            Assert.True(
                supervisor.LastShutdownUsedGracefulEndpoint,
                $"Shutdown did not use POST /shutdown. See {supervisor.LogFilePath}");
            Assert.False(supervisor.LastShutdownUsedKill);
            Assert.Equal(ConnectionState.Stopped, supervisor.Status.State);

            await Task.Delay(1000);
            Assert.Throws<ArgumentException>(() => Process.GetProcessById(backendPid));
        }

        /// <summary>
        /// The same stop path must still terminate the backend inside the
        /// deadline when /shutdown is unreachable. The stub answers /health but
        /// has no /shutdown, so the kill fallback is exercised for real.
        /// </summary>
        [Fact]
        public async Task StopAsync_FallsBackToKill_WhenShutdownEndpointIsUnavailable()
        {
            string stubDirectory = Path.Combine(_scratchDirectory, "stub");
            Directory.CreateDirectory(stubDirectory);
            const string stubModule = "automationai_stub_backend";
            File.WriteAllText(Path.Combine(stubDirectory, stubModule + ".py"), StubBackendSource);

            using BackendSupervisor supervisor = CreateSupervisor(new SupervisorPolicy
            {
                MaxAttempts = 2,
                InitialBackoff = TimeSpan.FromMilliseconds(100),
                GracefulShutdownTimeout = TimeSpan.FromSeconds(3),
                KillTimeout = TimeSpan.FromSeconds(3)
            });

            bool started = await supervisor.StartAsync("python", stubModule, stubDirectory);
            Assert.True(started, $"Stub backend did not start. See {supervisor.LogFilePath}");

            int stubPid = supervisor.BackendPid;
            Assert.True(stubPid > 0);

            var stopwatch = Stopwatch.StartNew();
            await supervisor.StopAsync();
            stopwatch.Stop();

            Assert.False(supervisor.LastShutdownUsedGracefulEndpoint);
            Assert.True(supervisor.LastShutdownUsedKill);
            Assert.True(
                stopwatch.Elapsed < TimeSpan.FromSeconds(20),
                $"Stop took {stopwatch.Elapsed.TotalSeconds:0.##}s, past the graceful+kill deadline.");

            await Task.Delay(1000);
            Assert.Throws<ArgumentException>(() => Process.GetProcessById(stubPid));
        }

        private static async Task PostHeartbeatsAsync(PumpingSynchronizationContext pump, CancellationToken cancellationToken)
        {
            try
            {
                while (!cancellationToken.IsCancellationRequested)
                {
                    pump.Post(_ => { }, null);
                    await Task.Delay(10, cancellationToken).ConfigureAwait(false);
                }
            }
            catch (OperationCanceledException)
            {
                // Expected on teardown.
            }
        }

        private static async Task<bool> WaitForConditionAsync(Func<bool> condition, TimeSpan timeout)
        {
            var stopwatch = Stopwatch.StartNew();
            while (stopwatch.Elapsed < timeout)
            {
                if (condition())
                {
                    return true;
                }

                await Task.Delay(100).ConfigureAwait(false);
            }

            return condition();
        }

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
        /// The interpreter these tests launch the backend with, named explicitly
        /// instead of left to PATH resolution (DEF-27, decision 0021). Gates 1-6 of
        /// scripts/preflight.ps1 pin this same .venv; Gate 9 used to ask the OS for
        /// "python" and get whichever of this machine's candidates won PATH order,
        /// one of which carries a different minor version and a fastapi four minor
        /// releases ahead of backend/requirements.lock. Absence is raised here, by
        /// name, rather than left to surface as "Backend did not start".
        /// </summary>
        private static string RepositoryPython(string repositoryRoot)
        {
            string interpreter = Path.Combine(repositoryRoot, ".venv", "Scripts", "python.exe");
            if (!File.Exists(interpreter))
            {
                throw new InvalidOperationException(
                    $"Repo .venv interpreter not found at {interpreter}. Run scripts/preflight.ps1 first; its Gate 1 creates it. These tests name the interpreter deliberately and do not fall back to a bare python from PATH (DEF-27, decision 0021).");
            }

            return interpreter;
        }

        private BackendSupervisor CreateSupervisor(SupervisorPolicy? policy = null)
        {
            string logDirectory = Path.Combine(_scratchDirectory, "logs");
            Directory.CreateDirectory(logDirectory);
            return new BackendSupervisor(new BackendLog(logDirectory), policy);
        }

        /// <summary>
        /// Single-threaded message pump standing in for the WPF dispatcher. It
        /// records the longest interval between consecutive pump iterations,
        /// which is exactly the longest synchronous span that occupied the
        /// thread.
        /// </summary>
        private sealed class PumpingSynchronizationContext : SynchronizationContext
        {
            private readonly BlockingCollection<WorkItem> _queue = new BlockingCollection<WorkItem>();
            private int _processedCount;

            public int ProcessedCount => Volatile.Read(ref _processedCount);

            public override void Post(SendOrPostCallback d, object? state)
            {
                try
                {
                    if (!_queue.IsAddingCompleted)
                    {
                        _queue.Add(new WorkItem(d, state));
                    }
                }
                catch (InvalidOperationException)
                {
                    // The pump finished; late callbacks are dropped by design.
                }
            }

            public override void Send(SendOrPostCallback d, object? state) => d(state);

            public void Complete()
            {
                try
                {
                    _queue.CompleteAdding();
                }
                catch (ObjectDisposedException)
                {
                }
            }

            public TimeSpan Run(TimeSpan timeout)
            {
                var clock = Stopwatch.StartNew();
                TimeSpan longestGap = TimeSpan.Zero;
                TimeSpan previousIteration = clock.Elapsed;

                while (!_queue.IsCompleted)
                {
                    TimeSpan iteration = clock.Elapsed;
                    TimeSpan gap = iteration - previousIteration;
                    if (gap > longestGap)
                    {
                        longestGap = gap;
                    }

                    previousIteration = iteration;

                    if (iteration > timeout)
                    {
                        throw new TimeoutException(
                            $"Message pump did not complete within {timeout.TotalSeconds:0.##}s.");
                    }

                    if (_queue.TryTake(out WorkItem item, 10))
                    {
                        Interlocked.Increment(ref _processedCount);
                        item.Callback(item.State);
                    }
                }

                return longestGap;
            }

            private readonly struct WorkItem
            {
                public WorkItem(SendOrPostCallback callback, object? state)
                {
                    Callback = callback;
                    State = state;
                }

                public SendOrPostCallback Callback { get; }

                public object? State { get; }
            }
        }
    }
}
