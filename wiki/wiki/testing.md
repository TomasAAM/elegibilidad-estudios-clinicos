# Testing

Use the [PowerShell commands](../../README.md#run) from the repository root. Keep the `test_` filename prefix and package markers so unittest can discover both suites together.

- [Unit tests](../../tests/unit/) use synthetic inputs and temporary files for CSV ingestion, rule boundaries and privacy checks. They must run without the study package.
- [Integration tests](../../tests/integration/) use local files. The privacy check needs the notes CSV. The eligibility check also needs reference labels and acceptance examples. It verifies the full path from input to local report.

A skipped integration test means its coverage was unavailable. Check the skip count before reporting full verification. Never print individual records on failure.

[Robustness tests](../../tests/unit/test_robustness.py) cover alternative wording, context, conflicting evidence, decision tampering, extraction changes and candidate recall. In December 2026 both targeted wording checks retained all 10 labeled candidates. See the [development results](../../README.md#wording-and-context-checks) for limitations.
