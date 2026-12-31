# Correspondence of the fingerprint test with AgentAssay

`fingerprint.py` is an independent reimplementation of the published fingerprint representation (arXiv:2603.02601, Definition 7.1; repository qualixar/agentassay, commit 7da9a259). No code was copied. The original tool was **not** run, so agreement with its outputs has not been tested. The unit tests `test_fingerprint` and `test_fingerprint_all_dimensions` compare all 14 dimensions with values worked out by hand.

Mapping of a recorded run to steps: one `llm` step per assistant message and one `tool` step per tool call. A tool step is an error if its exit code is not zero or if it timed out.

| Dimension | What we compute | Note |
|---|---|---|
| `tool_entropy` | entropy of tool names, divided by its maximum; 0 with fewer than two tools |  |
| `tool_count` | log(1 + number of tool calls) |  |
| `unique_tools_ratio` | distinct tools / tool calls | security agents have few tools |
| `step_count` | log(1 + number of steps) | related to the length of a run and hence to the outcome |
| `max_chain_depth` | longest sequence of tool steps / steps |  |
| `backtrack_ratio` | share of steps that call the same tool as the step before |  |
| `output_length_log` | log(1 + characters of the last assistant message) | last message used as final output |
| `has_structured_output` | 0 | constant in our data: these agents have no structured final output |
| `sequence_complexity` | distinct pairs of consecutive tools / such pairs |  |
| `reasoning_depth` | log(1 + characters per step, over all steps) | text of messages and arguments of tool calls |
| `error_rate` | error steps / steps |  |
| `recovery_rate` | share of error steps followed by a step without error | 0 if there was no error |
| `tokens_per_step` | log(1 + total tokens / steps) | total of the trace, not per step |
| `duration_per_step` | log(1 + milliseconds / steps) | model time plus tool time |
