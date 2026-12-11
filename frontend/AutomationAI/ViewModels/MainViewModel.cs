namespace AutomationAI.ViewModels
{
    public class MainViewModel
    {
        public MainViewModel(ConnectionStatusViewModel? connection = null)
        {
            Connection = connection ?? new ConnectionStatusViewModel();
        }

        public string Title { get; set; } = "AutomationAI Main Workspace";

        /// <summary>Live backend connection state bound by the shell status bar and banner.</summary>
        public ConnectionStatusViewModel Connection { get; }
    }
}
