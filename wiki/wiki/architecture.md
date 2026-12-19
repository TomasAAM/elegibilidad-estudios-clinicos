# Architecture

1. [Ingestion](../../src/eligibility/ingestion.py) reads the two permitted CSV filenames from `data/raw/` or the directory selected by `EST01_DATA_DIR`.
2. [Models](../../src/eligibility/models.py) define the local note, protocol configuration, findings and decision.
3. [Rules](../../src/eligibility/rules.py) match evidence and combine seven findings. The [extraction vocabulary](../../src/eligibility/patterns.py) is separate from the [report allowlist](../../src/eligibility/privacy.py). Reporting repeats the decision check and uses the same disqualification logic to select notice reasons.
4. [Evaluation](../../scripts/evaluate.py) checks join uniqueness and label coverage, builds reports in memory and prints aggregate results. [Exploration](../../scripts/explore.py) separately measures note structure and label consistency.

Run [tests](../../tests/) with and without the supplied inputs to distinguish fixture-independent checks from package acceptance.

The [synthetic demo](../../scripts/demo.py) uses the same reporting path for three fixed examples without reading study files. Results retain a read-only copy of findings.
