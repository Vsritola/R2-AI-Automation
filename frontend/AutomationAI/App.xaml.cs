using System;
using System.Windows;
using AutomationAI.Services;
using AutomationAI.ViewModels;

namespace AutomationAI
{
    public partial class App : Application
    {
        public static BackendSupervisor? Supervisor { get; private set; }

        /// <summary>Authenticated IPC client for the currently connected backend, or null.</summary>
        public static IpcClient? Client => Supervisor?.Client;

        public static ConnectionStatusViewModel? Connection { get; private set; }

        protected override void OnStartup(StartupEventArgs e)
        {
            base.OnStartup(e);

            var log = BackendLog.Default;
            Supervisor = new BackendSupervisor(log);
            Connection = new ConnectionStatusViewModel(Supervisor);

            // Show the shell first. The window must be interactive before any
            // backend work begins: blueprint §8 requires the interface never
            // hang on a dead endpoint, and the previous blocking Start() call
            // held the dispatcher for the entire launch (DEF-02).
            // The supervisor is passed in as well as the connection view model:
            // the launcher displays the session token and the handshake port,
            // both of which live on the supervisor's existing public surface
            // (P6-B, decision 0055 decision 3). Nothing about the supervisor
            // changes to support this - it is read, not modified.
            var window = new MainWindow(Connection, Supervisor);
            MainWindow = window;
            window.Show();

            bool disableBackend = Environment.GetEnvironmentVariable("AUTOMATIONAI_DISABLE_BACKEND") == "1";
            if (disableBackend)
            {
                log.Info("AUTOMATIONAI_DISABLE_BACKEND=1: skipping backend launch.");
                Connection.Apply(new ConnectionStatus(
                    ConnectionState.Stopped,
                    "Backend launch disabled (AUTOMATIONAI_DISABLE_BACKEND=1).",
                    log.CurrentLogPath));
                return;
            }

            // Fire-and-forget with an explicit continuation: OnStartup must not
            // await, and must not block. Every failure path below ends in a
            // visible Failed state instead of the bare catch {} that used to
            // swallow it (DEF-01).
            StartBackendAsync(Supervisor, Connection, log);
        }

        protected override void OnExit(ExitEventArgs e)
        {
            Connection?.Dispose();
            Supervisor?.Dispose();
            base.OnExit(e);
        }

        private static async void StartBackendAsync(
            BackendSupervisor supervisor,
            ConnectionStatusViewModel connection,
            BackendLog log)
        {
            try
            {
                bool started = await supervisor.StartAsync().ConfigureAwait(false);
                if (!started)
                {
                    // The supervisor already published a Failed/Stopped status
                    // carrying the reason and the log path.
                    log.Warn("Backend startup did not reach a connected state.");
                }
            }
            catch (Exception ex)
            {
                // StartAsync is designed not to throw, so reaching here means an
                // unanticipated failure. Surface it rather than discard it.
                log.Error("Unhandled exception during backend startup.", ex);
                connection.Apply(ConnectionStatus.Failed(
                    log.CurrentLogPath, 0, 0, BackendLog.Describe(ex)));
            }
        }
    }
}
