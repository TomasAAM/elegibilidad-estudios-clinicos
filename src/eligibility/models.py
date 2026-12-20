"""Shared data structures for the EST-01 eligibility assistant."""

from __future__ import annotations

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
    female_sex_code : str
        Female code from the supplied N°231 reference.

    Examples
    --------
    >>> value = StudyConfig().age_min
    """

    study_code: str = "EST-01"
    reference_date: date = date(2026, 12, 16)
    age_min: int = 40
    age_max: int = 75
    hba1c_min: float = 7.5
    hba1c_max: float = 10.0
    min_diagnosis_years: int = 1
    egfr_threshold: float = 30.0
    other_study_months: int = 6
    pregnancy_max_age: int = 50
    male_sex_code: str = "1"
    female_sex_code: str = "2"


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
    notice : str
        Internal text excluded from the verified report.

    Examples
    --------
    >>> value = PatientResult("", "", "", Outcome.REVISAR)
    """

    nota_id: str
    paciente_id: str
    medico_id: str
    outcome: Outcome
    findings: Mapping[str, Finding] = field(default_factory=dict)
    notice: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "findings", MappingProxyType(dict(self.findings)))
