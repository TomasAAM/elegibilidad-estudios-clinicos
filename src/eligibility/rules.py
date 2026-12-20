"""Deterministic rules for the fictional EST-01 study."""

import re
from collections.abc import Callable
from dataclasses import replace
from datetime import date

from .config import default_config
from .redaction import _masked_text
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
_MONTH_COUNTS = "un dos tres cuatro cinco seis siete ocho nueve diez once doce".split()


_FAMILY = re.compile(
    r"\b(?:madre|padre|herman[oa]|hij[oa]|familiar(?:es)?|abuela|abuelo)\b"
)
_HISTORY = re.compile(
    r"\b(?:antes|previamente|anteriormente|suspendió|suspendida|suspendido|"
    r"dejó de|usaba|usó|previo|previa|historia de|en el pasado)\b"
)
_UNCERTAIN = re.compile(
    r"\b(?:posible|niega|descarta|considerar|iniciar|podría|duda|sin evidencia de)\b"
)


def _active_insulin(quote: str) -> bool:
    return not quote.casefold().startswith(("sin ", "no "))


def _matches(note: NoteRecord, key: str) -> list[str]:
    """Keep contextual cues local. Return only the matched clinical spans."""
    matches = []
    pattern = r"\b(?:" + EVIDENCE_PATTERNS[key] + r")(?!\w)"
    unresolved = False
    if key == "insulina":
        # Consume recognized spans first so their insulin token is counted only once.
        pattern += r"|(?P<unresolved>\binsulinas?\b)"
    elif key == "otro_estudio":
        pattern += (
            r"|(?P<unresolved>\b(?:participación en|participó en) "
            r"(?:otro|un) estudio\b)"
        )
    for clause in re.split(
        r"[;\n!]|\.(?![0-9])|\bpero\b|,\s*(?=ahora\b|actualmente\b)",
        note.texto,
        flags=re.I,
    ):
        for match in re.finditer(pattern, clause, re.I):
            before = clause[: match.start()].casefold()
            after = clause[match.end() :].casefold()
            if "?" in clause or "¿" in clause:
                return []
            if _FAMILY.search(before):
                continue
            if key == "diagnostico" and re.match(
                r"\s*(?:descartad[ao]|no confirmad[ao]|en estudio)\b", after
            ):
                return []
            if key == "diagnostico" and re.search(
                r"\b(?:sin(?: antecedentes de)?|descartada|sospecha de|riesgo de|"
                r"descartar)\s+$",
                before,
            ):
                return []
            if _UNCERTAIN.search(before) or re.search(
                r"\bno(?:\s+\w+){0,3}\s+$", before
            ):
                return []
            if key in ("insulina", "otro_estudio"):
                if _HISTORY.search(before) or _HISTORY.match(after.strip(" ,(")):
                    continue
                if re.search(r"\b(?:sin|suspende|suspender|suspensión de)\s+$", before):
                    return []
            if match.lastgroup == "unresolved":
                unresolved = True
                continue
            matches.append(match[0])
    if unresolved and (
        key == "otro_estudio" or not any(_active_insulin(q) for q in matches)
    ):
        return []
    return matches


def _match(note: NoteRecord, key: str) -> str | None:
    matches = {q.casefold(): q for q in _matches(note, key)}
    return next(iter(matches.values())) if len(matches) == 1 else None


def _finding(quote: str, present: bool | None, value: float | None = None) -> Finding:
    status = Status.SIN_INFO
    if present is not None:
        status = Status.CUMPLE if present else Status.NO_CUMPLE
    return Finding(status, quote, value=value)


def _numeric(note: NoteRecord, key: str, check: Callable[[float], bool]) -> Finding:
    values = {}
    for quote in _matches(note, key):
        number = re.findall(r"[0-9]+(?:[.,][0-9]+)?", quote)[-1]
        values[float(number.replace(",", "."))] = quote
    if len(values) != 1:
        return _UNKNOWN
    value, quote = values.popitem()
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
    quotes = _matches(note, "diagnostico")
    if not quotes:
        return _UNKNOWN
    type_one = [q for q in quotes if "tipo 1" in q.casefold()]
    if type_one and len(type_one) != len(quotes):
        return _UNKNOWN
    if type_one:
        return _finding(quotes[0], False)
    dates = {
        _months_ago(q, cfg.reference_date): q
        for q in quotes
        if re.search(r" de [0-9]{4}$", q, re.I)
    }
    if len(dates) != 1:
        return Finding(Status.SIN_INFO, quotes[0], icd10=cfg.icd10)
    months, quote = dates.popitem()
    threshold = 12 * cfg.min_diagnosis_years
    # A month-only date cannot resolve the exact anniversary.
    eligible = None if months < 0 or months == threshold else months > threshold
    return replace(_finding(quote, eligible), icd10=cfg.icd10)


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
    evidence = {}
    for quote in _matches(note, "insulina"):
        active = _active_insulin(quote)
        evidence[active] = quote
    if len(evidence) != 1:
        return _UNKNOWN
    active, quote = evidence.popitem()
    return _finding(quote, active)


def _trial(note: NoteRecord, cfg: StudyConfig) -> Finding:
    # A present-tense denial does not rule out participation during the lookback.
    negative = None
    uncertain = False
    for quote in _matches(note, "otro_estudio"):
        text = quote.casefold()
        if text.startswith("no participa actualmente"):
            uncertain = True
            continue
        if text.startswith("no "):
            negative = quote
            continue
        if "actualmente" in text:
            return _finding(quote, True)
        if " hace " in text:
            count = text.split()[-2]
            months = int(count) if count.isdigit() else _MONTH_COUNTS.index(count) + 1
        else:
            months = _months_ago(quote, cfg.reference_date)
        if months < 0 or months == cfg.other_study_months:
            uncertain = True
        elif months < cfg.other_study_months:
            return _finding(quote, True)
        else:
            negative = quote
    if uncertain or not negative:
        return _UNKNOWN
    return _finding(negative, False)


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


def baseline(note: NoteRecord, cfg: StudyConfig | None = None) -> Outcome:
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
    cfg = cfg or default_config()
    note = replace(note, texto=_masked_text(note.texto))
    diagnosis = _diagnosis(note, cfg)
    if diagnosis.quote and diagnosis.icd10 is None:
        return Outcome.NO_CANDIDATO
    statuses = {_age(note, cfg).status, _hba1c(note, cfg).status}
    if Status.NO_CUMPLE in statuses:
        return Outcome.NO_CANDIDATO
    if not diagnosis.quote or Status.SIN_INFO in statuses:
        return Outcome.REVISAR
    return Outcome.CANDIDATO


def assess(note: NoteRecord, cfg: StudyConfig | None = None) -> PatientResult:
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
    cfg = cfg or default_config()
    note = replace(note, texto=_masked_text(note.texto))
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
        note.nota_id,
        note.paciente_id,
        note.medico_id,
        _decide(fields),
        fields,
        study_code=cfg.study_code,
    )
