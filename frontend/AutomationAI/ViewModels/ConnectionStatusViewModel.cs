using System;
using System.ComponentModel;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Input;
using AutomationAI.Services;

namespace AutomationAI.ViewModels
{
    /// <summary>
    /// Bindable projection of <see cref="BackendSupervisor.Status"/> for the shell.
    ///
    /// This is the visible half of the DEF-01 fix: the supervisor no longer
    /// swallows launch failures, and this view model turns each transition into
    /// status text, an <see cref="IsFailed"/> flag, the log file path, and a
    /// Retry command. Supervisor events arrive on thread-pool threads, so every
    /// update is marshalled to the UI dispatcher before any property change is
    /// raised.
    /// </summary>
    public sealed class ConnectionStatusViewModel : INotifyPropertyChanged, IDisposable
    {
        private readonly BackendSupervisor? _supervisor;
        private readonly Action<Action> _marshal;
        private readonly Action _requestExit;
        private ConnectionStatus _status;
        private bool _retryInFlight;
        private bool _disposed;

        public ConnectionStatusViewModel(
            BackendSupervisor? supervisor = null,
            Action<Action>? marshal = null,
            Action? requestExit = null)
        {
            _supervisor = supervisor;
            _marshal = marshal ?? DispatchToUi;
            _requestExit = requestExit ?? RequestApplicationExit;
            _status = supervisor?.Status
                ?? new ConnectionStatus(ConnectionState.Stopped, "Backend not started.", string.Empty);

            if (supervisor != null)
            {
                supervisor.StatusChanged += OnSupervisorStatusChanged;
            }

            RetryCommand = new RelayCommand(_ => BeginRetry(), _ => CanRetry);
            ExitCommand = new RelayCommand(_ => _requestExit());
        }

        public event PropertyChangedEventHandler? PropertyChanged;

        public ConnectionStatus Status => _status;

        /// <summary>Status bar text; always populated, never a hardcoded "Ready".</summary>
        public string StatusText => _status.Message;

        public bool IsFailed => _status.IsFailed;

        public bool IsConnected => _status.IsConnected;

        public bool IsBusy => _status.IsBusy;

        /// <summary>The failure banner is shown for both terminal failure and retry.</summary>
        public bool IsBannerVisible => _status.IsFailed || _status.State == ConnectionState.Retrying;

        public string LogFilePath => _status.LogFilePath;

        /// <summary>Log-safe detail line for the banner, empty when there is nothing to show.</summary>
        public string DetailText => _status.FailureDetail ?? string.Empty;

        public bool CanRetry => _supervisor != null && !_retryInFlight && !_status.IsBusy;

        public ICommand RetryCommand { get; }

        public ICommand ExitCommand { get; }

        /// <summary>Apply a status transition. Public so App can seed the initial state.</summary>
        public void Apply(ConnectionStatus status)
        {
            if (status == null)
            {
                return;
            }

            _marshal(() =>
            {
                _status = status;
                RaiseAllChanged();
            });
        }

        public void Dispose()
        {
            if (_disposed)
            {
                return;
            }

            _disposed = true;
            if (_supervisor != null)
            {
                _supervisor.StatusChanged -= OnSupervisorStatusChanged;
            }
        }

        private void OnSupervisorStatusChanged(object? sender, ConnectionStatus status) => Apply(status);

        private void BeginRetry()
        {
            if (_supervisor == null || _retryInFlight)
            {
                return;
            }

            _retryInFlight = true;
            RaiseChanged(nameof(CanRetry));

            // Fire-and-forget by design: the retry must not block the click that
            // started it. Completion is observed through StatusChanged.
            _ = RetryAsync();
        }

        private async Task RetryAsync()
        {
            try
            {
                if (_supervisor != null)
                {
                    await _supervisor.RetryAsync(CancellationToken.None).ConfigureAwait(false);
                }
            }
            finally
            {
                _marshal(() =>
                {
                    _retryInFlight = false;
                    RaiseChanged(nameof(CanRetry));
                });
            }
        }

        private void RaiseAllChanged()
        {
            RaiseChanged(nameof(Status));
            RaiseChanged(nameof(StatusText));
            RaiseChanged(nameof(IsFailed));
            RaiseChanged(nameof(IsConnected));
            RaiseChanged(nameof(IsBusy));
            RaiseChanged(nameof(IsBannerVisible));
            RaiseChanged(nameof(LogFilePath));
            RaiseChanged(nameof(DetailText));
            RaiseChanged(nameof(CanRetry));
        }

        private void RaiseChanged(string propertyName) =>
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));

        private static void DispatchToUi(Action action)
        {
            var dispatcher = System.Windows.Application.Current?.Dispatcher;
            if (dispatcher == null || dispatcher.CheckAccess())
            {
                action();
                return;
            }

            dispatcher.BeginInvoke(action);
        }

        private static void RequestApplicationExit()
        {
            var application = System.Windows.Application.Current;
            application?.Shutdown();
        }

        /// <summary>Minimal ICommand; the shell needs nothing more than this.</summary>
        private sealed class RelayCommand : ICommand
        {
            private readonly Action<object?> _execute;
            private readonly Func<object?, bool>? _canExecute;

            public RelayCommand(Action<object?> execute, Func<object?, bool>? canExecute = null)
            {
                _execute = execute;
                _canExecute = canExecute;
            }

            public event EventHandler? CanExecuteChanged
            {
                add => CommandManager.RequerySuggested += value;
                remove => CommandManager.RequerySuggested -= value;
            }

            public bool CanExecute(object? parameter) => _canExecute == null || _canExecute(parameter);

            public void Execute(object? parameter) => _execute(parameter);
        }
    }
}
