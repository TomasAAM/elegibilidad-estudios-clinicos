# EST-01 eligibility screening

Screen fictional Spanish-language clinical notes locally with deterministic Python rules. Results support review and have no external clinical validation.

[Project wiki](wiki/index.md) · [Architecture](wiki/wiki/architecture.md) · [Privacy](wiki/wiki/privacy.md)

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run these commands in PowerShell from the repository root. Tested with uv 0.10.12. The Python pin selects 3.12.10. The runtime uses only the standard library. Keep the Python pin, pyproject.toml and uv.lock together in version control.

Black 26.3.1 is a development dependency. The first sync builds Black from source for compatibility with Windows Application Control. It needs access to the package index for uncached packages and build tools.

```powershell
uv sync --locked
uv run --locked python --version
uv run --locked black --check src scripts tests
New-Item -ItemType Directory -Force data/raw, data/processed | Out-Null
```

The synthetic demo and unit tests work immediately. For the full evaluation, place local copies of `notas_clinicas.csv`, `etiquetas.csv` and `ejemplos_aceptacion.json` in `data/raw/`. Keep the originals unchanged. To read from another folder, set `$env:EST01_DATA_DIR` to its absolute path. No script writes patient reports to disk.

## Synthetic demo

Run this first from the repository root after setup. It needs no local study
files. The three fictional cases show a potential candidate, an exclusion and
a review, with English notices and verbatim Spanish evidence.

```powershell
$env:PYTHONPATH = "$PWD\src"
uv run --locked python -X utf8 -m scripts.demo
```

## Run

Set the source path in each new shell before running commands.

```powershell
$env:PYTHONPATH = "$PWD\src"
uv run --locked python -m unittest discover -s tests -v
uv run --locked python -m scripts.explore
uv run --locked python -m scripts.evaluate
```

To run either [test suite](wiki/wiki/testing.md) independently, use the same source path and choose one command.

```powershell
uv run --locked python -m unittest discover -s tests/unit -v
uv run --locked python -m unittest discover -s tests/integration -v
```

Unit tests use synthetic inputs. Integration tests skip when their required local files are missing. Exploration and evaluation require the CSV files. The acceptance test also requires the JSON file.

## Exploration
The script prints aggregates only. It checks section order, marker coverage,
and consistency of supplied outcomes with supplied criterion labels.
Marker coverage does not measure classification accuracy.

Across 60 distinct patients and six doctors, 56 notes contain all four
headings and all preserve their relative order. Mean Jaccard similarity for
sets of normalized three-word sequences occurring in at least three notes
was 54.60% within doctors and 55.31% across doctors. For nine optional
phrases selected from this sample, the means were 22.05% and 22.96%.
One-sided tests shuffled doctor assignments 9,999 times with fixed group
sizes (seed 42). Neither comparison suggests greater similarity within
doctors. These exploratory results apply only to this synthetic sample.
No patient has repeat observations. All 30 labels contributed to exploration.

## Local privacy boundary

Use `eligibility.privacy.local_report` for local physician output. Never serialize
raw records, log note text, or forward reports to a model. Reports contain
sensitive clinical information and a patient code. Notices use fixed language and criterion names to identify missing information
or reasons for exclusion. A separate allowlist restricts verbatim excerpts.
Unsupported evidence and outcomes inconsistent with the supplied findings
block the report. Validation cannot establish whether the underlying
interpretation is correct.

There is no LLM integration or consent mechanism. Keep processing local.
Any future external processing requires a separate design with verified
patient permission before disclosure. Redaction alone does not grant permission.

## Local eligibility screening

The evaluator prints aggregate counts only. A local application can build a sensitive report in memory from a validated row.

```python
from eligibility.models import NoteRecord
from eligibility.privacy import local_report
from eligibility.rules import assess

note = NoteRecord(**row)
report = local_report(note, assess(note))
```

The supplied Norma Técnica N°231 reference defines biological sex codes
1 (male) and 2 (female). Both are configured in `StudyConfig`. The fictional
protocol exempts code 1 or age over 50 from pregnancy assessment. Otherwise,
unrecognized codes leave pregnancy applicability unresolved.

The simple baseline screens on age, explicit diabetes type and HbA1c.
It rejects a known failed inclusion and sends missing required values to
review. The assistant also evaluates diagnosis duration, pregnancy when
applicable, renal function, insulin and participation in another study.
A known disqualifier takes precedence over incomplete information.
The reference date is December 16, 2026. When a month-only date falls in
the exact cutoff month, the day is unknown and that criterion stays unresolved.
Equivalent numeric values and repeated insulin statements with the same
meaning are combined. Conflicting recognized values trigger review unless
another finding settles the outcome.

### Results on the 30 supplied labels

Accuracy is the fraction of exact three-class matches. Candidate precision
is the share of candidate alerts labeled as candidates.

| Method | Accuracy | Candidate precision | Candidate recall |
| --- | ---: | ---: | ---: |
| Simple baseline | 17/30 (56.7%) | 10/23 (43.5%) | 10/10 |
| Seven rules | 30/30 (100%) | 10/10 (100%) | 10/10 |

All 210 individual criterion statuses matched. Across all 60 notes the
assistant predicted 20 candidates, 28 non-candidates and 12 reviews.
Only 30 have ground truth. These are development results on a highly
templated fictional dataset used during exploration. Unseen phrasing,
historical references and negations outside the supported patterns can
cause errors. No external validation was performed.

### Wording and context checks

Two local experiments independently replaced one expression throughout the
30 labeled notes, preserving the reference labels. Only the 29 notes with an
HbA1c value changed in the second experiment. No modified records were saved.

| Wording | Previous accuracy | Revised accuracy | Candidate recall before → after |
| --- | ---: | ---: | ---: |
| Age without a sex term | 17/30 | 30/30 | 0/10 → 10/10 |
| Written-out HbA1c without % | 18/30 | 30/30 | 0/10 → 10/10 |

These targeted checks reuse the development sample. They establish coverage
of two protocol examples only. [Synthetic tests](tests/unit/test_robustness.py)
also exercise discontinued treatment, family history, negation and conflicting
statements. Context cues are limited to recognized phrases within clauses.
Complex subject changes, chronology and unfamiliar medications can still
lead to errors. A past prescription alone leaves current use unresolved.
An unexplained insulin mention alongside a denial triggers review unless
another finding already disqualifies the case. A medication name without
an explicit insulin term may still be missed.

The evaluator counts candidate alerts separately from referrals for review.
On the labeled notes, the assistant sent 6/30 to review and the baseline
sent 1/30. Neither rejected a labeled candidate or sent one to review.
The evaluation reports undefined precision if there are no candidate alerts.

### Three observed baseline errors

The baseline incorrectly flagged eight non-candidates and five review
cases as candidates. The assistant made no observed errors on these labels.
Three examples of the baseline's failure modes follow.

1. Two cases passed the initial screen despite current insulin use.
   The assistant identified an active insulin medication as an exclusion.
2. Two cases met the type requirement but had insufficient diagnosis
   duration. The assistant compared the diagnosis month with the one-year
   threshold instead of relying on type alone.
3. One case lacked renal evidence. The baseline issued a candidate alert.
   The assistant retained the unknown renal status and requested review.
