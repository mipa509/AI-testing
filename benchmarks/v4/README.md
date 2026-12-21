# V4 · Structural calculation review

[Run a hosted or local model](RUNBOOK.md) · [V4–V7 evaluation plan](../EVALUATION_PLAN.md)

Can a reviewer find the first incorrect assignment, reproduce what the code does and independently calculate what it should do? Each of 25 short cases supplies its own contract and two probes. This isolates a skill from the v2 repo review and v3 calculation work. Keep historical judge scores separate. [Read the V4 results across seven configurations](results/README.md) or [explore the 25 worked cases](results/CASES.md).

| Cases | Scope |
|---|---|
| R01–05 | Effective dimensions, contact pressure, moment transfer, sliding and edge pressure |
| R06–10 | Material factor, reinforcement area, effective depth, stress units and lever arm |
| R11–15 | Support reaction, beam displacement, spring stiffness, patch clipping and signed envelope |
| R16–20 | Leading action, concurrent forces, member utilisation, rounding and margin |
| R21–25 | Bar count, layers, coordinate conversion, schedule length and revision closure |

## Automated hosted runs

Follow the [PowerShell runbook](RUNBOOK.md#automated-hosted-run-on-windows) to use Claude Code, Codex CLI with ChatGPT sign-in, or the OpenAI API. From this directory, `py hosted.py claude sonnet "$HOME\AI-Evaluations\sonnet-01"` prepares a dry run. Add `--execute` to send up to six requests, save answers, score and generate report.md and comparison.csv. Only use an approved account with an appropriate usage allowance.

For GPT on a ChatGPT plan use `py hosted.py codex MODEL "$HOME\AI-Evaluations\codex-01" --execute` with an available model ID in place of MODEL. Check `codex login status` first. The separate `openai` option uses API billing.

## Manual runs from this directory

Use Python 3.10+ and the standard library. Run these commands on the evaluator side.

```sh
python3 -m unittest -v
python3 review.py > prompt.txt
# Save the model's raw JSON response as answers.json
python3 review.py answers.json > score.json
```

Give the reviewer only prompt.txt in a clean session without repo or web access. The answer key is in cases.py and reference implementations are in test_review.py. Keep the evaluator separate. The cases are open, so future training contamination is possible. Hold back fresh private variants for confirmation before adopting a workflow. Never execute submitted code.

Preserve prompt, raw answer, score, commit, model/version, reasoning setting, tool access, date, runtime, cost and human minutes for each run. Keep failed attempts. Reject malformed JSON, unknown IDs and duplicate keys. Missing or malformed rows receive zero and mark the run incomplete. Record rejected submissions as format failures. Never silently rerun or hand-correct them.

## Read the score

- Strict pass out of 25 requires exact line and all four numerical outputs within relative 1e-6 or absolute 1e-9. No prose or model judge.
- Detection counts any nonzero valid line on a defective case out of 18. A wrong location can count as detection while failing strict review.
- Report false alarms out of seven correct cases and missing IDs separately. Only compare rates on complete runs. Diagnostic lists overlap.
- Compare reference and trace mismatches. Correct actual values with wrong expected values suggest a contract interpretation or independent calculation issue. A line mismatch alone deserves inspection for ambiguous wording.
- The tests check hand-entered numbers using separate formulas and actual execution of the bundled code. Line labels were assigned during authoring. Have another engineer review them before freezing a release. A perfect key self-test is a plumbing check.

## First experiment

Run the same model three times per condition in fresh sessions, alternating order. Keep prompts, probes, time limits and tool permissions fixed. For condition B prepend the instruction below. This tests one part of Cat3, not the full skill.

> Independently calculate both reference outputs before tracing the code. Then compare each assignment with the contract, check units and signs, and verify any suspected defect against both probes. Return only the requested JSON.

Compare median strict passes, individual misses, false alarms, time and cost. As an initial decision rule, advance B to a private confirmation set if it gains at least two median passes with no increase in median false alarms or missed defects, all runs complete and median cost within 1.5 times baseline. Investigate mixed results. Drop the change if it adds cost without improving accuracy. If baseline is already near perfect, increase difficulty using multi-file fixtures before drawing conclusions.

These are deliberately simplified software contracts. They do not establish Eurocode compliance, design adequacy, quality of explanations, successful repairs or suitability for independent engineering sign-off.
