# Run v4 on a hosted or local model

**Question.** Does a short Cat3 instruction improve calculation review for this model? A is the ordinary v4 prompt. B prepends the exact instruction in [First experiment](README.md#first-experiment). Both request identical JSON. This measures the prompt intervention only. There is no agent team or repair step.

## 1. Prepare once on the evaluator machine

Use Python 3.10+ and Git. Commands below work in PowerShell or a shell with Python available as `python`. Substitute `python3` if needed. No packages, credentials or provider SDKs are required. The helper does not call models.

From a new working directory while PR #10 is open, run

```sh
git clone --branch feat/v4-objective-review-25 https://github.com/mipa509/AI-testing.git
cd AI-testing/benchmarks/v4
git rev-parse HEAD
python -m unittest -v
python experiment.py prepare ../../../runs/opus-01
python experiment.py prepare ../../../runs/qwen-01
```

After merge use main with the same commands, omitting the clone branch option. For an existing checkout, switch to the revision containing experiment.py and start in benchmarks/v4. Use the same clean commit for both models. Stop if tests fail. Each prepare command requires a fresh folder and writes A.txt, B.txt and log.csv outside the checkout. Use a private, unsynced location for all responses.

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
