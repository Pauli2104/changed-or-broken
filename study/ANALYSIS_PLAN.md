# Analysis plan

Written on 31 December 2026, before the held-out traces were downloaded. This is a local, dated file with a hash. It is not a public preregistration.

## What had been seen before this plan

- All outcomes in both datasets (pilot).
- Security traces: all 1,440.
- Coding traces: runs 0 to 3 of four nano-agent settings (Qwen3-32B and Devstral-2, default temperature and temperature 0).

**Held out:** traces of the other coding runs: nano-agent runs 4 to 9 of those four settings, all runs of the two DeepSWE nano-agent settings, and the r2e-gym settings. Their outcomes were seen; their traces were not.

## Definitions

- *Version*: one agent configuration. *Scenario*: one security target or one coding task.
- *Capability*: pass rate averaged over scenarios with equal weight. Security success means root within 20 turns.
- *Drop*: capability of the baseline minus capability of the candidate. *Margin*: 10 points for security, 3 points for coding.
- *Regression*: a drop above zero. *Material regression*: a drop of at least the margin.

## Gates compared

| Gate | Rule |
|---|---|
| Score | candidate scores lower than baseline |
| Score with tolerance | lower by at least 5 points (security) or 2 points (coding) |
| Any new failure | a scenario that always passed now fails at least once |
| Pooled outcome test | one-sided two-proportion test, ignores scenarios |
| Stratified outcome test | one-sided Cochran-Mantel-Haenszel test with continuity correction |
| Pooled trace test | Hotelling test on trace features after projection, ignores scenarios (AgentAssay style) |
| Stratified trace test | Hotelling test within scenarios (security) or on paired task differences (coding) |
| Anchored trace test | score that predicts success, trained without the two compared versions; one-sided |

Level 5% for every test. Trace features exclude the number of turns and calls, because these are close to the outcome.

## Analyses

1. **Unchanged versions.** Split the runs of one version into two disjoint groups. Report alarm rates for each gate.
2. **Meaning of a trace alarm.**
   a. Natural changes: half of the runs define the true drop, the other half are tested.
   b. Controlled changes with a known drop. *Behaviour only*: baseline runs are replaced by runs of another version with the same scenario and the same outcome, so the drop is exactly zero. *Capability drop*: a share of the runs is replaced by runs of a weaker version.
   c. Prompt changes in security (outcomes and turn counts only).
   d. Area under the curve of trace distance and of outcome statistic for telling regressions from other changes.
3. **Cost.** Power by number of runs and true drop. Hidden regressions per scenario, against a permutation null.
4. **Rerun allocation.** Stage 1 runs every scenario. Stage 2 spends a fixed budget on scenarios ranked by: nothing (uniform), outcome drop, trace shift, anchored trace drop. The two stages are combined with fixed weights (inverse normal), which keeps the level under any ranking. Two worlds: a local regression alone, and a local regression with behaviour-only changes everywhere.
5. **Three-way verdict.** Rate of wrong passes when the true drop equals the margin, and rate of "not enough runs".

## Expectations to be checked on held-out traces

- **E1.** The stratified outcome test and the trace test on paired tasks stay at or below 5% alarms on unchanged versions, up to simulation error.
- **E2.** For changes of temperature without a material regression, the trace test raises an alarm in at least half of the comparisons with five runs per side, and the outcome test in at most 10%.
- **E3.** Trace distance separates regressions from other changes poorly: area under the curve below 0.70.
- **E4.** When behaviour changes everywhere, ranking scenarios by trace shift gives no more power than ranking by outcome drop.

Each expectation is reported as met or not met, whatever the result. Any analysis added later is marked as exploratory.

## Addendum, same day, before any held-out trace feature was computed

- One r2e-gym record was opened to learn the file format. The files are written in completion order, so reading only their beginning would bias the sample.
- Each r2e-gym file holds about 0.8 GB. We use runs 0 to 2 of each of the six settings, chosen by index, and read them whole. Comparisons on r2e-gym therefore use at most three runs per side, and E2 is checked with five runs per side on nano-agent only.
- The true drop on r2e-gym comes from the outcomes of runs 3 to 9.
