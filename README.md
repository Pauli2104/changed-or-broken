# Changed or Broken?

**Distinguishing behavioral change from capability regression in autonomous AI agents.**

When an AI agent's execution traces change after an update, has its capability deteriorated—or has only its behavior changed?

Trace-based observability can reveal how an agent behaves, but behavioral divergence does not necessarily imply regression. This repository provides an empirical evaluation of that distinction across **45,800 recorded traces from three public benchmarks**, together with a margin-based statistical procedure for deciding whether to release an updated agent.

The repository accompanies the manuscript *Changed or Broken? Distinguishing Behavioral Change from Capability Regression in Autonomous AI Agents* by **Pauli Otaño and Cristian Rodriguez Rivero** manuscript submitted to the IEEE Transactions on Software Engineering.

## Main findings

### Behavioral change is not necessarily capability regression

We constructed an **outcome-preserving perturbation** by replacing approximately one third of an agent's recorded runs with runs from another agent on the same task and with the same observed outcome. This changes execution behavior without changing the observed successes and failures of the perturbed sample.

Under a common empirical false-alarm ceiling, the detectors produced the following alarm rates:

| Detector | Linux privilege escalation | Software repair | Customer service |
| --- | ---: | ---: | ---: |
| Trace-based test | 83.8% | 87.5% | 100.0% |
| Outcome-based test | 1.3% | 1.7% | 0.0% |

In a stricter matched-sample experiment, a fixed number of successes was replaced with failures. The evaluated behavioral-divergence tests provided little discrimination between the outcome-preserving and loss-inducing conditions (AUC 0.48–0.52).

**A trace alarm can provide evidence of behavioral change. On its own, it is not reliable evidence of capability regression for the detectors and perturbations evaluated here.** This does not imply that every trace-based regression detector is ineffective, nor that outcome preservation establishes equivalence between deployable agents.

### Release decisions require affirmative evidence

The proposed release procedure evaluates both aggregate and scenario-specific losses against prespecified acceptability margins.

| Decision | Interpretation |
| --- | --- |
| **Release** | There is sufficient evidence that all applicable losses are below their respective margins. |
| **Block** | There is sufficient evidence that at least one applicable loss exceeds its margin. |
| **Inconclusive** | The available evidence does not justify either decision. |

In simulations based on the security benchmark, the proposed procedure achieved:

| Metric | Observed result |
| --- | ---: |
| False releases among unacceptable candidates | 0.2% |
| False blocks among acceptable candidates | 0.0% |
| Inconclusive verdicts | 34.8% |
| Mean execution cost relative to the earlier procedure | 2.3× |

These are empirical simulation results, not guarantees of zero error in deployment. The theoretical error-control argument depends on valid stagewise inference and comparable evaluation conditions, including the assumptions described in the manuscript.

## Quick start

**Requirements:** Python 3.12.

From the repository root:

```bash
python -m pip install -r study/requirements.txt
python check.py
```

Once dependencies are installed, `check.py`:

- verifies the recorded hashes of the analysis plans;
- runs the available unit tests;
- requires no agent execution, API key, or additional dataset download.

Tests requiring the public security dataset are skipped if it is unavailable. The quick check therefore verifies the included artifact but does **not** substitute for full reproduction of the empirical results.

## Reproduce the study

### 1. Obtain the public security dataset

