using System;

namespace AutomationAI.Services
{
    /// <summary>
    /// Lifecycle phase of the frontend's connection to the local backend.
    /// </summary>
    public enum ConnectionState
    {
        /// <summary>First launch attempt in flight.</summary>
        Connecting,

        /// <summary>Handshake read and health poll succeeded.</summary>
        Connected,

        /// <summary>Backend exited unexpectedly; a bounded-backoff restart is in flight.</summary>
        Retrying,

        /// <summary>Terminal failure. No further automatic attempts will be made.</summary>
        Failed,

        /// <summary>Deliberately stopped by the application (normal exit).</summary>
        Stopped
    }

    /// <summary>
    /// Immutable snapshot of connection status, published on every transition.
    ///
    /// This type is what makes the DEF-01 failure state expressible: instead of
    /// a bare <c>catch { }</c> that discards the reason a launch failed, every
    /// transition carries a user-facing message, the log file path to consult,
    /// and the attempt count, so the shell can render an honest
    /// "endpoint unreachable" state (blueprint §8) with a Retry affordance.
    /// </summary>
    public sealed record ConnectionStatus
    {
        public ConnectionStatus(
            ConnectionState state,
            string message,
            string logFilePath,
            int attempt = 0,
            int maxAttempts = 0,
            string? failureDetail = null)
        {
            State = state;
            Message = message ?? string.Empty;
            LogFilePath = logFilePath ?? string.Empty;
            Attempt = attempt;
            MaxAttempts = maxAttempts;
            FailureDetail = failureDetail;
            TimestampUtc = DateTimeOffset.UtcNow;
        }

        public ConnectionState State { get; }

        /// <summary>Short, user-facing description of the current state.</summary>
        public string Message { get; }

        /// <summary>Absolute path to the rotating log file holding the details.</summary>
        public string LogFilePath { get; }

        /// <summary>1-based launch attempt number; 0 before any attempt has begun.</summary>
        public int Attempt { get; }

        /// <summary>Total attempts the supervisor will make before giving up.</summary>
        public int MaxAttempts { get; }

        /// <summary>Log-safe failure description, populated only for Failed/Retrying.</summary>
        public string? FailureDetail { get; }

        public DateTimeOffset TimestampUtc { get; }

        public bool IsFailed => State == ConnectionState.Failed;

        public bool IsConnected => State == ConnectionState.Connected;

        /// <summary>True while an attempt is in flight and the UI should show progress.</summary>
        public bool IsBusy => State == ConnectionState.Connecting || State == ConnectionState.Retrying;

        public static ConnectionStatus Connecting(string logFilePath, int attempt, int maxAttempts) =>
            new ConnectionStatus(
                ConnectionState.Connecting,
                attempt <= 1
                    ? "Starting local backend..."
                    : $"Starting local backend (attempt {attempt} of {maxAttempts})...",
                logFilePath,
                attempt,
                maxAttempts);

        public static ConnectionStatus Connected(string logFilePath, int port, int pid, string apiVersion) =>
            new ConnectionStatus(
                ConnectionState.Connected,
                $"Backend connected on 127.0.0.1:{port} (pid {pid}, API {apiVersion})",
                logFilePath);

        public static ConnectionStatus Retrying(
            string logFilePath,
            int attempt,
            int maxAttempts,
            TimeSpan delay,
            string failureDetail) =>
            new ConnectionStatus(
                ConnectionState.Retrying,
                $"Backend stopped unexpectedly. Reconnecting in {delay.TotalSeconds:0.##}s "
                    + $"(attempt {attempt} of {maxAttempts})...",
                logFilePath,
                attempt,
                maxAttempts,
                failureDetail);

        public static ConnectionStatus Failed(
            string logFilePath,
            int attempt,
            int maxAttempts,
            string failureDetail) =>
            new ConnectionStatus(
                ConnectionState.Failed,
                "Local backend endpoint unreachable. The application is running without backend features.",
                logFilePath,
                attempt,
                maxAttempts,
                failureDetail);

        public static ConnectionStatus Stopped(string logFilePath) =>
            new ConnectionStatus(ConnectionState.Stopped, "Backend stopped.", logFilePath);
    }
}
