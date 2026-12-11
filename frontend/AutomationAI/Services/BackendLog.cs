using System;
using System.Globalization;
using System.IO;
using System.Text;

namespace AutomationAI.Services
{
    /// <summary>
    /// Minimal thread-safe rotating file logger for frontend lifecycle events.
    ///
    /// Blueprint §12 requires local rotating logs and forbids source code
    /// content from ever reaching them. This logger is therefore intentionally
    /// narrow: it records lifecycle transitions, process exit codes,
    /// correlation ids, and drained backend stderr lines. Callers must never
    /// pass user source code, file contents, or bearer tokens.
    ///
    /// Logging is best-effort by design. A failure to write a diagnostic line
    /// must never take down the application, so every filesystem operation is
    /// guarded and swallowed.
    /// </summary>
    public sealed class BackendLog
    {
        /// <summary>Environment override for the log directory (used by tests).</summary>
        public const string LogDirectoryEnvironmentVariable = "AUTOMATIONAI_LOG_DIR";

        private const long MaxBytesPerFile = 5L * 1024L * 1024L;
        private const int MaxArchivedFiles = 3;

        private static readonly Lazy<BackendLog> LazyDefault =
            new Lazy<BackendLog>(() => new BackendLog(), isThreadSafe: true);

        private readonly object _gate = new object();
        private readonly string _directory;

        public BackendLog(string? directory = null)
        {
            _directory = directory ?? ResolveDefaultDirectory();
        }

        /// <summary>Process-wide default logger.</summary>
        public static BackendLog Default => LazyDefault.Value;

        /// <summary>Directory all log files are written to.</summary>
        public string Directory => _directory;

        /// <summary>Absolute path of the log file for the current local date.</summary>
        public string CurrentLogPath =>
            Path.Combine(
                _directory,
                "frontend-" + DateTime.Now.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture) + ".log");

        /// <summary>
        /// Resolve the per-user log directory:
        /// <c>%LOCALAPPDATA%\AutomationAI\logs</c>, honouring
        /// <see cref="LogDirectoryEnvironmentVariable"/> when set. Never resolves
        /// to a path inside the install payload (the DEF-05 rule applies to logs
        /// exactly as it applies to the jobs database).
        /// </summary>
        public static string ResolveDefaultDirectory()
        {
            string? overridden = Environment.GetEnvironmentVariable(LogDirectoryEnvironmentVariable);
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

            return Path.Combine(localAppData, "AutomationAI", "logs");
        }

        public void Info(string message) => Write("INFO", message);

        public void Warn(string message) => Write("WARN", message);

        public void Error(string message) => Write("ERROR", message);

        public void Error(string message, Exception exception) =>
            Write("ERROR", message + " | " + Describe(exception));

        /// <summary>
        /// Record a line drained from the backend's stderr pipe. Backend stderr
        /// carries uvicorn/logging output only; it must never carry user source.
        /// </summary>
        public void BackendStdErr(string line) => Write("BACKEND", line);

        /// <summary>
        /// Flatten an exception to a single log-safe line (type, message, and
        /// inner exception chain; no stack frames with local file contents).
        /// </summary>
        public static string Describe(Exception exception)
        {
            if (exception == null)
            {
                return "<null exception>";
            }

            var builder = new StringBuilder();
            Exception? current = exception;
            while (current != null)
            {
                if (builder.Length > 0)
                {
                    builder.Append(" <- ");
                }

                builder.Append(current.GetType().FullName).Append(": ").Append(Sanitize(current.Message));
                current = current.InnerException;
            }

            return builder.ToString();
        }

        private void Write(string category, string message)
        {
            string line = string.Format(
                CultureInfo.InvariantCulture,
                "{0:yyyy-MM-dd HH:mm:ss.fff} [{1}] {2}{3}",
                DateTimeOffset.Now,
                category,
                Sanitize(message),
                Environment.NewLine);

            lock (_gate)
            {
                try
                {
                    System.IO.Directory.CreateDirectory(_directory);
                    string path = CurrentLogPath;
                    RotateIfNeeded(path);
                    File.AppendAllText(path, line, Encoding.UTF8);
                }
                catch (Exception)
                {
                    // Diagnostics must never be load-bearing. A locked file, a
                    // full disk, or a denied ACL is not a reason to fail startup.
                }
            }
        }

        private static void RotateIfNeeded(string path)
        {
            var info = new FileInfo(path);
            if (!info.Exists || info.Length < MaxBytesPerFile)
            {
                return;
            }

            string oldest = path + "." + MaxArchivedFiles.ToString(CultureInfo.InvariantCulture);
            if (File.Exists(oldest))
            {
                File.Delete(oldest);
            }

            for (int index = MaxArchivedFiles - 1; index >= 1; index--)
            {
                string source = path + "." + index.ToString(CultureInfo.InvariantCulture);
                string destination = path + "." + (index + 1).ToString(CultureInfo.InvariantCulture);
                if (File.Exists(source))
                {
                    File.Move(source, destination, overwrite: true);
                }
            }

            File.Move(path, path + ".1", overwrite: true);
        }

        /// <summary>Collapse newlines so one logical event is always one physical line.</summary>
        private static string Sanitize(string? message)
        {
            if (string.IsNullOrEmpty(message))
            {
                return string.Empty;
            }

            return message!.Replace('\r', ' ').Replace('\n', ' ').Trim();
        }
    }
}