Download [`sailab-vienna/privesc-llm-evals`](https://huggingface.co/datasets/sailab-vienna/privesc-llm-evals) at the following pinned revision:

```text
5dba67dfd4c16da78a720c16f01e93820cb3471c
```

Set the `PRIVESC_DATA` environment variable to the local dataset directory.

For example, on Linux or macOS:

```bash
export PRIVESC_DATA="/path/to/privesc-llm-evals"
```

On Windows PowerShell:

```powershell
$env:PRIVESC_DATA = "C:\path\to\privesc-llm-evals"
```

### 2. Optionally download the customer-service data

```bash
python study/fetch_tau2.py
```

This optional download requires approximately 365 MB. If the original files are unavailable, the reproduction uses the included extracted features. Features extracted from the software-repair traces are also included; their extraction procedure is documented in [`study/README.md`](study/README.md).

### 3. Run the full reproduction

Create an empty output directory and execute:

```bash
mkdir reproduced-results
python study/reproduce.py reproduced-results 5
```

The reproduction reruns the analyses and compares the generated result files against the stored results. It takes approximately **12–15 minutes** on an eight-thread laptop, although runtime depends on the system.

For detailed commands, expected outputs, and the mapping between analyses and manuscript tables and figures, see [`study/README.md`](study/README.md).

## Repository contents

| Path | Description |
| --- | --- |
| [`check.py`](check.py) | Offline artifact verification and unit tests |
| [`study/`](study/) | Final analyses, extracted features, recorded results, and tests |
| [`study/README.md`](study/README.md) | Detailed reproduction instructions and mapping of analyses to manuscript tables and figures |
| [`study/margins.py`](study/margins.py) | Exact scenario-level statistical tests against acceptability margins |
| [`study/rv2_procedure.py`](study/rv2_procedure.py) | Margin-based release procedure and simulation |
| `study/*PLAN*.md` | Four dated analysis plans and an addendum, with recorded hashes |
| [`study/CORRECTIONS.md`](study/CORRECTIONS.md) | Transparent record of corrections made after examining results |
| [`experiment/`](experiment/) | Protocol and code for a planned prospective experiment; **not yet conducted** |
| [`pilot/`](pilot/) | Initial exploratory analyses; where results differ, use the final analyses in `study/` |
| [`literature/`](literature/) | Documented literature search queries, results, and reference audit |

The manuscript is not distributed with this repository. References to `../paper` in the documentation point to a separate manuscript directory. The `check_numbers.py` script requires the manuscript to verify correspondence between reported values and stored results.

## Scope and limitations

- **Retrospective design.** The evaluation uses recorded executions; no actual software update was evaluated prospectively.
- **Limited independent configurations.** The evaluated versions with sufficient traces comprise 12 security, six software-repair, and four customer-service configurations. The large trace count should not be confused with the number of independent versions.
- **Construct validity.** Capability is operationalized through benchmark-defined outcomes. Outcome-based tests have an advantage by construction because regression is defined using these outcomes; the findings do not establish that they are superior for every testing objective.
- **Conditional error control.** The proposed 5% error-control target depends on the assumptions of the statistical procedure. Under strong shared run effects, the worst simulated false-release rate reached 11.0%. Differential evaluation conditions between versions can also invalidate the intended protection.
- **Exploratory and confirmatory analyses.** Only a subset of analyses was prospectively specified before the corresponding data were examined. Two of the first four expectations were not met, and the release procedure was revised twice in response to deficiencies identified in earlier versions. These decisions are documented in the artifact.
- **External validity.** The findings concern the evaluated benchmarks, detectors, perturbations, and simulation conditions. Prospective experiments are needed to establish generalizability to real agent updates and production settings.

## Responsible use

> [!WARNING]
> The planned prospective experiment in `experiment/` is designed to execute an agent against deliberately vulnerable containers. Run it only in an authorized, isolated environment that you control. The experiment has not yet been conducted, and is not required for reproduction of the reported retrospective study.

The repository is a research artifact, not a production-ready agent certification system or a guarantee of safe deployment.

## License and citation

The repository is released under the [MIT License](LICENSE), subject to the applicable terms of third-party materials.

Files derived from public datasets retain their original licensing terms, including **CC BY 4.0** for the software-repair data. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for attribution and licensing details.

If you use the artifact, its methods, or results in academic work, please cite the accompanying manuscript using [`CITATION.cff`](CITATION.cff) or GitHub's **Cite this repository** option.

**Authors:** Pauli Otaño and Cristian Rodriguez Rivero.
