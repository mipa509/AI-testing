# Structural Engineering AI Model Benchmark

This repository compares coding models on structural-engineering-focused tasks across four benchmark rounds.
- `v1`: short prompt engineering coding and code-review tasks
- `v2`: larger-context repo-reading and engineering-review tasks
- `v3`: notebook-style structural engineering code-generation tasks
- `v4` · [V4 results across seven configurations](benchmarks/v4/results/README.md) with [25 worked engineering review cases](benchmarks/v4/results/CASES.md)

Artifacts include benchmark packs, written reports, per-task result summaries, presentation exports, and a generated dashboard.

## Benchmark Rounds At A Glance

| Round | Focus | Scope | Current leader | Main files |
|---|---|---|---|---|
| `v1` | Short coding and review prompts | `6` tasks, `3` models | `gemma4:31b-cloud` (`3.93`) | `benchmarks/v1/`, `structural_engineering_benchmark_report.md` |
| `v2` | Larger-context repo reading and change design | `6` primary tasks + `1` historical anchor, `7` models (April 2026) + `2` (September 2026 refresh) + `3` partial (2026-09-18 addenda) + `1` partial (2026-09-19 addendum, Claude Fable 5.1), Task 2 and anchor only, provisional averages + `1` (2026-09-19 addendum, Gemma 4 26B local, free, all seven tasks) + `1` (2026-09-26 addendum, Qwen 3.8 27B, OpenRouter, all seven tasks) | `gpt5.6-luna-max` (`4.48`), `gpt5.6-sol-xhigh` (`4.45`); April leader `gpt5.4-xhigh` (`4.14`) | `benchmarks/v2/`, `structural_engineering_benchmark_report_v2.md`, `benchmarks/refresh_2026-09_summary.md` |
| `v3` | Deterministic notebook-style code generation | `1` notebook task, `7` models (April 2026) + `2` (September 2026 refresh) + `3` (2026-09-18 addenda) + `1` (2026-09-19 addendum, Claude Fable 5.1) + `1` (2026-09-19 addendum, Gemma 4 26B local, v3 only) + `1` (2026-09-26 addendum, Qwen 3.8 27B) | `gpt5.4-xhigh` (`4.86`) | `benchmarks/v3/`, `benchmarks/v3/results/`, `benchmarks/refresh_2026-09_summary.md` |
| `v4` | Objective calculation review | 25 cases, 42 requests | Opus 5.5, Sonnet 5.5 and GPT-6.2 Sol (high requested) each delivered 150/150 | [Results and chart](benchmarks/v4/results/README.md) |

September 2026 refresh: `gpt5.6-sol-xhigh` (successor to `gpt5.4-xhigh`) and `gpt5.6-luna-max` (budget API tier) were run on the unchanged v2 and v3 tasks and scored blind with calibration against the April results. The then-vs-now comparison is in `benchmarks/refresh_2026-09_summary.md`; the calibration procedure and judge replies are in `benchmarks/refresh_2026-09_calibration.md`. The April full reports are unchanged. Three 2026-09-18 addenda add `deepseek-v4.1-flash`, `glm-5.3-flash` and `tencent-hy4-preview` on three tasks each (v2 Task 2, the anchor and the v3 notebook), scored the same way; see `benchmarks/addendum_2026-09-18_deepseek-v4.1-flash.md`, `benchmarks/addendum_2026-09-18_glm-5.3-flash.md`, `benchmarks/addendum_2026-09-18_tencent-hy4-preview.md` and the addendum sections of the summary. Their v2 averages are provisional (Task 2 and anchor only). A 2026-09-19 addendum adds `claude-fable-5.1-high` (Anthropic Claude Fable 5.1 at effort high, run in Claude Code; identity withheld from the judges until scoring was complete) on the same three tasks; see `benchmarks/addendum_2026-09-19_claude-fable-5.1-high.md`. A 2026-09-26 addendum adds `qwen-3.8-27b-high` (OpenRouter `qwen/qwen3.8-27b` at effort high, run from the GitHub Copilot agent in VS Code) on all eight tasks: third on v2 at 4.26 behind Luna and Sol, for $0.44 in total; see `benchmarks/addendum_2026-09-26_qwen-3.8-27b-high.md`.

## Start Here

If you are opening this repo for the first time, use this order:

1. `structural_engineering_benchmark_report_v2.md`
2. `benchmarks/v3/README.md`
3. `benchmarks/v3/v3_benchmark_pack.md`
4. `benchmarks/v3/results/v3_overall_ranking.md`
5. `benchmarks/v3/results/v3_per_task_results.md`
6. `benchmark_presentation_v2_report.html`
7. `benchmarks/v2/README.md`
8. `benchmarks/v2/v2_benchmark_pack.md`
9. `benchmarks/v2/results/v2_overall_ranking.md`
10. `benchmarks/v2/results/v2_per_task_results.md`
11. `benchmarks/v1/README.md`
12. `benchmarks/v1/structural_engineering_model_benchmark.md`
13. `structural_engineering_benchmark_report.md`
14. `dashboard.html`

