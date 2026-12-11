using AutomationAI.ViewModels;
using Xunit;

namespace AutomationAI.Tests
{
    public class ViewModelTests
    {
        [Fact]
        public void MainViewModel_InitializesWithTitle()
        {
            var vm = new MainViewModel();
            Assert.Equal("AutomationAI Main Workspace", vm.Title);
        }

        [Fact]
        public void DashboardViewModel_InitializesDefaultValues()
        {
            var vm = new DashboardViewModel();
            Assert.Equal("Idle", vm.ProjectStatus);
            Assert.Equal("Up-to-date", vm.IndexFreshness);
        }

        [Fact]
        public void SettingsViewModel_InitializesStrictStaticModeTrue()
        {
            var vm = new SettingsViewModel();
            Assert.True(vm.StrictStaticMode);
            Assert.Equal("http://localhost:11434", vm.LlmEndpoint);
        }
    }
}
