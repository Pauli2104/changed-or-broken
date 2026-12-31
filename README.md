# changed-or-broken

**When the traces of an AI agent change after an update, did the agent get worse, or only different?**

Observability tools record every step of an agent. It is tempting to read a change in these traces as a regression. This study tests that inference on recorded runs from three public benchmarks and offers a release rule that decides from outcomes.

This repository accompanies the article *Changed or Broken? Distinguishing Behavioral Change from Capability Regression in Autonomous AI Agents* by Pauli Otaño and Cristian Rodriguez Rivero (manuscript in preparation).

## Main results

We replaced about a third of an agent's runs by runs of another agent **with the same observed outcome**. Behavior changes, the pass rate does not.

| Alarm rate, calibrated | Linux privilege escalation | Software repair | Customer service |
| --- | --- | --- | --- |
| Trace test | 83.8% | 87.5% | 100.0% |
| Outcome test | 1.3% | 1.7% | 0.0% |

When matched samples lost a fixed number of successes, tests of behavioral divergence did not notice the difference (AUC 0.48 to 0.52). A trace alarm shows that behavior changed. By itself it is weak evidence that capability fell.

The release rule tests the average and every scenario against stated margins and answers *release*, *block* or *inconclusive*. In simulations based on the security benchmark it released 0.2% of unacceptable candidates and blocked 0.0% of acceptable ones. The price: 34.8% inconclusive verdicts and 2.3 times the runs of our earlier rule.

## Quick start

Python 3.12.

```
pip install -r study/requirements.txt
python check.py
```

`check.py` verifies the hashes of the analysis plans and runs the unit tests. It needs no agent, no API key and no download. Tests that need the public security data are skipped if the data are missing.

## Repeat the study

1. Get [`sailab-vienna/privesc-llm-evals`](https://huggingface.co/datasets/sailab-vienna/privesc-llm-evals) at revision `5dba67dfd4c16da78a720c16f01e93820cb3471c` and set `PRIVESC_DATA` to its folder.
2. Optional, 365 MB: `python study/fetch_tau2.py`. Without these files, the stored features are used.
3. `python study/reproduce.py <empty folder> 5`

This repeats every analysis and compares all result files with the stored ones, in about 12 to 15 minutes on a laptop with 8 threads. The features of the coding traces are included; [`study/README.md`](study/README.md) explains how they were extracted.

## Contents

| Path | What it holds |
| --- | --- |
| [`check.py`](check.py) | Quick check |
| [`study/`](study/) | All analyses, features, results and tests. Its [`README`](study/README.md) maps every table and figure to a command |
| [`study/margins.py`](study/margins.py) | Exact tests of one scenario against a margin |
| [`study/rv2_procedure.py`](study/rv2_procedure.py) | The release rule and its simulation |
| `study/*PLAN*.md` | Four analysis plans and an addendum, with hashes |
| [`study/CORRECTIONS.md`](study/CORRECTIONS.md) | Every correction made after a result had been seen |
| [`experiment/`](experiment/) | Protocol and code of a planned prospective experiment. **Not run yet** |
| [`pilot/`](pilot/) | First exploration. Where numbers differ, `study/` is correct |
| [`literature/`](literature/) | Search queries and results, reference audit |

The manuscript is not part of this repository. Paths to `../paper` in the documentation refer to it, and `check_numbers.py`, which compares the text of the paper with the results, needs it.

## Limits

- The study is retrospective. No update was tested as it happened.
- There are few independent versions: 12 for security, 6 for coding, 4 for customer service.
- Outcome tests have an advantage by construction, because losses are defined by outcomes. The results do not show that outcome tests are better in general.
- The error rates of the release rule hold for independent runs. With strong effects shared by a run, the worst simulated case reached 11.0% false releases instead of at most 5%. If the two versions run under different conditions, the protection is lost.
- Only part of the analyses is confirmatory. Two of the first four expectations were not met, and the release rule was changed twice after its predecessors had shown defects.

> [!WARNING]
> `experiment/` is made to run an agent against deliberately vulnerable containers. Use it only on a machine you control.

## License and citation

MIT, see [`LICENSE`](LICENSE). Files derived from public datasets keep the terms of their sources, among them **CC BY 4.0** for the coding data; see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). To cite this work, use [`CITATION.cff`](CITATION.cff) or the "Cite this repository" button on GitHub.

An AI assistant (Claude, Anthropic) was used to develop the code, the analysis and the documentation.
