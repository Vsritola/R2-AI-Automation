namespace AutomationAI.ViewModels
{
    public class SettingsViewModel
    {
        public string CodebasePath { get; set; } = string.Empty;
        public string LlmEndpoint { get; set; } = "http://localhost:11434";
        public bool StrictStaticMode { get; set; } = true;
    }
}