The latest full written report in the repository is `structural_engineering_benchmark_report_v2.md`. This reading order starts with that report, then moves to the newest benchmark round (`v3`), then the underlying `v2` benchmark materials, then the original `v1` pack.

## Current Headline Results

### V1 - Original short-task benchmark

Models benchmarked:
- `Qwen3.5 27B`
- `Qwen3-Coder-Next`
- `gemma4:31b-cloud`

Scope:
- `6` benchmark tasks
- engineering coding and code-review style prompts
- scoring on correctness, robustness, readability, maintainability, engineering suitability, and clarity

Headline v1 ranking:
1. `gemma4:31b-cloud` - `3.93`
2. `Qwen3.5 27B` - `3.86`
3. `Qwen3-Coder-Next` - `3.18`

Task winners:

| Task | Winner | Difference size |
|---|---|---|
| Task 1 - Results cleanup | `Qwen3.5 27B` | Moderate |
| Task 2 - Slab check | `Qwen3.5 27B` | Large |
| Task 3 - Geometry assignment | `gemma4:31b-cloud` | Large |
| Task 4 - Rules engine | `Qwen3-Coder-Next` | Minor to Moderate |
| Task 5 - Summary and plotting | `gemma4:31b-cloud` | Minor |
| Task 6 - EC3 trap test | `gemma4:31b-cloud` | Moderate |

### V2 - Larger-context cloud benchmark

Current scored model set:
- `gpt5.4-xhigh`
- `gemma4:31b-cloud`
- `glm-5.1:cloud`
- `qwen-3.6plus`
- `minimax-m2.7-cloud`
- `kimi-k2-thinking`
- `deepseek-v3.2`
- `gpt5.6-sol-xhigh` (September 2026 refresh)
- `gpt5.6-luna-max` (September 2026 refresh)
- `deepseek-v4.1-flash` (2026-09-18 addendum; Task 2 and anchor only, provisional v2 average)
- `glm-5.3-flash` (2026-09-18 addendum; Task 2 and anchor only, provisional v2 average)
- `tencent-hy4-preview` (2026-09-18 addendum; Task 2 and anchor only, provisional v2 average)
- `claude-fable-5.1-high` (2026-09-19 addendum; Anthropic, Claude Code subscription; Task 2 and anchor only, provisional v2 average)
- `gemma4:26b-local` (2026-09-19 addendum; Ollama local, free; all seven tasks)
- `qwen-3.8-27b-high` (2026-09-26 addendum; OpenRouter via GitHub Copilot; all seven tasks)

Scope:
- `6` new v2 tasks
- `4` deep synthetic repo-context tasks
- `2` medium synthetic tasks
- `1` historical anchor task copied unchanged from v1 Task 6
- hybrid scoring using structured judge prompts plus manual engineering review

The unchanged EC3 trap task is reported separately as an anchor comparison and is not part of the default v2 composite score.

Headline v2 ranking (September 2026 refresh rows scored blind with calibration against April anchors; April rows unchanged):
1. `gpt5.6-luna-max` - `4.48`
2. `gpt5.6-sol-xhigh` - `4.45`
3. `qwen-3.8-27b-high` - `4.26` (2026-09-26 addendum)
4. `gpt5.4-xhigh` - `4.14`
5. `gemma4:31b-cloud` - `4.10`
6. `claude-fable-5.1-high` - `4.00` (provisional: Task 2 and the anchor only)
7. `glm-5.1:cloud` - `3.88`
8. `glm-5.3-flash` - `3.79` (provisional: Task 2 and the anchor only)
9. `qwen-3.6plus` - `3.74`
10. `minimax-m2.7-cloud` - `3.72`
11. `kimi-k2-thinking` - `3.67`
12. `gemma4:26b-local` - `3.50`
13. `deepseek-v4.1-flash` - `3.43` (provisional: Task 2 and the anchor only)
14. `tencent-hy4-preview` - `3.43` (provisional: Task 2 and the anchor only)
15. `deepseek-v3.2` - `2.65`

Current v2 primary task winners:

| Task | Winner | Difference size | April 2026 winner |
|---|---|---|---|
| Task 1 - Multi-file bug hunt | `gpt5.6-sol-xhigh` | Very small (tie with `gpt5.6-luna-max`) | `gemma4:31b-cloud` |
| Task 2 - Repo review traps | `gemma4:31b-cloud` | Small | unchanged |
| Task 3 - Scoped feature design | `gpt5.6-sol-xhigh` | Small | `gpt5.4-xhigh` |
| Task 4 - Safe refactor | `kimi-k2-thinking` | Very small | unchanged |
| Task 5 - Large dataset pipeline | `gpt5.6-sol-xhigh` | Small | `kimi-k2-thinking` |
| Task 6 - Review plus tests | `gpt5.6-luna-max` | Small | `glm-5.1:cloud` |

