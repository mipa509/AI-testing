# Can an AI reviewer find the defect and prove it?

21 December 2026 · [All 25 tasks](CASES.md) · [42 run records](all-runs.csv) · [Runbook](../RUNBOOK.md)

Three configurations passed every V4 task in all six runs. V4 has reached its limit for distinguishing them. The most useful finding came from a review that correctly identified a faulty line but supplied incorrect evidence.

![Strict passes, failed checks and missing answers across seven configurations](results.svg)

## What was measured

Every request contained the same 25 disclosed, synthetic two-line calculations, each with a stated requirement and two numerical examples. The reviewer had to identify the first faulty assignment or declare the implementation correct, calculate both required results and predict both implementation outputs. All five answers must match for a strict pass. Absolute tolerance is 1e-9 and relative tolerance is 1e-6.

Each report includes 18 faulty implementations and seven correct controls. Flagging either line of a defective case counts as detection, even if the location or evidence is wrong. The 42 requests produced 41 complete reports. These are 1,050 repeated case attempts on 25 distinct problems. There was no additional credit for polished explanations.

| Configuration | Complete | Defects flagged | Missed | False alarms | Strict passes in complete reports | Delivered / 150 |
|---|---:|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | 6/6 | 108/108 | 0 | 0 | 150/150 | 100% |
| Claude Sonnet 5.5 | 6/6 | 108/108 | 0 | 0 | 150/150 | 100% |
| GPT-6.2 Sol · high requested | 6/6 | 108/108 | 0 | 0 | 150/150 | 100% |
| Qwen4 · extended 003B | 6/6 | 108/108 | 0 | 0 | 149/150 | 99.3% |
| Qwen4 · standard 002 | 5/6 | 90/90 | 0 | 0 | 125/125 | 83.3% |
| GPT-6 Luna · default effort | 6/6 | 100/108 | 8 | 2 | 92/150 | 61.3% |
| Qwen4 · thinking off 003A | 6/6 | 73/108 | 35 | 0 | 40/150 | 26.7% |

Delivered means strict passes in complete reports divided by 150 scheduled reviews. Standard Qwen B1 exhausted 12,288 generated tokens without a final answer. Those 25 cases are unscored and undelivered.

## Where the scores diverge

- **Correct diagnosis, wrong evidence.** In [R04](CASES.md#r04), extended Qwen A2 located the uplift sign defect on line 1. With zero uplift both paths give 100 / (500 × 0.5) = 0.4. The response gave 0.5 for both. With 100 kN uplift it correctly returned 0.5 and 1/3. The first pair caused both reference and trace mismatches, costing one strict pass. The response does not establish why.
- **A flag does not establish correctness.** Luna flagged 100 of 108 defects. Across all 150 case attempts it made 13 line, 33 reference and 52 trace errors. Counts overlap. This was a tool-free review task, not a coding test.
- **Format compliance can conceal errors.** Qwen with thinking off returned six complete submissions. Only 16 of its 73 flagged defects passed all requirements. The other 24 strict passes were correct controls. Thirteen tasks failed the strict test on all six runs.

## Prompt and timing comparison

A used the standard prompt. B added a short instruction to calculate independently before tracing the code. Runs followed A1, B1, B2, A2, A3, B3. B does not exercise the full modular Cat3 workflow.

| Series | A strict scores /25 | B strict scores /25 | A median seconds | B median seconds | Six requests, reported USD |
|---|---|---|---:|---:|---:|
| Opus | 25, 25, 25 | 25, 25, 25 | 20.84 | 22.85 | 0.42109 |
| Sonnet | 25, 25, 25 | 25, 25, 25 | 23.01 | 24.35 | 0.27293 |
| Sol | 25, 25, 25 | 25, 25, 25 | 27.25 | 37.58 | Unknown |
| 003B | 25, 24, 25 | 25, 25, 25 | 165.72 | 165.57 | Local |
| 002 | 25, 25, 25 | No answer, 25, 25 | 191.32 | 184.89 | Local |
| Luna | 14, 15, 16 | 14, 18, 15 | Unknown | Unknown | Unknown |
| 003A | 7, 4, 6 | 4, 11, 8 | 17.71 | 17.76 | Local |

Sol took a median 10.33 seconds longer with B. Neither prompt lost a point. Three repeats per condition and a ceiling score leave little scope to evaluate the extra instruction. Timings include loading and failed submissions. Claude amounts are reported list-price estimates. Subscription charges and local running costs were not measured.

## Provenance and limits

- [Original export](comparison.csv) covers Opus and the three Qwen series. [Consolidated data](all-runs.csv) adds 18 records from terminal summaries for Sonnet, Luna and Sol. Missing fields are unavailable. The Sol timing medians above came from the summary report. Luna's per-case identities were not supplied. No raw submissions were regraded.
- Claude Code requested claude-opus-5-5 and the sonnet alias resolved to claude-sonnet-5-5. Codex requested gpt-6-luna with unspecified default effort and gpt-6.2-sol with high effort. Effective backend settings were not independently confirmed. Different CLI defaults and sampling limit comparisons.
- Local Qwen4 used Ollama 0.40.25, qwen4:35b-a3b-q4_K_M, Core Ultra 9 285HX, 128 GB RAM and a 16 GB RTX PRO 4000 laptop GPU. 002 and 003A used 16,384 context and 12,288 generation limits. 003B doubled both. Prompt hashes per condition and local digest match. Cache state varied.
- Use V4 as a screening baseline. A tie here cannot establish equivalence on real projects or design compliance. The next test is a larger multi-file review with independent numerical evidence, revision tracking and a human decision.
