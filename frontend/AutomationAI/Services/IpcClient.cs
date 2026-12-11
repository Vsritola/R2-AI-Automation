using System;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Text.Json;
using System.Threading.Tasks;

namespace AutomationAI.Services
{
    public class IpcClient
    {
        private readonly HttpClient _httpClient;

        public IpcClient(int port, string bearerToken)
        {
            _httpClient = new HttpClient
            {
                BaseAddress = new Uri($"http://127.0.0.1:{port}/")
            };

            if (!string.IsNullOrEmpty(bearerToken))
            {
                _httpClient.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", bearerToken);
            }
        }

        public async Task<string> GetHealthAsync()
        {
            var response = await _httpClient.GetAsync("health");
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadAsStringAsync();
        }

        public async Task<string> SubmitDummyJobAsync()
        {
            var response = await _httpClient.PostAsync("jobs/dummy", null);
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadAsStringAsync();
        }

        public async Task<string> GetJobStatusAsync(string jobId)

        {
            var response = await _httpClient.GetAsync($"jobs/{jobId}");
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadAsStringAsync();
        }

        public async Task<string> CancelJobAsync(string jobId)
        {
            var response = await _httpClient.PostAsync($"jobs/{jobId}/cancel", null);
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadAsStringAsync();
        }
    }
}