Latest report-aligned takeaways:
- Best premium reference model: `gpt5.6-sol-xhigh` (like-for-like successor to `gpt5.4-xhigh`; 4.45 against 4.14)
- Best primary coder: `gpt5.6-sol-xhigh`
- Best reviewer: `gpt5.6-luna-max`
- Best value under free-use constraints: `gemma4:31b-cloud`
- Best value paid API: `gpt5.6-luna-max`; next `qwen-3.8-27b-high` (4.26 for $0.44 across all eight tasks; ties the Task 3 and Task 6 winners without beating them)
- Biggest operational weakness observed: severe context-fidelity failures before or without the supplied files on weaker models; slower responses (about 3 to 4 minutes per task) from `gpt5.6-luna-max`

Historical anchor:
- winner on corrected engineering standard: `gpt5.4-xhigh` (September 2026: `gpt5.6-sol-xhigh` ties it at 4.43 overall with the same corrected answer; `gpt5.6-luna-max` 4.29; `deepseek-v4.1-flash` 3.00 , `glm-5.3-flash` 3.71 and `tencent-hy4-preview` 2.86 on the 2026-09-18 addenda; `claude-fable-5.1-high` 4.00 and `gemma4:26b-local` 1.71 on the 2026-09-19 addenda; `qwen-3.8-27b-high` 2.86 on the 2026-09-26 addendum, correct diagnosis but a made-up 588 cm3 modulus)
- strongest free/cloud value result on the primary six-task set: `gemma4:31b-cloud`

### V3 - Notebook-style code-generation benchmark

Current scored model set:
- `gpt5.4-xhigh`
- `gemma4:31b-cloud`
- `glm-5.1:cloud`
- `qwen-3.6plus`
- `minimax-m2.7-cloud`
- `kimi-k2-thinking`
- `deepseek-v3.2`
- `gpt5.6-sol-xhigh` (September 2026 refresh)
- `gpt5.6-luna-max` (September 2026 refresh)
- `deepseek-v4.1-flash` (2026-09-18 addendum)
- `glm-5.3-flash` (2026-09-18 addendum)
- `tencent-hy4-preview` (2026-09-18 addendum)
- `claude-fable-5.1-high` (2026-09-19 addendum; Anthropic, Claude Code subscription)
- `gemma4:26b-local` (2026-09-19 addendum; Ollama local, free)
- `qwen-3.8-27b-high` (2026-09-26 addendum; OpenRouter via GitHub Copilot)

Benchmark shape:
- `1` deterministic notebook-style task
- output is an ordered Markdown notebook draft with Markdown and Python code cells
- no repository context files are shared for the task
- scoring combines structured judge prompts with final manual engineering review

Headline v3 ranking (September 2026 refresh rows scored blind with calibration against April anchors; April rows unchanged):
1. `gpt5.4-xhigh` - `4.86`
2. `deepseek-v4.1-flash` - `4.71` (2026-09-18 addendum)
3. `tencent-hy4-preview` - `4.71` (2026-09-18 addendum)
4. `qwen-3.8-27b-high` - `4.71` (2026-09-26 addendum)
5. `glm-5.1:cloud` - `4.71`
6. `minimax-m2.7-cloud` - `4.43`
7. `claude-fable-5.1-high` - `4.36` (2026-09-19 addendum)
8. `kimi-k2-thinking` - `4.29`
9. `gpt5.6-sol-xhigh` - `4.29`
10. `deepseek-v3.2` - `4.14`
11. `glm-5.3-flash` - `4.00` (2026-09-18 addendum)
12. `qwen-3.6plus` - `4.00`
13. `gemma4:31b-cloud` - `3.71`
14. `gpt5.6-luna-max` - `3.57`
15. `gemma4:26b-local` - `2.86` (2026-09-19 addendum)

Current v3 task result:

| Task | Winner | Difference size | Notes |
|---|---|---|---|
| Task 1 - Square pad footing sizing notebook draft | `gpt5.4-xhigh` | `moderate` | Several models found `3.0 m`, but `gpt5.4-xhigh` gave the cleanest derivation, clearest explanation of why `2.9 m` fails on uplift in `LC2`, and the strongest notebook traceability with minimal cleanup. |

