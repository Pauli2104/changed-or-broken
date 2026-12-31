# Analysis plan for the second revision

Written on 31 December 2026, before any analysis below was run, after a second critical review. All data and all earlier results are known: **every analysis here is exploratory**. The two earlier plans are unchanged.

## 1. Release rule with margins on both sides

Losses: average D_g, scenario d_s = p_As - p_Bs. Margins (security): 10 points and 30 points.
- BLOCK if D_g > 10 or some d_s > 30 is established.
- RELEASE if D_g < 10 **and** every d_s < 30 is established (intersection-union).
- INCONCLUSIVE otherwise.

Scenario tests: exact unconditional tests of d_s <= 30 and d_s >= 30, ordered by the score statistic of Farrington and Manning, p-value maximised over the unknown pass rate on the boundary (grid of 0.001). The size is checked by enumeration, also inside the null region. The average keeps its normal bounds.

Error budget: false block at most 5% = 2.5% average + 2.5% scenarios (Holm); false release at most 5%, each component tested at 5%. With two looks: block 1.25% + 1.25% per look for each part; release with Pocock's constant 1.875 at both looks. Stages are combined by z = Phi^-1(1-p) with weights fixed by the planned numbers of runs.

Designs, fixed now:
- one stage with 20, 40 and 60 runs per scenario;
- T1: 10 runs in all scenarios, then 10 more in all and 40 more in each scenario that is still open;
- T2: 20 runs in all scenarios, then 40 more in each open scenario, and in all scenarios if the average is open.
"Open" = neither accepted nor blocked. T1 and T2 may release at stage 1, because release now needs positive evidence.
The earlier rule (block if a loss against zero is found, release if none is found) is kept for comparison.

Reported for every design: false-release risk, false-block risk, share inconclusive, mean runs for acceptable, unacceptable and all candidates; the eight worlds of the first revision plan.

## 2. Stress tests of the complete procedure

Designs: earlier rule (one stage 20; reruns in four without early release) and new rule (one stage 40, T2). Conditions, one at a time: run-level effects on the logit scale (sd 0.5 and 1), own for each version or shared by both; a shift of the candidate's runs by -0.5 and +0.5 logits that is not caused by the update; pass rates drawn from their posterior; margins 5/10/15 (average) and 20/30/40 (scenario).

## 3. Calibration on held-out configurations

The perturbation experiment is repeated with critical values from configurations that share no base model with A or B (security) and from the settings of models other than that of A (coding, leave one model out), and with both models excluded. The false-alarm rate reached on A with the same value is reported next to the alarm rates. Curves: alarm rate for preserved outcomes and for losses against the observed mean false-alarm rate, 0 to 10%; partial AUC (false alarms up to 10%) of loss against preserved outcomes.

**What would overturn the claim.** If, with held-out critical values, the trace test alarms in fewer than 20% of the comparisons with preserved outcomes (half of the runs selected), the claim that trace alarms are not specific to loss is withdrawn.

## 4. Matched perturbations

Same baseline runs, same candidate runs, same donor version (weaker by at least the margin), same replaced cells. Arm 1: every replaced run gets a donor with the same outcome. Arm 2: identical, except that a fixed number of replaced passes gets a failed donor, so that the observed loss is exactly 10 points (security, 6 of 60) or 3 points (coding). Reported: alarm rates in both arms at calibrated values, their difference, and the AUC between the arms. If the AUC of a trace test is 0.8 or more, the statement "limited discriminatory value" is withdrawn for it.

## 5. Valid stage p-values

The normal approximation of the stratified outcome test is replaced by the exact conditional p-value (convolution of hypergeometric distributions). The false-alarm rate and the RQ4 results are repeated with it. If the denominator of Eq. (2) is zero, no scenario carries information: Z = 0 and p = 1.

## 6. Run-level effects and time (coding)

Three separate questions: (a) shared effects inside a run: permute the runs separately in every task; (b) order: does the statistic of complete runs change with the run number (trend, permutation of complete runs); (c) unusual runs. (a) does not show that complete runs are not exchangeable.

## 7. Coding results by model

The main coding results are given for each of the three models, with the two temperatures of a model kept together, and with one model left out.
