# What did thinking mode change in a structural calculation review?

21 December 2026 · [Explore all 25 tasks](CASES.md) · [Run data](comparison.csv) · [Protocol](../RUNBOOK.md)

Qwen4 returned a complete report in every run with thinking off. Yet only **40 of 150** case reviews passed all checks. With thinking on and extended limits, **149 of 150** passed. For this workload, an apparently complete report was a poor indicator of correctness.

![Delivered strict passes and median wall time for four configurations](results.svg)

## What counts as a pass?

Each model received the same 25 two-line calculations in one request. For each, the model had to locate the first faulty line or declare the implementation correct, calculate two independent reference values and predict the two implemented outputs. All five answers must match the key. Numeric tolerances were 1e-6 relative and 1e-9 absolute.

For example, [R11](CASES.md#r11) asks for the left reaction of a 6 m beam carrying 90 kN. The supplied implementation gives the right answer at midspan. Moving the load to 2 m from the left gives 30 kN where the left reaction should be 60 kN. Qwen with thinking off passed that case three times in six attempts.

## Completion, detection and correctness

| Configuration | Reports | Defects flagged | Strict passes in complete reports | Delivered across all attempts | Median wall time |
|---|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | 6/6 | 108/108 | 150/150 | 100% | 21.8 s |
| 002 · Qwen thinking on | 5/6 | 90/90 | 125/125 | 83.3% | 188.1 s |
| 003A · Qwen thinking off | 6/6 | 73/108 | 40/150 | 26.7% | 17.7 s |
| 003B · Qwen thinking on, extended | 6/6 | 108/108 | 149/150 | 99.3% | 165.6 s |

Each complete report covers 18 faulty implementations and seven correct controls. Flagging either line of a defective case counts as detection. All 23 complete reports had zero false alarms. Delivered percentage counts strict passes from complete reports divided by 150 scheduled case reviews per configuration. The 25 cases lost to truncation remain unscored.

- **Thinking off.** Qwen missed 35 defects. Of 73 it flagged, only 16 passed every requirement. The other 24 strict passes were controls. Thirteen tasks failed the strict test on all six runs. A flag by itself gives little evidence of a correct diagnosis.
- **Standard limits.** Run B1 exhausted 12,288 generated tokens without a final answer. The other five runs passed every case.
- **Extended limits.** A1 generated 12,845 tokens, exceeding the earlier limit by 557. The sole strict failure was A2 on [R04](CASES.md#r04), where uplift should reduce the normal force. The model flagged the defect. The CSV cannot distinguish a wrong line from a numerical mismatch. The extended B1 used only 6,643 tokens, so that successful run alone cannot establish that extra capacity prevented another truncation.
- **Cost.** Opus reported a total of $0.4211 at API list rates for six requests, about $0.0702 per 25-case report. These estimates include the observed caching conditions. Subscription expenditure and local electricity or equipment costs were not measured.

## Did the extra checking instruction help?

A uses the standard prompt. B adds a short Cat3-style instruction to derive reference values before tracing the code. Each condition had three fresh requests, ordered A1, B1, B2, A2, A3, B3. This tests one instruction within the model session. It does not evaluate the full independent checking workflow.

| Series | A strict scores out of 25 | B strict scores out of 25 |
|---|---|---|
| Opus | 25, 25, 25 | 25, 25, 25 |
| 002 | 25, 25, 25 | No answer, 25, 25 |
| 003A | 7, 4, 6 | 4, 11, 8 |
| 003B | 25, 24, 25 | 25, 25, 25 |

The added instruction did not compensate for disabling thinking. With thinking enabled, scores leave little room to measure improvement. A useful next test would compare one long review with five separate subject reviews, tracking total wall time, unfinished work and defects that span subjects.

## Conditions and limits

- Claude Code 2.1.353 requested `claude-opus-5-5`. Ollama 0.40.25 used `qwen4:35b-a3b-q4_K_M` on a Windows laptop with a Core Ultra 9 285HX, 128 GB RAM and a 16 GB RTX PRO 4000 laptop GPU. The tag and digest identify the local model. Parameter count was not independently verified.
- Qwen 002 and 003A used 16,384 context and 12,288 output tokens. Only the requested thinking setting changed between these configurations. 003B increased both limits to 32,768 and 24,576. The local runs share one digest and the same prompt hash per condition. Timing includes loading and failed attempts. Cache state, model loading and generation length varied.
- This analysis uses exported scores and metadata. No model responses were independently regraded. The CSV field `failed_cases` lists strict failures, not necessarily missed defects. Blank values for the truncated run are unavailable. Token counts across runtimes are not directly comparable.
- These are repeated observations on 25 disclosed, simplified tasks. The figures do not establish general model equivalence, compliance with design standards or suitability for sign-off. Treat the results as a screening test and confirm decisions with unseen examples.