Current v3 takeaways:
- Best notebook drafter: `gpt5.4-xhigh`
- Best technically reliable result: `gpt5.4-xhigh`
- Best value under free-use constraints: `gemma4:31b-cloud` if local or no-cost access is available
- Biggest operational weakness observed: long think time on several otherwise strong models, plus conclusion-level governing-case mistakes that still need human review
- September 2026 note: `gpt5.6-sol-xhigh` did not match its predecessor here (correct and executable, but no derivation or eccentricity definitions); `gpt5.6-luna-max` states the right answer but its notebook fails its own consistency assert until a one-line formula fix is applied
- 2026-09-18 addendum: `deepseek-v4.1-flash` scores 4.71, level with `glm-5.1:cloud`, with a notebook that runs end to end and a kern-rule cross-check; weakest on the EC3 anchor (3.00), where it headlined an unrequested LTB verdict
- 2026-09-18 addendum: `glm-5.3-flash` scores 4.00 with the fullest written derivation of the addendum models, but its code prints `LC3` as governing against the `LC2` in its text; steadier on the EC3 anchor (3.71)
- 2026-09-18 addendum: `tencent-hy4-preview` scores 4.71, level with `deepseek-v4.1-flash`, with the richest derivation and diagnostics of the addendum models; weakest of all on the EC3 anchor (2.86), where it answered an unrequested LTB and deflection question
- 2026-09-19 addendum: `claude-fable-5.1-high` (Anthropic, run in Claude Code) scores 4.36 as the mean of a Claude judge and a GPT-6 Astra judge (4.71 on the Claude judge alone), just below the 4.71 group, with 4.58 on the technical criteria as the two-judge mean and the fullest audit document in the set, held below the winner only by the slowest and most expensive v3 run recorded; on the EC3 anchor it scores 4.00, the best of the addendum models, keeping the planted PASS as its headline
- 2026-09-19 addendum: `gemma4:26b-local` (free, local) scores 2.86, the lowest in the table: correct derivation, but the notebook does not run and the conclusion states the 2.9 m trap value with LC1 governing
- 2026-09-26 addendum: `qwen-3.8-27b-high` (OpenRouter, $0.18 for this run) scores 4.71 with 5.00 on the technical criteria after the offset (full derivation, sweep table, 3.0 m with LC2 governing, runs end to end), second to `gpt5.4-xhigh` in its blind pack; held below the winner by practicality 3 for an 8 min 18 s run

## Repository Structure

Root reports and presentations:
- `structural_engineering_benchmark_report.md` - full written report for the original v1 benchmark
- `structural_engineering_benchmark_report_v2.md` - latest full written report for the larger-context v2 benchmark
- `benchmark_presentation_report.html` - technical-executive HTML presentation for v1
- `benchmark_presentation_linkedin.html` - social summary version for v1
- `benchmark_presentation_linkedin_3slides.html` - 3-slide square carousel for v1
- `benchmark_presentation_v2_report.html` - presentation version of the v2 report
- `dashboard.html` - generated interactive dashboard artifact

Benchmark folders:
- `benchmarks/v1/` - original benchmark definition, prompts, and saved raw evaluation outputs for the six v1 tasks
- `benchmarks/v2/` - larger-context pack with `RUNBOOK.md`, task folders, templates, run records, scorecards, and ranking summaries
- `benchmarks/v3/` - notebook-style pack with `RUNBOOK.md`, task brief, templates, run records, scorecards, and ranking summaries

Supporting code and setup:
- `dashboard/` - parser, build script, template, and requirements for generating `dashboard.html`
- `tests/` - parser coverage for the structured benchmark dashboard inputs
- `setup/01_setup.ipynb` - original setup and replication notes

## Replication Notes

For a fair rerun:
- use the exact same prompt text for each model
- start a fresh session for every model-task run
- do not provide first-pass corrective guidance
- save raw outputs before evaluation
- record the exact model string used
- do not show `_evaluator_notes.md` files to the model
- keep the v2 historical anchor separate from the v2 composite by default

The v2 and v3 folders are lightweight manual benchmark harnesses, not automated execution frameworks.

## What This Repo Is Useful For

- comparing local or hosted coding models on realistic structural engineering tasks
- stress-testing unit handling, engineering judgement, and code reliability
- benchmarking larger cloud models on repo-context reading and multi-file reasoning
- benchmarking notebook-style assistant outputs that mix engineering narrative with executable Python
- sharing benchmark outcomes with a technical team
- creating presentation-ready and dashboard-ready summary outputs from the same benchmark data

## Dashboard

Generate the interactive benchmark dashboard:

```bash
pip install -r dashboard/requirements.txt
python dashboard/build.py
```

This writes `dashboard.html` at the repository root.

The dashboard auto-discovers structured rounds in `benchmarks/` that include `models/fixed_model_slate.json`. At the moment that means `v2` and `v3`; `v1` remains documented in Markdown and the root reports but is intentionally excluded from the generated dashboard.

To deploy to GitHub Pages, commit `dashboard.html` and enable Pages on `main`.
