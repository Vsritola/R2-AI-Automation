using AutomationAI;
using Xunit;

namespace AutomationAI.Tests
{
    /// <summary>
    /// Pins the launcher's two pure decisions: the address it opens, and the
    /// provider name it reports.
    ///
    /// Both are static on <see cref="MainWindow"/> deliberately. The launcher's
    /// logic lives in code-behind because <c>0055</c> decision 2 unfroze this
    /// window and not <c>ViewModels/**</c>; putting the decidable parts in
    /// static methods is what keeps them reachable from a test without an STA
    /// thread or a live WPF window.
    /// </summary>
    public class LauncherTests
    {
        [Theory]
        [InlineData(51234, "http://127.0.0.1:51234/ui")]
        [InlineData(1, "http://127.0.0.1:1/ui")]
        [InlineData(65535, "http://127.0.0.1:65535/ui")]
        public void FormatUiAddress_TargetsLoopbackAndTheUiMount(int port, string expected)
        {
            Assert.Equal(expected, MainWindow.FormatUiAddress(port));
        }

        [Theory]
        [InlineData(0)]
        [InlineData(-1)]
        public void FormatUiAddress_IsEmptyBeforeTheHandshakeReportsAPort(int port)
        {
            // 0 is the supervisor's pre-handshake value for BoundPort. An
            // address built from it would be http://127.0.0.1:0/ui, which
            // resolves to nothing - an Open button that opens a dead page is
            // exactly the failure P6-B exists to remove, so the launcher
            // renders no address at all until a real port arrives.
            Assert.Equal(string.Empty, MainWindow.FormatUiAddress(port));
        }

        [Fact]
        public void FormatUiAddress_CarriesNoQueryStringAndNoToken()
        {
            // 0055 decision 3 refuses the token in the URL: it would put a live
            // credential into browser history and into any referrer or log that
            // sees the address. FormatUiAddress takes a port and nothing else,
            // so there is no parameter through which a token could arrive; this
            // asserts the resulting shape so a later edit that adds one fails
            // here rather than in a browser history somewhere.
            string address = MainWindow.FormatUiAddress(51234);

            Assert.DoesNotContain("?", address);
            Assert.DoesNotContain("&", address);
            Assert.DoesNotContain("token", address, System.StringComparison.OrdinalIgnoreCase);
            Assert.EndsWith("/ui", address);
        }

        [Theory]
        [InlineData(null)]
        [InlineData("")]
        [InlineData("   ")]
        public void DescribeProvider_NamesTheDefaultWhenTheVariableIsUnset(string? configured)
        {
            // "nothing configured" and "Claude CLI configured" produce identical
            // generation behaviour (generate.py:255 falls back to
            // DEFAULT_PROVIDER), so they must not produce an identical display.
            string described = MainWindow.DescribeProvider(configured);

            Assert.Equal("anthropic_cli (default)", described);
            Assert.Contains(MainWindow.DefaultProviderName, described);
        }

        [Theory]
        [InlineData("openai_compatible", "openai_compatible")]
        [InlineData("  openai_compatible  ", "openai_compatible")]
        [InlineData("anthropic_cli", "anthropic_cli")]
        public void DescribeProvider_ReportsTheConfiguredProviderVerbatim(
            string configured,
            string expected)
        {
            // Verbatim, and not normalised to a friendly name: the tester needs
            // to see the value that is actually set, because a typo in the
            // variable is one of the ways the target machine fails as
            // "generation is broken".
            Assert.Equal(expected, MainWindow.DescribeProvider(configured));
        }

        [Fact]
        public void DescribeProvider_MirrorsTheBackendDefaultName()
        {
            // Guards the one duplicated constant in the launcher. If
            // DEFAULT_PROVIDER in backend/app/routes/generate.py:147 ever
            // changes, this window starts lying about what will run, so the
            // name is pinned here rather than left to a reader to notice.
            Assert.Equal("anthropic_cli", MainWindow.DefaultProviderName);
        }

        [Fact]
        public void ProviderEnvironmentVariable_MatchesTheBackendVariableName()
        {
            // backend/app/routes/generate.py:134. The launcher reads the same
            // variable the backend reads; a mismatch would display a provider
            // the backend is not using.
            Assert.Equal("AUTOMATIONAI_LLM_PROVIDER", MainWindow.ProviderEnvironmentVariable);
        }
    }
}
