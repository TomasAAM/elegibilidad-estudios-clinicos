"""Deterministic rules for the fictional EST-01 study."""

import re
from collections.abc import Callable
from datetime import date

from .models import (
    ALL_CRITERIA,
    EXCLUSION_CRITERIA,
    INCLUSION_CRITERIA,
    Finding,
    NoteRecord,
    Outcome,
    PatientResult,
    Status,
    StudyConfig,
)
from .patterns import EVIDENCE_PATTERNS

_MONTHS = (
    "enero febrero marzo abril mayo junio julio agosto septiembre octubre "
    "noviembre diciembre"
).split()
_UNKNOWN = Finding(Status.SIN_INFO, None)


def _match(note: NoteRecord, key: str) -> str | None:
    matches = set(
        re.findall(
            r"\b(?:" + EVIDENCE_PATTERNS[key] + r")(?!\w)", note.texto, re.IGNORECASE
        )
    )
    return matches.pop() if len(matches) == 1 else None


def _finding(quote: str, present: bool | None, value: float | None = None) -> Finding:
    status = Status.SIN_INFO
    if present is not None:
        status = Status.CUMPLE if present else Status.NO_CUMPLE
    return Finding(status, quote, value=value)


def _numeric(note: NoteRecord, key: str, check: Callable[[float], bool]) -> Finding:
    quote = _match(note, key)
    if not quote:
        return _UNKNOWN
    number = re.findall(r"[0-9]+(?:[.,][0-9]+)?", quote)[-1]
    value = float(number.replace(",", "."))
    return _finding(quote, check(value), value)


def _age(note: NoteRecord, cfg: StudyConfig) -> Finding:
    return _numeric(note, "edad", lambda x: cfg.age_min <= x <= cfg.age_max)


def _hba1c(note: NoteRecord, cfg: StudyConfig) -> Finding:
    return _numeric(note, "hba1c", lambda x: cfg.hba1c_min <= x <= cfg.hba1c_max)


def _renal(note: NoteRecord, cfg: StudyConfig) -> Finding:
    return _numeric(note, "renal", lambda x: x < cfg.egfr_threshold)


def _months_ago(quote: str, reference: date) -> int:
    month, _, year = quote.casefold().split()[-3:]
    return (
        (reference.year - int(year)) * 12 + reference.month - (_MONTHS.index(month) + 1)
    )


def _diagnosis(note: NoteRecord, cfg: StudyConfig) -> Finding:
    quote = _match(note, "diagnostico")
    if not quote:
        return _UNKNOWN
    if "tipo 1" in quote.casefold():
        return _finding(quote, False)
    if "diagnosticada" not in quote.casefold():
        return _finding(quote, None)
    months = _months_ago(quote, cfg.reference_date)
    threshold = 12 * cfg.min_diagnosis_years
    # A month-only date cannot resolve the exact anniversary.
    if months < 0 or months == threshold:
        return _finding(quote, None)
    return _finding(quote, months > threshold)


def _pregnancy(note: NoteRecord, age: Finding, cfg: StudyConfig) -> Finding:
    if note.sexo_biologico_codigo == cfg.male_sex_code or (
        age.value is not None and age.value > cfg.pregnancy_max_age
    ):
        return Finding(Status.NO_APLICA, None)
    if age.value is None or note.sexo_biologico_codigo != cfg.female_sex_code:
        return _UNKNOWN
    quote = _match(note, "embarazo")
    if not quote:
        return _UNKNOWN
    return _finding(quote, quote.casefold().startswith("embarazo"))


def _insulin(note: NoteRecord) -> Finding:
    quote = _match(note, "insulina")
    if not quote:
        return _UNKNOWN
    return _finding(quote, quote.casefold().startswith("insulina"))


def _trial(note: NoteRecord, cfg: StudyConfig) -> Finding:
    quote = _match(note, "otro_estudio")
    if not quote:
        return _UNKNOWN
    if quote.casefold().startswith("no "):
        return _finding(quote, False)
    if "actualmente" in quote.casefold():
        return _finding(quote, True)
    months = _months_ago(quote, cfg.reference_date)
    if months < 0 or months == cfg.other_study_months:
        return _finding(quote, None)
    return _finding(quote, months < cfg.other_study_months)


def _disqualifies(key: str, finding: Finding) -> bool:
    return (key in INCLUSION_CRITERIA and finding.status == Status.NO_CUMPLE) or (
        key in EXCLUSION_CRITERIA and finding.status == Status.CUMPLE
    )


def _decide(fields: dict[str, Finding]) -> Outcome:
    if any(_disqualifies(k, fields[k]) for k in ALL_CRITERIA):
        return Outcome.NO_CANDIDATO
    if any(f.status == Status.SIN_INFO for f in fields.values()):
        return Outcome.REVISAR
    return Outcome.CANDIDATO


def baseline(note: NoteRecord, cfg: StudyConfig = StudyConfig()) -> Outcome:
    """Screen on age, diabetes type and HbA1c alone.

    Parameters
    ----------
    note : NoteRecord
        Local note.
    cfg : StudyConfig
        Protocol thresholds.

    Returns
    -------
    Outcome
        Simple comparator without duration or exclusions.

    Examples
    --------
    >>> baseline(NoteRecord("", "", "", "", "", "")) == Outcome.REVISAR
    True
    """
    diagnosis = _match(note, "diagnostico")
    if diagnosis and "tipo 1" in diagnosis.casefold():
        return Outcome.NO_CANDIDATO
    statuses = {_age(note, cfg).status, _hba1c(note, cfg).status}
    if Status.NO_CUMPLE in statuses:
        return Outcome.NO_CANDIDATO
    if not diagnosis or Status.SIN_INFO in statuses:
        return Outcome.REVISAR
    return Outcome.CANDIDATO


def assess(note: NoteRecord, cfg: StudyConfig = StudyConfig()) -> PatientResult:
    """Assess all seven EST-01 criteria locally.

    Parameters
    ----------
    note : NoteRecord
        Local record, never sent externally.
    cfg : StudyConfig
        Reference date and study thresholds.

    Returns
    -------
    PatientResult
        Internal assessment. Use local_report before displaying any fields.

    Examples
    --------
    >>> assess(NoteRecord("", "", "", "", "", "")).outcome == Outcome.REVISAR
    True
    """
    age = _age(note, cfg)
    fields = {
        "edad": age,
        "diagnostico": _diagnosis(note, cfg),
        "hba1c": _hba1c(note, cfg),
        "embarazo": _pregnancy(note, age, cfg),
        "renal": _renal(note, cfg),
        "insulina": _insulin(note),
        "otro_estudio": _trial(note, cfg),
    }
    return PatientResult(
        note.nota_id, note.paciente_id, note.medico_id, _decide(fields), fields
    )
