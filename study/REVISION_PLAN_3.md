# Third revision plan (fourth plan of the study)

Written on 31 December 2026 before the analyses below. Parts A to C use data we know, so they are exploratory. Part D uses a public dataset that we have not opened: we have seen only its file names and sizes, and we know in general terms that its authors published average pass rates. Its expectations are therefore a held-out test.

## A. Exact scenario tests

So far the p-value was the largest tail probability on a grid of pass rates (step 0.001). A grid maximum can lie slightly below the true maximum. New: the range is cut into cells, and in every cell the tail probability is bounded from above by taking the pass rate of one version at the upper end and of the other at the lower end. This bound is valid if the rejection regions are monotone (more passes of A or fewer of B never lower the statistic). The code checks this for every table. The same property shows that the maximum over the null region lies on its boundary. 1e-10 is added for rounding. All results of the procedure are recomputed.

## B. Which pass rates define a false release

p* : pass probability under reference conditions. p_obs : marginal pass probability under the conditions in which the runs were made. Run-level effects are simulated so that the marginal probability stays p*. A shift changes p_obs but not p*. The stress tests are reported for both definitions. Expectation: with respect to p_obs the error rates stay at or below 5% under a pure shift, because the runs are still independent.

## C. Simulation error

Counts of wrong decisions and of simulated decisions are saved, with an exact 95% upper limit for rates of zero.

## D. A third domain: customer service

Data: official result files of tau2-bench (sierra-research/tau2-bench, folder data/tau2/results/final, MIT licence, commit 9826b62bc1ef4d00e70339c0d84a083d7e35ec79). Four agent models (claude-3-7-sonnet, gpt-4.1, gpt-4.1-mini, o4-mini), three task sets (airline, retail, telecom), four trials each, simulated user gpt-4.1. In addition gpt-4.1 and o4-mini on telecom with a rewritten policy document ("telecom-workflow"): a small, realistic update.

Success: the reward stored in the file equals 1. Unit: the task. Tasks without four scored trials for all four models are left out and counted. Trial number = complete run.

Features per run, only messages and calls of the agent, all log(1+x): (1) tool calls per agent turn; (2) characters of text per agent turn; (3) completion tokens per agent turn, if recorded; (4) share of distinct calls (name and arguments); (5) characters of arguments per call; (6) characters of tool output per call; (7) share of calls that only read (name starts with get, find, search, list or check); (8) share of transfers to a human. Number of turns and calls are excluded. A feature that is not recorded is dropped, not replaced.

Detectors: stratified trace test (one difference per task, as for coding), pooled trace test, anchored trace test, outcome test. Two runs per task and side, because there are four. The whole-run test needs more runs and is left out. The fingerprint is left out.

Calibration: for every model, all splits of the four trials into two and two, in both orders, and 200 random splits inside tasks. The critical value of a detector is the largest 95% quantile over models and kinds of split. Held-out values leave out the model of A.

Margin: 5 points on average.

- **V1.** Unchanged: the outcome test alarms in at most 5% of comparisons on average at the nominal level, up to simulation error.
- **V2.** Outcomes preserved, half of the runs selected, calibrated values: the stratified trace test alarms in at least half of the comparisons, the outcome test in at most 10%.
- **V3.** Matched samples with an exact loss of 5 points: the AUC between the arms is between 0.40 and 0.60 for the stratified and the pooled trace test and above 0.80 for the outcome test.
- **V4.** Policy change, four against four runs: the trace test alarms for both models at the 5% level, by permutation inside tasks. The outcome result is reported without an expectation.
- **V5.** Procedure T2 on other suites: 40 random suites of 12 tasks from each task set and from the coding benchmark (nano-agent), with recorded pass rates as truth. Mean false release and mean false block at most 5% in each source.

**What would change the paper.** If V2 fails with fewer than 20% trace alarms, the main claim is limited to the first two domains and the abstract says so. If a trace test of change reaches an AUC of 0.80 in V3, "little information about the added loss" is withdrawn for this domain. Every result is reported, met or not.

## E. Presentation

The main paper is shortened towards 12 pages. Details move to a supplement. No result is removed from both.
