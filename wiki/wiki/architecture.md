# Architecture

1. [Ingestion](../../src/eligibility/ingestion.py) reads the two permitted CSV filenames from `data/raw/` or the directory selected by `EST01_DATA_DIR`.
2. [Models](../../src/eligibility/models.py) define the local note, protocol configuration, findings and decision.
3. [Rules](../../src/eligibility/rules.py) match evidence and combine seven findings. Extraction and [report validation](../../src/eligibility/privacy.py) share [patterns](../../src/eligibility/patterns.py). Review changes to these expressions for both coverage and disclosure risk.
4. [Evaluation](../../scripts/evaluate.py) checks join uniqueness and label coverage, builds reports in memory and prints aggregate results. [Exploration](../../scripts/explore.py) separately measures note structure and label consistency.

Run [tests](../../tests/) with and without the supplied inputs to distinguish fixture-independent checks from package acceptance.
