using System;
using AutomationAI.Services;
using Xunit;

namespace AutomationAI.Tests
{
    public class BackendSupervisorTests
    {
        [Fact]
        public void BootstrapHandshake_ParseValidJson_ReturnsHandshake()
        {
            string json = "{\"port\": 54321, \"pid\": 1234, \"api_version\": \"1.0.0\"}";
            var handshake = BootstrapHandshake.Parse(json);

            Assert.Equal(54321, handshake.port);
            Assert.Equal(1234, handshake.pid);
            Assert.Equal("1.0.0", handshake.api_version);
        }

        [Fact]
        public void BootstrapHandshake_ParseInvalidPort_ThrowsInvalidOperationException()
        {
            string json = "{\"port\": 0, \"pid\": 1234, \"api_version\": \"1.0.0\"}";
            Assert.Throws<InvalidOperationException>(() => BootstrapHandshake.Parse(json));
        }

        [Fact]
        public void BootstrapHandshake_ParseEmptyString_ThrowsArgumentException()
        {
            Assert.Throws<ArgumentException>(() => BootstrapHandshake.Parse("   "));
        }
    }
}
