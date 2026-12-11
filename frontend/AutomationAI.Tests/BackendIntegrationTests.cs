using System;
using System.IO;
using System.Net.Http;
using System.Text.Json;
using System.Threading.Tasks;
using AutomationAI.Services;
using Xunit;

namespace AutomationAI.Tests
{
    [Collection(BackendProcessCollection.Name)]
    public class BackendIntegrationTests
    {
        private static string FindRepositoryRoot()
        {
            var dir = new DirectoryInfo(AppContext.BaseDirectory);
            while (dir != null)
            {
                if (File.Exists(Path.Combine(dir.FullName, "BLUEPRINT_V2_4.md")))
                {
                    return dir.FullName;
                }
                dir = dir.Parent;
            }
            throw new InvalidOperationException("Could not locate repository root.");
        }

        /// <summary>
        /// The interpreter this test launches the backend with, named explicitly
        /// instead of left to PATH resolution (DEF-27, decision 0021). Gates 1-6 of
        /// scripts/preflight.ps1 pin this same .venv; Gate 9 used to ask the OS for
        /// "python" and get whichever of this machine's candidates won PATH order,
        /// one of which carries a different minor version and a fastapi four minor
        /// releases ahead of backend/requirements.lock. Absence is raised here, by
        /// name, rather than left to surface as "Backend did not start".
        /// </summary>
        private static string RepositoryPython(string repositoryRoot)
        {
            string interpreter = Path.Combine(repositoryRoot, ".venv", "Scripts", "python.exe");
            if (!File.Exists(interpreter))
            {
                throw new InvalidOperationException(
                    $"Repo .venv interpreter not found at {interpreter}. Run scripts/preflight.ps1 first; its Gate 1 creates it. These tests name the interpreter deliberately and do not fall back to a bare python from PATH (DEF-27, decision 0021).");
            }

            return interpreter;
        }

