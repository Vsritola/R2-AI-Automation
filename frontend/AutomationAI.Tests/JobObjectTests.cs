using System.Diagnostics;
using AutomationAI.Native;
using Xunit;

namespace AutomationAI.Tests
{
    public class JobObjectTests
    {
        [Fact]
        public void JobObject_CanBeCreatedAndDisposed()
        {
            using (var job = new JobObject("Test_Job_Object"))
            {
                Assert.NotNull(job);
            }
        }

        [Fact]
        public void JobObject_CanAddChildProcess()
        {
            var startInfo = new ProcessStartInfo
            {
                FileName = "cmd.exe",
                Arguments = "/c ping -n 3 127.0.0.1",
                CreateNoWindow = true,
                UseShellExecute = false
            };

            using (var process = Process.Start(startInfo))
            {
                Assert.NotNull(process);
                using (var job = new JobObject("Test_Job_Object_ChildProcess"))
                {
                    bool added = job.AddProcess(process);
                    Assert.True(added);
                }

                // Verify the child process was terminated by Job Object close
                process.WaitForExit(2000);
                Assert.True(process.HasExited);
            }
        }
    }
}
