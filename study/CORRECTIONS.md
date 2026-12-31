# Corrections and changes after the first analysis

All dates are 31 December 2026.

1. **Wrong feature.** The security feature `text_turn` had counted blocks of text instead of characters. `../pilot/extract_security_features.py` now counts characters; separately stored reasoning is not counted. Only this column changed. RQ1, RQ2 and the five security settings of RQ4 were repeated. No expectation changed its verdict.

| Result | Before | Corrected |
|---|---|---|
| Trace alarms, a quarter of the runs selected, same outcomes (security, nominal level) | 58.5% | 54.9% |
| Trace alarms on unchanged security versions | 4.6% | 4.5% |
| AUC of trace distance for material regressions (security) | 0.51 | 0.55 |
| Same, for a material difference in either direction | 0.53 | 0.75 |
| Anchored trace test, material regressions found | 91.6% | 87.4% |
| RQ4, broad change, reruns by trace shift (security) | 71.0% | 69.0% |

2. **Two meanings of "regression".** The first draft called a loss a regression when it was significantly above zero and its estimate was at least the margin. The release rule now needs the whole confidence bound beyond the margin. Of 1,669 security comparisons called material before, 275 are now ambiguous. The loss of DeepSWE on R2E-Gym at temperature zero (3.1 points) was called material and is now only a detected loss.

3. **Replacement drew donor runs with replacement.** Samples could contain the same donor run twice, and the trace tests were compared at nominal levels at which they alarm more often. `rv_traces.py` uses every donor run at most once, reports the share actually replaced, keeps complete runs together for coding, and compares all detectors at calibrated critical values.

4. **AUC.** Reference classes for the AUC now come from runs that are not tested. The AUC for a large difference in either direction (security) fell from 0.75 to 0.65 with an interval that includes 0.5, so the earlier remark that the size of a trace shift hints at the size of a capability change was withdrawn. E3 stays "met" as planned, but the nano-agent value is 0.74 under the new classes, above the limit of 0.70. The paper says so.

5. **Unsafe procedure.** The planned two-stage designs could release after stage 1. They released more than half of the candidates in which one scenario broke and another improved. The two designs "no early release" were added **after** this had been seen.

6. **Scenario tests.** Benjamini-Hochberg was replaced by Holm for blocking decisions.

7. **RQ4 choices.** The one-stage even baseline and all settings except security q2/top4 and coding q15/top50 were added after the first plan. The coding setting shown (q8/top50) was chosen after q15 came close to 100% detection.

## Second revision

8. **Two meanings of a scenario loss.** A candidate counted as unacceptable if a scenario lost at least 30 points, but the rule blocked it for any loss found against zero, and released it if none was found. The rule now tests each scenario against the margin in both directions. In the same simulation, false blocks fell from 13.0% to 0.0% and false releases from 0.9% to 0.2%; inconclusive verdicts rose from 14.4% to 34.8% and the mean runs per version from 189 to 434.

9. **Departure from the third plan.** `REVISION_PLAN_2.md` names Pocock's constant 1.875 for both two-stage designs. That constant is for two equal stages. With the first look after a third of the runs the error would be 5.3%. `rv2_procedure.py` uses the exact constants (1.904 for T2; 1.928 for the scenarios of T1). This was found before the paper was rewritten; a first run with 1.875 had already been seen, and its rates differ by at most a few points.

10. **"Equal false-alarm rates".** The calibrated critical values set a common ceiling, not equal rates. The wording was corrected. With values learned from other models only, the ceiling did not hold for coding traces (up to 55.6% false alarms).

11. **"Runs are not interchangeable".** The test in Table V permutes runs within each task. It shows an effect shared by the tasks of a run, not that complete runs are not exchangeable. The text was corrected, and tests for order in time were added.

12. **E3.** The planned result (met) and the result with the revised classes (0.74 for nano-agent, not met) are now reported on separate lines.

13. **Fingerprint test.** The hand-calculated check covered 5 of 14 dimensions; it now covers all 14.

## Third revision

14. **Exact tests searched a grid.** The p-values of the scenario tests were the largest tail probability on a grid of pass rates (step 0.001). A grid can miss the maximum, so they were not proven to be large enough. `margins.py` now bounds the tail probability in every cell of width 0.0002 from above. No decision changed at 10, 20 or 40 runs and six table cells changed at 60. No rate in the paper moved by more than 0.3 points.

15. **Two meanings of a wrong release.** Under a shift between the versions, the paper had called a release wrong according to reference conditions without saying so. Pass rates under reference and under experienced conditions are now defined separately, and errors are given for both.

16. **V3 could not be run as planned.** With four runs per task no pair had enough failed donor runs under the planned rule. The rule was widened in a hashed addendum before any result of V3 was computed. Results for the two pairs of the original rule are reported as well.

17. **"About 9% by chance".** The earlier text said that the highest of many simulated error rates can reach about 9% by chance if the true rate is 5%. For 275 changes with 150 repetitions the value is 11 to 13%. The sentence was removed. The highest 25 rates were simulated again with fresh random numbers (`rv3_worst.py`): the worst false-release rate is 3.8% with independent runs and 11.0% with strong run effects (first estimates 4.7% and 12.7%).