        [Fact]
        public async Task RealBackendProcess_AuthenticatedRoundTrip_JobLifecycle_AndReaping()
        {
            string repositoryRoot = FindRepositoryRoot();
            var supervisor = new BackendSupervisor();

            try
            {
                // 1. Start the real backend process with the correct working directory.
                //    StartAsync replaces the old blocking Start() (DEF-02); the
                //    reaping proof below is unchanged and still the live evidence
                //    for acceptance criterion 6.
                bool started = await supervisor.StartAsync(RepositoryPython(repositoryRoot), workingDirectory: repositoryRoot);
                Assert.True(started, $"Backend did not start. See {supervisor.LogFilePath}");

                // 2. Prove the real stdout handshake was read from a real process.
                Assert.True(supervisor.BoundPort > 0);
                Assert.True(supervisor.BackendPid > 0);

                // 3. Authenticated round trip over a real socket.
                var ipcClient = new IpcClient(supervisor.BoundPort, supervisor.BearerToken);
                string healthResponse = await ipcClient.GetHealthAsync();
                Assert.Contains("ok", healthResponse);

                // 4. Prove the bearer token is actually enforced across the process boundary.
                using (var unauthenticatedClient = new HttpClient
                {
                    BaseAddress = new Uri($"http://127.0.0.1:{supervisor.BoundPort}/")
                })
                {
                    var unauthenticatedResponse = await unauthenticatedClient.GetAsync("settings");
                    Assert.Equal(System.Net.HttpStatusCode.Unauthorized, unauthenticatedResponse.StatusCode);
                }

                // 5. Submit and cancel a real dummy job over the live socket.
                //
                //    P17-R4 (X1): every run of this test -- passing or failing --
                //    writes one machine-readable trial record. See WriteTrialRecord
                //    and ClassifyTrial below. The classification rule is committed in
                //    this same edit, BEFORE the first measurement run, so the verdict
                //    cannot be steered by the numbers that follow it.
                //
                //    The clock is Stopwatch -- monotonic -- never DateTime, and it
                //    starts here, so every reading in the record is an offset in
                //    milliseconds from the submit call.
                var trialClock = System.Diagnostics.Stopwatch.StartNew();
                string submitResponse = await ipcClient.SubmitDummyJobAsync();
                double tSubmitMs = trialClock.Elapsed.TotalMilliseconds;
                using var submitDoc = JsonDocument.Parse(submitResponse);
                string jobId = submitDoc.RootElement.GetProperty("id").GetString()!;

                // DEF-68, and the fix is to read the outcome WHERE IT IS
                // DECIDED. Cancelling a running job is COOPERATIVE (0011, and
                // 0151 decisions 2 and 3): the route sets a flag the task
                // observes at its next checkpoint, so the cancel RESPONSE
                // reports whatever the row said at that instant -- "cancelled"
                // if the job was still queued, "running" if the executor had
                // already leased it.
                //
                // Asserting "cancelled" on that response was therefore a race
                // against the lease, and it asserted the very lie DEF-66's fix
                // removed at P16-I2. It was measured at 3 failures in 5
                // consecutive local runs of this one test, and it had been
                // passing by luck since 070aba1.
                //
                // Polling the job row asserts MORE than the old line did, not
                // less: a cancel that did nothing at all now times out here,
                // where before it would have passed roughly two runs in five.

                // P17-R4 (X1): THE BRACKET, and it costs no product change at all.
                // dummy_task reports progress as round(step / _DUMMY_STEPS, 2) at
                // backend/app/routes/jobs.py:124, so the job row itself already says
                // how far the job had got -- 0.1, 0.2 ... 0.9 -- while phase_text
                // reads "Executing step N/10". Reading the status immediately BEFORE
                // and immediately AFTER the cancel therefore brackets where the job
                // was when the flag landed, which is what separates a test-timing
                // assumption from a lost cancel in the executor. The executor and the
                // dummy route are READ by this row and written by neither.
                string preCancelStatus = await ipcClient.GetJobStatusAsync(jobId);
                double tPreCancelMs = trialClock.Elapsed.TotalMilliseconds;
                ReadJobStatus(preCancelStatus, out string preState, out double preProgress, out string prePhaseText);

                string cancelResponse = await ipcClient.CancelJobAsync(jobId);
                double tCancelMs = trialClock.Elapsed.TotalMilliseconds;
                string acceptedState;
                using (var cancelDoc = JsonDocument.Parse(cancelResponse))
                {
                    acceptedState = cancelDoc.RootElement.GetProperty("state").GetString()!;
                    Assert.Contains(acceptedState, new[] { "cancelled", "running", "queued" });
                }

                string postCancelStatus = await ipcClient.GetJobStatusAsync(jobId);
                double tPostCancelMs = trialClock.Elapsed.TotalMilliseconds;
                ReadJobStatus(postCancelStatus, out string postState, out double postProgress, out string postPhaseText);

                // The dummy job is ten steps of 100ms with a checkpoint on each
                // (backend/app/routes/jobs.py), so a requested cancel is observed
                // within about 100ms and the whole job would otherwise end in
                // about a second. Ten seconds of polling is therefore a wide
                // margin rather than a guess at a timing.
                string finalState = "";
                int pollAttempts = 0;
                for (int attempt = 0; attempt < 100; attempt++)
                {
                    pollAttempts = attempt + 1;
                    string statusResponse = await ipcClient.GetJobStatusAsync(jobId);
                    using var statusDoc = JsonDocument.Parse(statusResponse);
                    finalState = statusDoc.RootElement.GetProperty("state").GetString()!;
                    if (finalState == "cancelled" || finalState == "succeeded" || finalState == "failed")
                    {
                        break;
                    }

                    await Task.Delay(100);
                }

                // P17-R4 (X1): the record is written BEFORE the assertion, so a
                // failing run produces one exactly as a passing run does. This call
                // does not touch, relax, guard or wrap the assertion below it.
                WriteTrialRecord(
                    repositoryRoot,
                    jobId,
                    tSubmitMs,
                    tPreCancelMs,
                    tCancelMs,
                    tPostCancelMs,
                    preState,
                    preProgress,
                    prePhaseText,
                    acceptedState,
                    postState,
                    postProgress,
                    postPhaseText,
                    finalState,
                    pollAttempts);

                Assert.Equal("cancelled", finalState);

                // 6. Dispose and prove the backend process was actually reaped.
                int backendPid = supervisor.BackendPid;
                supervisor.Dispose();
                await Task.Delay(1000);

                Assert.Throws<ArgumentException>(() =>
                {
                    System.Diagnostics.Process.GetProcessById(backendPid);
                });
            }
            finally
            {
                supervisor.Dispose();
            }
        }

        /// <summary>
        /// Reads the three job-status fields the trial record needs. JobModel
        /// (backend/app/jobs.py:57-66) declares progress as a non-nullable float and
        /// phase_text as a string with a default, so both are always present; they
        /// are still read defensively, because a missing field must degrade the
        /// record rather than throw inside a diagnostic. An unreadable progress
        /// yields -1.0, a sentinel outside the 0.0-1.0 band that ClassifyTrial
        /// refuses to treat as evidence in either direction.
        /// </summary>
        private static void ReadJobStatus(string statusJson, out string state, out double progress, out string phaseText)
        {
            using var doc = JsonDocument.Parse(statusJson);
            JsonElement root = doc.RootElement;
            state = root.TryGetProperty("state", out JsonElement stateElement)
                ? stateElement.GetString() ?? ""
                : "";
            progress = root.TryGetProperty("progress", out JsonElement progressElement)
                && progressElement.TryGetDouble(out double progressValue)
                ? progressValue
                : -1.0;
            phaseText = root.TryGetProperty("phase_text", out JsonElement phaseElement)
                ? phaseElement.GetString() ?? ""
                : "";
        }

        private static bool IsTerminalState(string state)
        {
            return state == "succeeded" || state == "failed" || state == "cancelled";
        }

