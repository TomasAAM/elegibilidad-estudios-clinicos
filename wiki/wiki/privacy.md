# Privacy

Keep source records and reports local. Never log note text, disclose identifiers to a model or copy individual records into documentation. Use aggregate script output for comparisons.

[Local reporting](../../src/eligibility/privacy.py) checks record alignment, patient-code format, and bounded verbatim evidence. Reports still contain a patient code and clinical information. A successful check does not establish clinical correctness.

No model transport or consent mechanism exists. The assessment stores an immutable copy of findings and has no model fallback fields. Review [synthetic privacy checks](../../tests/unit/test_privacy.py) and [local package checks](../../tests/integration/test_privacy.py) whenever changing patterns or output.
