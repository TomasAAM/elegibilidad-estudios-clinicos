"""Load versioned study settings independently of clinical inputs."""

import tomllib
from argparse import ArgumentParser
from functools import cache
from pathlib import Path

from .models import StudyConfig

_ROOT = Path(__file__).resolve().parents[2] / "config"
DEFAULT_STUDY = _ROOT / "studies" / "EST-01.toml"
STANDARDS = _ROOT / "standards.toml"


def _table(data: object, *keys: str) -> dict:
    if not isinstance(data, dict) or set(data) != set(keys):
        raise ValueError("Expected exactly these settings: " + ", ".join(keys))
    return data


def load_config(path: Path = DEFAULT_STUDY, standards: Path = STANDARDS) -> StudyConfig:
    """Read a complete study variant and shared coding tables.

    Parameters
    ----------
    path : Path
        Study TOML file.
    standards : Path
        Shared identifier and sex codes.

    Returns
    -------
    StudyConfig
        Immutable validated protocol settings.

    Examples
    --------
    >>> load_config().study_code
    'EST-01'
    """
    with path.open("rb") as stream:
        data = _table(tomllib.load(stream), "study", "inclusion", "exclusion")
    with standards.open("rb") as stream:
        codes = _table(tomllib.load(stream), "biological_sex", "identifier_type")
    study = _table(data["study"], "code", "reference_date")
    inc = _table(data["inclusion"], "age", "hba1c", "diagnosis")
    exc = _table(data["exclusion"], "renal", "other_study", "pregnancy")
    age = _table(inc["age"], "minimum", "maximum")
    hba1c = _table(inc["hba1c"], "minimum", "maximum")
    diagnosis = _table(inc["diagnosis"], "icd10", "minimum_years")
    sex = _table(codes["biological_sex"], "male", "female")
    return StudyConfig(
        study_code=study["code"],
        reference_date=study["reference_date"],
        age_min=age["minimum"],
        age_max=age["maximum"],
        hba1c_min=hba1c["minimum"],
        hba1c_max=hba1c["maximum"],
        min_diagnosis_years=diagnosis["minimum_years"],
        icd10=diagnosis["icd10"],
        egfr_threshold=_table(exc["renal"], "egfr_threshold")["egfr_threshold"],
        other_study_months=_table(exc["other_study"], "lookback_months")[
            "lookback_months"
        ],
        pregnancy_max_age=_table(exc["pregnancy"], "maximum_age")["maximum_age"],
        male_sex_code=sex["male"],
        female_sex_code=sex["female"],
        medical_record_code=_table(codes["identifier_type"], "medical_record")[
            "medical_record"
        ],
    )


@cache
def default_config() -> StudyConfig:
    """Read the default protocol once per process.

    Returns
    -------
    StudyConfig
        Shared immutable settings.

    Examples
    --------
    >>> default_config().icd10
    'E11'
    """
    return load_config()


def cli_config() -> StudyConfig:
    """Select a study variant for a command-line run.

    Returns
    -------
    StudyConfig
        Validated settings for this run.

    Examples
    --------
    >>> cfg = cli_config()  # doctest: +SKIP
    """
    parser = ArgumentParser()
    parser.add_argument(
        "--study", type=Path, default=DEFAULT_STUDY, help="Study TOML path"
    )
    args = parser.parse_args()
    try:
        return load_config(args.study)
    except (OSError, ValueError) as error:
        parser.error(f"Invalid study configuration: {error}")
