# Analysis plan for the revision

Written on 31 December 2026, before any analysis below was run. All data and all earlier results had been seen, so **every analysis here is exploratory**. The plan only limits our freedom to choose between results. The first plan (`ANALYSIS_PLAN.md`) is unchanged and its four expectations keep their verdicts.

## 1. Decision rule

Global loss: D_global = mean over scenarios of p_A - p_B. Local loss: D_local = largest p_A - p_B of any scenario. Margins: 10 points (security), 3 points (coding). Local margin: 30 points (security).

One-sided 95% bounds [L, U] for D_global. REGRESSION if L > margin, PASS if U < margin, INCONCLUSIVE otherwise. "Detectable loss" (L > 0) is reported next to the verdict and does not decide. The coverage of L and U is simulated before use. The earlier test against zero (CMH) is kept as a *loss detection* test and never called a release decision.

Scenario losses are tested one by one with Fisher's exact test against zero loss and Holm's correction.

## 2. Complete procedure, end to end

Security, resampling recorded runs with replacement, so that true pass rates are known. Worlds: unchanged; outcome-preserving behavior change; distributed loss of 5, 10, 15, 20 and 30 points; one scenario losing at least 40 points; one scenario losing and one gaining at least 40 points.
Designs with the same maximum of 240 runs per version: one stage of 20; 10 + 10 in all scenarios; 10 + (5 in all and 15 more in the four with the largest observed drop); 10 + 30 in those four only.
Two looks use Pocock's constant 1.875. Metrics: blocked, released, inconclusive, runs used, scenario losses found, for each world; false-blocking and false-release rates with acceptable = global loss below 10 and local loss below 30 points.
Comparison rules on the same samples: score, score with tolerance, trace test as gate.
Coding: global question only, 2 + 3 runs per task against one stage of 5, including real unchanged runs.

## 3. Trace detectors at equal false-alarm rates

Detectors: stratified trace test, pooled trace test, whole-run permutation test (coding), AgentAssay fingerprint test re-implemented from its published definition (security), anchored trace test, outcome test.
For each detector a critical value is set so that **no** unchanged version alarms in more than 5% of its own splits (the largest of the version-wise 95% quantiles). Natural changes and outcome-preserving replacement are repeated with these critical values and, for coding, with the whole-run test.
Replacement is redone without reuse: baseline and candidate are disjoint runs of A, each donor run of B is used at most once per sample, and in coding candidate run j takes its cells from one run of B only.

**What would overturn the paper's claim.** If, at these critical values, trace detectors alarm on outcome-preserving replacement (half of the runs) in fewer than 20% of comparisons while finding most capability losses, the statement that trace alarms are not specific to capability loss is withdrawn.

## 4. Reference classes and AUC

Reference runs never overlap with tested runs, also for the AUC. Three separate tasks: any behavior change (changed vs. unchanged pairs), substantial capability change in either direction, capability loss. Reference rules: (a) bounds relative to the margin, (b) old rule (estimate at least the margin and significant against zero), (c) estimate alone. Ambiguous pairs are reported separately.

## 5. Uncertainty

Version-level bootstrap (versions resampled, pair weights are products) for every rate over pairs; leave-one-version-out range; Monte Carlo standard errors for simulations. With six nano-agent settings the intervals are rough and are labeled so.
Order effects in security: within each scenario runs are ordered by start time; lag-one correlation of trace features and outcomes is tested by permutation.

## 6. Power sensitivity

Around the reference case (six fine-tuned versions, 10 scenarios, 10-point loss, test against zero, 5%): baseline pass rate 0.3 to 0.9; 5 to 40 scenarios; loss spread evenly or in one or two scenarios; run-level dependence; loss 5 to 20 points; level 1%, 5%, 10%; pass rates drawn from their posterior; and the release rule (L > margin) instead of the test against zero.

## 7. Scenario tests

Benjamini-Hochberg, Holm, and a gatekeeping order (global test first). Family-wise error with and without other real losses; power for one 30-point loss; the 15 observed comparisons.

## 8. Rerun selection

The alarm of the two-stage test is stated for its real hypothesis: no scenario became worse. Its false-alarm rate for "the average fell" is measured when gains and losses cancel. The coding setting is repeated with whole recorded runs instead of single cells.
