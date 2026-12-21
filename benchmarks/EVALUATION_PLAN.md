# Engineering evaluation roadmap

**Decision to support.** Which model, configuration and review workflow can a team use for a defined engineering software task, at what cost, with which residual risks and human checks?

Keep v1–v3 as historical evidence. Report each new capability separately. No conversion between judge scores and objective passes. V4 exists in draft. V5–V7 are proposed specifications. Pilot counts below are targets.

## V4 · Does the code implement the specified calculation?

- [x] Build 25 two-line cases across five engineering domains, with two probes each, 18 defects and seven controls.
- [x] Compare the first incorrect line, computed outputs and independently expected outputs with frozen labels and numerical tolerances.
- [ ] Obtain independent engineering review of assumptions, numerical references and ambiguous line labels. Version any corrections and rerun affected baselines.
- [ ] Follow the [runbook](v4/RUNBOOK.md) for Opus and local Qwen. Record the exact versions, six attempts per model, format failures, time, cost and paired changes.
- [ ] Identify repeated misses and cases where both prompts score at ceiling. Confirm promising changes on unseen variants with different geometries, patterns and failure mechanisms.
- **Exit evidence** — A reproducible comparison, an adjudicated list of defects and an adopt, revise or retire decision for each configuration.

## V5 · Can the reviewer trace a defect across files?

- [ ] Pilot five small synthetic repositories. Cover input units to solver, load combination to envelope, FE boundary conditions to reactions, rebar geometry to schedule and calculation to report.
- [ ] Build a clean and a faulty snapshot per fixture. Include passing smoke tests and plausible distractors. Freeze dependencies and keep the mutation manifest outside the reviewer checkout.
- [ ] Require file, symbol, affected output, minimal reproducer and numerical evidence. Accept predeclared equivalent root causes. Mark ambiguous claims for blind adjudication.
- [ ] Score root-cause detection, reproduced failures, false alarms on clean snapshots and elapsed review time separately. Keep diagnosis separate from patching.
- **Exit evidence** — Ten reproducible snapshots with independently confirmed behaviour and a case-level comparison against ordinary repository review.

## V6 · Can an independent calculation establish the right result?

- [ ] Pilot five independently sourced examples covering foundation pressure, RC flexure, steel resistance, beam response and load combinations. Record provenance, permitted use, units, edition, National Annex and applicability where relevant.
- [ ] Have a second engineer reproduce intermediate values and final outcomes independently of the implementation. Resolve discrepancies before scoring. Include a case with insufficient information requiring escalation.
- [ ] Freeze reference values, tolerance rationale, accepted methods and rounding rules. Require a trace from technical reference to equation, code location, substitution, result and discrepancy.
- [ ] Score numerical agreement, applicability, missing assumptions, unsupported references and unsafe acceptance separately. Retain engineering review for genuinely interpretive judgements.
- **Exit evidence** — A signed review record per reference case and a calculation evidence table. Quarantine disputed cases and restrict redistribution of source materials.

## V7 · Does the workflow correct and independently close findings?

- [ ] Replay five adjudicated V5/V6 defects from pinned starting commits. Compare a single developer with a developer plus independent reviewer under equal budgets.
- [ ] Isolate the reviewer's initial derivation from developer reasoning. Keep confirmation tests inaccessible to the developer. Cap iterations and require escalation at the limit.
- [ ] Require each finding to link to a failing example, corrective commit, exact retested revision, independent rerun, regression evidence and final disposition.
- [ ] Include stale test evidence, a cosmetic report-only fix and a regression introduced during repair. Count unsupported closures, regressions, unresolved issues, human minutes, cost and cycles.
- **Exit evidence** — A replayable change and closure ledger. Any unsupported critical closure blocks promotion. Engineering release remains a human decision.

## Commercial validation across levels

- [ ] Keep public examples and published methods separate from private validation cases, scoring keys, customer data and detailed failure histories. Use separate repositories and access controls.
- [ ] Split by problem family before tuning. Rotate exposed cases into development and keep a register of model access. Public scores measure performance on disclosed material.
- [ ] Freeze model settings, test revision, runner, budget and acceptance criteria before comparison. Retain failures. Report limitations and raw denominators.
- [ ] Pilot a customer-facing report showing task scope, observed failure examples, configuration trade-offs, required checks and retest triggers. Measure whether it changes a real deployment decision.
