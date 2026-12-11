using System;
using System.IO;
using AutomationAI.Services;
using Xunit;

namespace AutomationAI.Tests
{
    public class BackendSupervisorResolutionTests
    {
        [Fact]
        public void ResolveBackendLaunch_FrozenExecutableExists_ReturnsFrozenPathWithNoArguments()
        {
            string tempDir = Path.Combine(Path.GetTempPath(), Path.GetRandomFileName());
            try
            {
                string backendDir = Path.Combine(tempDir, "backend");
                Directory.CreateDirectory(backendDir);
                string exePath = Path.Combine(backendDir, "AutomationAIBackend.exe");
                File.WriteAllText(exePath, "dummy");

                var result = BackendSupervisor.ResolveBackendLaunch(tempDir);

                Assert.Equal(exePath, result.Executable);
                Assert.Equal(string.Empty, result.Arguments);
            }
            finally
            {
                if (Directory.Exists(tempDir))
                {
                    Directory.Delete(tempDir, recursive: true);
                }
            }
        }

        [Fact]
        public void ResolveBackendLaunch_NoFrozenExecutable_ReturnsDevelopmentFallback()
        {
            string tempDir = Path.Combine(Path.GetTempPath(), Path.GetRandomFileName());
            try
            {
                Directory.CreateDirectory(tempDir);

                var result = BackendSupervisor.ResolveBackendLaunch(tempDir);

                Assert.Equal("python", result.Executable);
                Assert.Equal("-m backend.app.main", result.Arguments);
            }
            finally
            {
                if (Directory.Exists(tempDir))
                {
                    Directory.Delete(tempDir, recursive: true);
                }
            }
        }
    }
}
