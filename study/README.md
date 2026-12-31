# Study: Changed or Broken?

Everything the paper reports is produced by these files. Python 3.12, packages in `requirements.txt`. No agent is executed.

## Reproduce

```
python reproduce.py <empty folder> 4
```

This runs every analysis again in a separate copy, from the raw security traces and the extracted coding features, runs both test files and the number check, and compares all result files with the stored ones. On the authors' laptop (8 threads) it took about 15 minutes on 31 December 2026 (5 jobs). All seeds are fixed inside the scripts.

## Data

| Data | Source | Version |
|---|---|---|
| Security | Hugging Face `sailab-vienna/privesc-llm-evals` (MIT) | revision `5dba67dfd4c16da78a720c16f01e93820cb3471c`; read from `../../dataset/privesc-llm-evals` or from the folder in `PRIVESC_DATA` |
| Coding | Hugging Face `ASSERT-KTH/agentic-evals-artifacts` (CC BY 4.0) | revision `2ef16ea45b534cb0a2dd70a601537110e338b25f` (29 December 2026, after the maintainers corrected two swapped files) |
| Customer service | GitHub `sierra-research/tau2-bench` (MIT), 14 files in `data/tau2/results/final` | commit `9826b62bc1ef4d00e70339c0d84a083d7e35ec79`; `fetch_tau2.py` downloads them (365 MB) to `data_tau2` or `TAU2_DATA`; hashes in `data_tau2/SOURCE.txt` |

The coding features in `data/` were made once with `stream_coding_traces.py nano|r2e <folder>`, which reads the traces from the web (about 14 GB for R2E-Gym). That step is not repeated by `reproduce.py`. The customer-service features are extracted again if the raw files are present; otherwise the stored features are used. The script reads the `main` branch; for an exact repetition, replace `main` by the revision above.

## Which command makes which table or figure

| In the paper (S: supplement) | Command | Result file |
|---|---|---|
| Fig. 2 | `rq1_unchanged.py`, `rv_uncertainty.py` | `rq1.json`, `rv_uncertainty.json` |
| Fig. 3 | `rv_traces.py security`, `nano`; `rv3_tau.py` | `rv_traces_*.json`, `rv3_tau.json` |
| Table IV | `rv2_traces.py security`, `nano`; `rv3_tau.py` | `rv2_traces_*.json`, `rv3_tau.json` |
| Fig. 4 | `rq3_cost.py` | `rq3.json` |
| Fig. 5, Table V, VI, S14 | `rv2_procedure.py` (uses `margins.py`); simple rules, early release, coding: `rv_procedure.py` | `rv2_procedure.json`, `rv_procedure.json` |
| Worst pairs simulated again | `rv3_worst.py` | `rv3_worst.json` |
| Table VII | `rv3_suites.py` | `rv3_suites.json` |
| Table S1, S2, size of the exact tests | `rv2_procedure.py`, `margins.py` | `rv2_procedure.json` |
| Table S3 | `rq5_batches.py`; order of the runs: `rv2_runs.py` | `rq5.json`, `rv2_runs.json` |
| Table S4 | `rv_traces.py` (nominal), `rv2_traces.py` (other models) | `rv_traces_*.json`, `rv2_traces_*.json` |
| Table S5, S6 | `rv_traces.py security`, `nano`, `r2e` (needs `fingerprint.py`) | `rv_traces_*.json` |
| Fig. S1, held-out calibration, results by model | `rv2_traces.py security`, `nano` | `rv2_traces_*.json` |
| Table S7, prompt changes | `rq2_meaning.py`, `rq5_batches.py` | `rq2.json`, `rq5.json` |
| Table S8, S9, S10 | `tau_features.py`, `rv3_tau.py` | `rv3_tau.json` |
| Table S11, S12, S13 | `rv_power.py` | `rv_power.json` |
| Fig. S2 | `run_rq4.sh`, `rv_uncertainty.py`, `rv_rerun.py` (whole runs; canceling gains and losses); with a last word `exact`: exact stage p-values | `rq4_*.json`, `rv2_exact_*.json`, `rv_uncertainty.json`, `rv_rerun.json` |
| Table S15 | `rq1`, `rq2`, `rq4`, `rv3_tau`, `rv3_suites` as above | |
| All figures as files | `make_figures.py` | `../paper/figures` |

Table I, II, III and Fig. 1 are descriptive. Results by scenario are in `results/scenarios.csv` and in `rv_traces_security.json`. Ranges with one version left out are the `loo` entries of the result files.

## Other files

| File | What it is |
|---|---|
| `ANALYSIS_PLAN.md`, `.sha256` | First plan with the expectations E1 to E4. Two hashes: the plan as first written, and the plan with the addendum of the same day that fixed the R2E-Gym sample |
| `REVISION_PLAN.md`, `REVISION_PLAN_2.md`, `.sha256` | Second and third plan, each written before the analyses it lists. All of them are exploratory |
| `REVISION_PLAN_3.md`, `REVISION_PLAN_3_ADDENDUM.md`, `.sha256` | Fourth plan: stricter exact tests, two definitions of an error, and the third domain with the expectations V1 to V5, written before any customer-service file was opened. The addendum changes the donor rule of V3 |
| `CORRECTIONS.md` | What was wrong or changed after the first analysis |
| `gates.py`, `common.py` | Loaders, detectors, bounds, earlier release rule, intervals over versions |
| `margins.py`, `exact.py` | Exact tests of one scenario against a margin; exact stage p-values |
| `fingerprint.py`, `FINGERPRINT.md` | Independent reimplementation of the published fingerprint representation of AgentAssay, and the correspondence of the 14 dimensions |
| `test_gates.py`, `test_common.py` | 32 unit tests (12 and 20) |
| `quoted.py`, `quoted_numbers.json`, `check_numbers.py` | The numbers in the paper, how each is computed, and the check of the text against the results |
| `../literature` | Search queries, results, the reference audit and the DOI audit |
| `../paper/source` | Text templates; `fill.py` writes `paper.tex` and `supplement.tex` with the numbers from `results/`, `../paper/build.sh` compiles both |

The pilot in `../pilot` came first. Where numbers differ, this study is correct.