        /// <summary>
        /// P17-R4 (X1) -- THE CLASSIFICATION RULE, WRITTEN DOWN BEFORE THE FIRST RUN
        /// and committed in the same edit that lands the capture, so that no verdict
        /// can be chosen once the numbers are in. It is this block's brief
        /// (docs/plans/v2/P17-R4.md, exit criterion X1) transcribed into code:
        ///
        ///   H1, test timing -- the POST-cancel bracket shows progress at or above
        ///   0.9, or a state already terminal. The flag landed at or after the final
        ///   checkpoint, which sits after the ninth sleep with nothing behind it but
        ///   the return (backend/app/routes/jobs.py:120-127), so no checkpoint
        ///   remained to observe it and the job could not have been stopped.
        ///
        ///   H2, the executor -- the PRE-cancel bracket shows progress at or below
        ///   0.8 and the terminal state is nonetheless "succeeded". Checkpoints
        ///   remained that should have observed the flag, and none did.
        ///
        ///   Neither -- UNCLASSIFIED, recorded with its numbers and never rounded
        ///   into either bucket.
        ///
        ///   Both -- AMBIGUOUS. The brief does not enumerate this case; labelling it
        ///   distinctly rather than folding it into either bucket is that same
        ///   instruction read faithfully. h1 and h2 are recorded as raw booleans
        ///   beside the raw numbers either way, so any reader can re-derive this
        ///   label from the record alone.
        ///
        /// The -1.0 progress sentinel is excluded from the H2 test deliberately: a
        /// progress that could not be read is not a progress that shows 0.8 or less,
        /// and admitting it would manufacture H2 evidence out of a parse failure.
        /// </summary>
        private static string ClassifyTrial(double preProgress, string postState, double postProgress, string terminalState, out bool h1, out bool h2)
        {
            h1 = postProgress >= 0.9 || IsTerminalState(postState);
            h2 = preProgress >= 0.0 && preProgress <= 0.8 && terminalState == "succeeded";

            if (h1 && h2)
            {
                return "AMBIGUOUS";
            }

            if (h1)
            {
                return "H1";
            }

            if (h2)
            {
                return "H2";
            }

            return "UNCLASSIFIED";
        }

        /// <summary>
        /// P17-R4 (X1). Appends one JSON object -- one line -- to the trial log, on
        /// EVERY run and not only on failures, so the passing runs carry the timing
        /// distribution and the measurement is not spent waiting for failures.
        ///
        /// The file is data/p17-r4-trials.log under the repository root, which
        /// .gitignore covers twice over: "data/" as a directory and "*.log" as a
        /// pattern. That is proven with git check-ignore -v and never with
        /// git status --porcelain, which says nothing about an ignored path.
        ///
        /// A failure to write the diagnostic is retried and then given up on. That
        /// covers THIS METHOD ONLY -- the assertion in the test is never guarded,
        /// relaxed or wrapped, and a lost record surfaces as a missing row when the
        /// evidence counts records against runs.
        /// </summary>
        private static void WriteTrialRecord(
            string repositoryRoot,
            string jobId,
            double tSubmitMs,
            double tPreCancelMs,
            double tCancelMs,
            double tPostCancelMs,
            string preState,
            double preProgress,
            string prePhaseText,
            string cancelResponseState,
            string postState,
            double postProgress,
            string postPhaseText,
            string terminalState,
            int pollAttempts)
        {
            string classification = ClassifyTrial(preProgress, postState, postProgress, terminalState, out bool h1, out bool h2);

            var record = new
            {
                schema = "p17r4-trial-v1",
                utc = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ss.fffZ", System.Globalization.CultureInfo.InvariantCulture),
                run_tag = Environment.GetEnvironmentVariable("P17R4_RUN_TAG") ?? "",
                job_id = jobId,
                t_submit_ms = Math.Round(tSubmitMs, 1),
                t_pre_cancel_ms = Math.Round(tPreCancelMs, 1),
                t_cancel_ms = Math.Round(tCancelMs, 1),
                t_post_cancel_ms = Math.Round(tPostCancelMs, 1),
                pre_state = preState,
                pre_progress = preProgress,
                pre_phase_text = prePhaseText,
                cancel_response_state = cancelResponseState,
                post_state = postState,
                post_progress = postProgress,
                post_phase_text = postPhaseText,
                terminal_state = terminalState,
                poll_attempts = pollAttempts,
                passed = terminalState == "cancelled",
                h1,
                h2,
                classification,
            };

            string line = JsonSerializer.Serialize(record) + Environment.NewLine;
            string directory = Path.Combine(repositoryRoot, "data");
            string path = Path.Combine(directory, "p17-r4-trials.log");

            for (int attempt = 0; attempt < 3; attempt++)
            {
                try
                {
                    Directory.CreateDirectory(directory);
                    File.AppendAllText(path, line);
                    return;
                }
                catch (IOException)
                {
                    System.Threading.Thread.Sleep(50);
                }
                catch (UnauthorizedAccessException)
                {
                    return;
                }
            }
        }
    }
}
