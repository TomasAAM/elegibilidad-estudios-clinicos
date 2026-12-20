"""Shared data structures for the EST-01 eligibility assistant."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from types import MappingProxyType


class Status(str, Enum):
    """Per-criterion status, using the label vocabulary of ``etiquetas.csv``.

    For exclusion criteria, ``CUMPLE`` means the exclusion is present
    (e.g. insulina = cumple means the patient uses insulin).

    Examples
    --------
    >>> value = Status.SIN_INFO.value
    """

    CUMPLE = "cumple"
    NO_CUMPLE = "no_cumple"
    SIN_INFO = "sin_info"
    NO_APLICA = "no_aplica"


class Outcome(str, Enum):
    """Final per-patient decision.

    Examples
    --------
    >>> value = Outcome.REVISAR.value
    """

    CANDIDATO = "candidato"
    NO_CANDIDATO = "no_candidato"
    REVISAR = "revisar"


STUDY_CODE_PATTERN = r"EST-[0-9]{2,4}"
INCLUSION_CRITERIA: tuple[str, ...] = ("edad", "diagnostico", "hba1c")
EXCLUSION_CRITERIA: tuple[str, ...] = ("embarazo", "renal", "insulina", "otro_estudio")
ALL_CRITERIA: tuple[str, ...] = INCLUSION_CRITERIA + EXCLUSION_CRITERIA


@dataclass(frozen=True)
class StudyConfig:
    """Fixed parameters of the fictitious EST-01 protocol.

    Parameters
    ----------
    reference_date : date
        Date against which "1 year ago" and "last 6 months" are computed.
    study_code : str
        Protocol identifier.
    age_min, age_max : int
        Inclusive age limits in years.
    hba1c_min, hba1c_max : float
        Inclusive HbA1c percentage limits.
    min_diagnosis_years : int
        Minimum time since diagnosis.
    egfr_threshold : float
        Renal exclusion cutoff in mL/min.
    other_study_months : int
        Lookback for other study participation.
    pregnancy_max_age : int
        Upper age for assessing pregnancy.
    male_sex_code : str
        Male code from the supplied N°231 reference.
    medical_record_code : str
        Medical record identifier type.
    icd10 : str
        Supported diagnosis category.
    female_sex_code : str
        Female code from the supplied N°231 reference.

    Examples
    --------
    >>> from eligibility.config import load_config
    >>> value = load_config().age_min
    """

    study_code: str
    reference_date: date
    age_min: int
    age_max: int
    hba1c_min: float
    hba1c_max: float
    min_diagnosis_years: int
    egfr_threshold: float
    other_study_months: int
    pregnancy_max_age: int
    male_sex_code: str
    female_sex_code: str
    medical_record_code: str
    icd10: str

    def __post_init__(self) -> None:
        if type(self.study_code) is not str or not re.fullmatch(
            STUDY_CODE_PATTERN, self.study_code
        ):
            raise ValueError("Invalid study code.")
        if type(self.reference_date) is not date:
            raise ValueError("Expected a TOML local date.")
        if self.icd10 != "E11":
            raise ValueError("Only E11 screening is supported.")
        codes = (self.male_sex_code, self.female_sex_code, self.medical_record_code)
        if any(
            type(c) is not str or not re.fullmatch("[A-Z0-9]{1,4}", c) for c in codes
        ):
            raise ValueError("Invalid standardized code.")
        if self.male_sex_code == self.female_sex_code:
            raise ValueError("Biological sex codes must differ.")
        ages = (self.age_min, self.age_max, self.pregnancy_max_age)
        if (
            any(type(v) is not int or v < 0 for v in ages)
            or self.age_min > self.age_max
        ):
            raise ValueError("Invalid age limits.")
        durations = (self.min_diagnosis_years, self.other_study_months)
        if any(type(v) is not int or v <= 0 for v in durations):
            raise ValueError("Durations must be positive integers.")
        limits = (self.hba1c_min, self.hba1c_max, self.egfr_threshold)
        if any(
            type(v) not in (int, float) or not math.isfinite(v) or v <= 0
            for v in limits
        ):
            raise ValueError("Expected positive finite thresholds.")
        if not self.hba1c_min <= self.hba1c_max <= 100:
            raise ValueError("Invalid HbA1c interval.")


@dataclass(frozen=True, repr=False)
class NoteRecord:
    """One row of ``notas_clinicas.csv``.

    Parameters
    ----------
    nota_id, paciente_id, tipo_identificador, sexo_biologico_codigo, medico_id : str
        Local record metadata retained for matching and applicability.
    texto : str
        Sensitive source text for local assessment only.

    Examples
    --------
    >>> value = NoteRecord("", "", "", "", "", "")
    """

    nota_id: str
    paciente_id: str
    tipo_identificador: str
    sexo_biologico_codigo: str
    medico_id: str
    texto: str


@dataclass(frozen=True, repr=False)
class Finding:
    """Result of evaluating one criterion on one note.

    Parameters
    ----------
    status : Status
        Criterion status.
    quote : str | None
        Word-for-word excerpt of the note supporting the status, or None
        when there is no evidence (``sin_info``).
    detail : str
        Short machine-readable explanation (value parsed, reason, ...).
    value : float | None
        Parsed numeric value when relevant (age, HbA1c, eGFR).
    icd10 : str | None
        Diagnosis category, independent of the protocol duration threshold.

    Examples
    --------
    >>> value = Finding(Status.SIN_INFO)
    """

    status: Status
    quote: str | None = None
    detail: str = ""
    value: float | None = None
    icd10: str | None = None


@dataclass(frozen=True, repr=False)
class PatientResult:
    """Full assessment of one note.

    Parameters
    ----------
    nota_id, paciente_id, medico_id : str
        Local identifiers for verifying record alignment.
    outcome : Outcome
        Decision after applying inclusion and exclusion precedence.
    findings : read-only mapping of str to Finding
        Evidence indexed by protocol criterion.
    study_code : str
        Protocol used for this assessment.
    notice : str
        Internal text excluded from the verified report.

    Examples
    --------
    >>> value = PatientResult("", "", "", Outcome.REVISAR, study_code="EST-01")
    """

    nota_id: str
    paciente_id: str
    medico_id: str
    outcome: Outcome
    findings: Mapping[str, Finding] = field(default_factory=dict)
    notice: str = ""
    study_code: str = field(kw_only=True)

    def __post_init__(self) -> None:
        object.__setattr__(self, "findings", MappingProxyType(dict(self.findings)))
