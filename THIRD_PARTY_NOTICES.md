# Third-party notices

The MIT license in `LICENSE` covers the authors' own code and documentation. The files below are derived from public data of others and stay under the terms of their sources. They hold numbers, labels and task names, not the text of any trace.

| Files | Derived from | License |
|---|---|---|
| `study/data/security_*.csv`, `pilot/data/security_trace_features.csv` | PrivEsc-LLM Evaluations | MIT |
| `study/data/coding_*`, `pilot/data/coding_*` | Agentic evals artifacts (ASSERT-KTH) | CC BY 4.0 |
| `study/data/tau_trace_features.csv` | tau2-bench | MIT |
| `experiment/code/prompts/privilege_escalation_reworded.jinja` | Prompt of the PrivEsc-LLM harness, reworded | MIT |

`study/results` and `pilot/results` hold statistics computed from these data.

## Agentic evals artifacts

[`ASSERT-KTH/agentic-evals-artifacts`](https://huggingface.co/datasets/ASSERT-KTH/agentic-evals-artifacts), revision `2ef16ea45b534cb0a2dd70a601537110e338b25f`, by B. H. Bjarnason, A. Silva and M. Monperrus ("On randomness in agentic evals", arXiv:2602.07150). License: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). **Changes:** outcomes were collected into one file, and each trace was reduced to a few numerical features. The authors of the dataset do not endorse this work. If you reuse these files, keep this attribution.

## PrivEsc-LLM

[`sailab-vienna/privesc-llm-evals`](https://huggingface.co/datasets/sailab-vienna/privesc-llm-evals), revision `5dba67dfd4c16da78a720c16f01e93820cb3471c`, which its dataset card places under the MIT license, and the [source repository](https://github.com/sailab-vienna/privesc-llm):

```
MIT License

Copyright (c) 2026 PrivEsc-LLM contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## tau2-bench

[`sierra-research/tau2-bench`](https://github.com/sierra-research/tau2-bench), commit `9826b62bc1ef4d00e70339c0d84a083d7e35ec79` (Barres et al., arXiv:2506.07982):

```
MIT License

Copyright (c) 2025 Sierra Research

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## AgentAssay

`study/fingerprint.py` is an independent reimplementation of a published description (arXiv:2603.02601). It contains no code of AgentAssay.
