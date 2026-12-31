# Contributing

The most useful contribution is a trace-based detector that passes the test of this study: it stays quiet when outcomes are preserved, and it alarms when successes are taken away from otherwise equal samples. The perturbation and the matched samples are in `study/rv_traces.py`, `study/rv2_traces.py` and `study/rv3_tau.py`.

**Reporting an error.** Open an issue with the file, the input, the result you got and the result you expected. Errors found after the first analysis are listed in `study/CORRECTIONS.md`.

**Changing the code**

1. Run `python check.py` before and after the change.
2. If a change can affect a result, run `python study/reproduce.py <empty folder> 5` with the public data.
3. Do not edit the analysis plans (`study/*PLAN*.md`). Their hashes show that they were not changed after the results were known. New analyses get a new plan.
4. Do not edit files in `study/results` by hand.

**Scope.** `experiment/` runs an agent against deliberately vulnerable containers. Use it only on a machine you control, and never against systems of others. Never commit API keys.
