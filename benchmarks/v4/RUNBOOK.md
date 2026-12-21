# Run v4 on a hosted or local model

**Question.** Does a short Cat3 instruction improve calculation review for this model? A is the ordinary v4 prompt. B prepends the exact instruction in [First experiment](README.md#first-experiment). Both request identical JSON. This measures the prompt intervention only. There is no agent team or repair step.

## Automated hosted run on Windows

Use Python 3.10+ and Git. The launcher uses the standard library. Run these commands in PowerShell or a VS Code PowerShell terminal. To clone for the first time, run `git clone https://github.com/mipa509/AI-testing.git` and enter the new AI-testing directory. For an existing checkout start at the repository root. Once the launcher is merged, update main with `git pull --ff-only origin main`. Keep local edits separate.

```powershell
Set-Location .\benchmarks\v4
py -m unittest -v
git rev-parse HEAD
$Runs = Join-Path $HOME "AI-Evaluations"
```

Stop if tests fail. Keep the results outside the repository in a private folder. Use a fresh name per model and configuration. The dry run creates both prompts and a manifest without contacting a model. Each execution sends the public prompt text only, with no supplied tools or earlier answers. The launcher never pushes results to GitHub. Avoid running two copies against the same directory.

### Claude Code including Sonnet

Check `claude --version` and sign in first. Use an exact model ID from your account for repeatability. The example uses the moving sonnet alias. Check the resolved ID in comparison.csv after A1. If aliases resolve inconsistently, discard the comparison and start a fresh folder with a pinned ID. The launcher uses print mode with safe mode, no built-in tools, strict MCP settings, a temporary working directory and no session persistence. Record managed settings or overrides that remain in force.

```powershell
$Model = "sonnet"
$Out = Join-Path $Runs "sonnet-01"
py hosted.py claude $Model "$Out"
py hosted.py claude $Model "$Out" --execute --first
Import-Csv "$Out\comparison.csv" | Format-Table run,status,strict,resolved,wall_s
py hosted.py claude $Model "$Out" --execute
```

The first paid step runs A1 only. The last command skips A1 if recorded and completes the series. To launch a full series directly use just the last command after defining the variables.

### GPT via Codex CLI with ChatGPT sign-in

Use the `codex` provider for an existing ChatGPT plan. It uses Codex allowances and does not fall back to the separate API provider. Check [Codex authentication](https://developers.openai.com/codex/auth) and [non-interactive mode](https://developers.openai.com/codex/noninteractive). Use a current Codex CLI on PATH. If needed, run `codex login` and choose ChatGPT. Check the exact available model in the interactive CLI with `/model` and exit before starting. Use the same ID throughout.

From benchmarks/v4 in PowerShell, run

```powershell
codex --version
codex login status
$Model = Read-Host "Exact Codex model ID"
$Out = Join-Path $HOME "AI-Evaluations\codex-01"
py hosted.py codex $Model "$Out"
py hosted.py codex $Model "$Out" --execute --first
Import-Csv "$Out\comparison.csv" | Format-Table run,status,strict,requested,resolved,wall_s
py hosted.py codex $Model "$Out" --execute
Get-Content "$Out\report.md" -Encoding UTF8
```

The dry run prepares local prompts. Execution checks ChatGPT sign-in, removes API key variables in the child process and requests ChatGPT-only authentication. Stop if login cannot be confirmed. The last execution skips recorded A1 and finishes the sequence. To run all six directly, omit the first-only command and its inspection. The provider name `openai` selects separate API billing.

Each prompt goes to a new ephemeral Codex process via stdin in a temporary directory, with user config ignored, shell and web search disabled and a read-only sandbox. Managed settings can still apply. The adapter rejects reported tool actions. If the installed CLI lacks required flags or rejects a model, inspect the failure before starting another series. Record CLI version and selected model. Expect blank resolved model or cost fields when Codex omits them. Do not equate missing prices with zero. Raw JSON includes local CLI events. Keep those files private. Compare deployed configurations because CLI system instructions and reasoning defaults can differ.

#### Pin reasoning effort for a comparison

The launcher ignores interactive user configuration. To request high reasoning effort on each of the six calls, run this from benchmarks/v4 after checking your model access. The first command prepares the prompts without calling Codex. The second runs the series.

```powershell
$Out = Join-Path $HOME "AI-Evaluations\gpt-6.2-sol-high-01"
py hosted.py codex gpt-6.2-sol "$Out" --effort high
py hosted.py codex gpt-6.2-sol "$Out" --effort high --execute
Get-Content "$Out\report.md" -Encoding UTF8
Import-Csv "$Out\comparison.csv" | Format-Table run,status,strict,detected,misses,false_alarms,requested_effort,wall_s
```

Codex only. Choose low, medium, high or xhigh where supported by your model, or omit the option to use the CLI default. Each call receives the selected model_reasoning_effort override. The manifest, per-run metadata, report and CSV identify the requested setting. This does not independently confirm provider execution settings. Keep the same flag when resuming. Use a fresh folder when changing effort or benchmark revision. Leave historical runs with unknown effort labelled as default or unknown.

### Optional GPT via the OpenAI Responses API

Use an API-enabled model ID and a project with billing. This route uses API credentials, independently of any ChatGPT or Codex subscription. It does not invoke Codex CLI. Keep the key out of source, prompt files and shell history. If OPENAI_API_KEY is unset the example prompts for it without echo and removes the temporary variable after use. Set your spend controls before executing. The launcher makes at most six requests, with no dollar cap. The API request sets store=false and uses provider defaults for reasoning and output limits.

```powershell
$Model = Read-Host "Exact GPT model ID"
$Out = Join-Path $Runs "gpt-01"
py hosted.py openai $Model "$Out"
$TemporaryKey = -not $env:OPENAI_API_KEY
try {
    if ($TemporaryKey) {
        $Secret = Read-Host "OpenAI API key" -AsSecureString
        $env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new("", $Secret).Password
    }
    py hosted.py openai $Model "$Out" --execute
} finally {
    if ($TemporaryKey) { Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue }
}
```

### Read the results

```powershell
Get-Content "$Out\report.md" -Encoding UTF8
Import-Csv "$Out\comparison.csv" | Format-Table run,status,strict,detected,misses,false_alarms,wall_s,resolved
```

- **report.md** shows completion, strict passes on complete reports, median elapsed time and reported dollar totals by A/B condition. **comparison.csv** joins scores, timing, reported token fields and model metadata. Token accounting varies across providers. Missing cost is unknown. Use billing records for actual charges.
- **summary.csv** and **RUN.score.json** use the existing scorer. Replace RUN with A1, B1, B2, A2, A3 or B3. **RUN.json** preserves final answer text. **RUN.raw.json** is the provider envelope. Keep envelopes, local logs and identifiers private. Inspect discrepancies before sharing.
- Record CLI version, account settings and any unavailable controls alongside the run. Review changes in resolved model IDs before aggregation. The coordinator stores benchmark hashes and commit in manifest.json. The manual log.csv below is only for the manual route.
- Rerun the same command after a clean stop between requests. Recorded attempts, including malformed answers, are preserved. A transport failure, refused response or interrupted request leaves a marker and stops the series to prevent duplicate billing. Inspect available artifacts, record the failure and use a new folder for a new series. Never stitch together the best responses. For scoring only use `py experiment.py score "$Out"`.
- Compare only complete paired series using the decision rule below. This tests the two prompt variants. Running the modular engineering review requires a separate protocol.

Provider references are the [Claude Code CLI](https://code.claude.com/docs/en/cli-reference) and [OpenAI Responses API](https://developers.openai.com/api/docs/guides/migrate-to-responses).

## Manual alternative

## 1. Prepare once on the evaluator machine

Use Python 3.10+ and Git. Commands below work in PowerShell or a shell with Python available as `python`. Substitute `python3` if needed. No packages, credentials or provider SDKs are required. The helper does not call models.

From a new working directory run

```sh
git clone https://github.com/mipa509/AI-testing.git
cd AI-testing/benchmarks/v4
git rev-parse HEAD
python -m unittest -v
python experiment.py prepare ../../../runs/opus-01
python experiment.py prepare ../../../runs/qwen-01
```

For an existing checkout, switch to the revision containing experiment.py and start in benchmarks/v4. Use the same clean commit for both models. Stop if tests fail. Each prepare command requires a fresh folder and writes A.txt, B.txt and log.csv outside the checkout. Use a private, unsynced location for all responses.

## 2. Freeze settings before you run

- Treat Opus 5.5 and Qwen4 35B as working labels. Copy the actual model ID and version from the service or local runtime into log.csv. If the hosted service routes automatically, record that limitation.
- For hosted runs use fresh temporary chats or independent API requests. Disable project context, memory, web, code execution, repository access and tools. Record provider, reasoning setting, sampling controls, response limit and any settings you cannot control.
- For local runs use the same isolation. Record the model file or digest, quantisation, runtime version, chat template, thinking mode, context, sampling, hardware and offload. Check the rendered prompt fits with room for reasoning and the final answer. Disable silent truncation. Log warm-up and loading separately if comparing speed.
- Keep settings fixed within each model. Decide on time and cost limits before starting. Use the same budgets where feasible across models. A comparison across different configurations measures the deployed systems. Record unavailable costs as unknown. Do not equate local inference with zero cost.
- Do not give the reviewer this runbook, prior conversations, source, answer keys, counts, scores or other runs. A model attached to the repository could read the answers. Use an isolated chat outside the repository. Never send private confirmation cases to an unapproved service.

## 3. Run Opus first, then repeat for Qwen

Start with **A1**. Open A.txt, copy the complete contents into one fresh user message and send. Save the exact final answer as plain UTF-8 text named A1.json beside A.txt. Save only the final assistant message, excluding transport metadata and separate reasoning channels. Preserve any commentary or markdown fences inside the answer. Close the session.

| Order | Send | Save in that model's folder |
|---|---|---|
| 1 | A.txt | A1.json |
| 2 | B.txt | B1.json |
| 3 | B.txt | B2.json |
| 4 | A.txt | A2.json |
| 5 | A.txt | A3.json |
| 6 | B.txt | B3.json |

Repeat each row in a new session. Check that the input reaches R25. Complete log.csv after each attempt. Do not repair, ask for a retry or feed scores back. Preserve partial text. For timeouts without an answer leave the file absent and record the reason. If a configuration must change, start a separate series in a new folder. One model takes six requests, both take twelve.

## 4. Score locally

From benchmarks/v4 run either command as soon as the corresponding files exist. Re-scoring regenerates summary.csv and individual *.score.json reports. Raw answers and log.csv remain untouched.

```sh
python experiment.py score ../../../runs/opus-01
python experiment.py score ../../../runs/qwen-01
```

After A1 alone, five missing reports are expected. Check summary.csv for status. Missing means no file, invalid means a rejected submission, incomplete means some case rows are unusable. Inspect the individual score files for IDs. Never treat a blank score as zero errors. Failure to follow the output format matters separately from engineering errors.

## 5. Decide

- First report completion out of three for each condition. Keep all attempts. Require six complete runs for the decision below.
- For each model calculate A and B medians separately for strict passes /25, detected /18, misses, false alarms /7, seconds and cost. With three values take the middle after sorting. Report the range too. Compare B minus A within each model before comparing models. Examine repeated missed IDs, including cases lost under B. Diagnostic lists overlap.
- Advance B to fresh private cases if median strict passes rise by at least two, median misses and false alarms do not increase and median cost is at most 1.5 times baseline. If cost is unavailable, predeclare a time limit as a separate proxy and mark cost unverified. If A is already 24–25, use harder cases. Investigate mixed results. Drop extra cost without quality gains.
- Record one decision per model with evidence and the next action. Three repeats describe variability on these same 25 cases. They cannot establish general superiority or suitability for design sign-off.

See the [evaluation roadmap](../EVALUATION_PLAN.md) for confirmation and the next levels.
