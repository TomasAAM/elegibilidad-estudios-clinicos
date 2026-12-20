"""Local-only output boundary for EST-01. No model transport is available."""

import re

from .models import (
    ALL_CRITERIA,
    EXCLUSION_CRITERIA,
    STUDY_CODE_PATTERN,
    Finding,
    NoteRecord,
    Outcome,
    PatientResult,
    Status,
)
from .rules import _decide, _disqualifies

# This closed vocabulary is independent of extraction and never accepts free text.
_MONTH = (
    r"(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|"
    r"septiembre|octubre|noviembre|diciembre)"
)
_ALLOWED = {
    "edad": r"paciente (?:hombre |mujer )?de [0-9]{1,3} años",
    "diagnostico": (
        r"(?:diabetes mellitus tipo [12]|dm tipo 2|dm2|e11)"
        rf"(?:(?: desde| diagnosticada en) {_MONTH} de [0-9]{{4}})?"
    ),
    "hba1c": (
        r"(?:hemoglobina glicosilada|hba1c) [0-9]{1,2}(?:[.,][0-9]{1,2})?(?: ?%)?"
    ),
    "embarazo": r"test de embarazo negativo|embarazo de [0-9]{1,2} semanas",
    "renal": r"vfg estimada [0-9]{1,3} ml/min",
    "insulina": (
        r"(?:(?:no )?(?:usa|recibe|utiliza)|sin) insulina(?: (?:glargina|nph|rápida))?"
        r"|insulina (?:glargina|nph|rápida)"
    ),
    "otro_estudio": (
        r"no participa en otros estudios clínicos|participa actualmente en el estudio|"
        r"(?:terminó|finalizó) su participación en (?:un|otro) estudio(?: clínico)? "
        r"hace (?:un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|"
        r"doce|[0-9]{1,3}) mes(?:es)?|"
        rf"participó en un estudio que terminó en {_MONTH} de [0-9]{{4}}"
    ),
}
_NAMES = {
    "edad": "age",
    "diagnostico": "diabetes type and duration",
    "hba1c": "HbA1c",
    "embarazo": "pregnancy status",
    "renal": "renal function",
    "insulina": "current insulin use",
    "otro_estudio": "recent study participation",
}
_BLOCKED = "Local output blocked by privacy checks."


def _evidence(note: NoteRecord, key: str, finding: Finding) -> dict[str, str | None]:
    if type(finding.status) is not Status:
        raise ValueError(_BLOCKED)
    quote = finding.quote
    if quote is not None:
        if (
            type(quote) is not str
            or not re.fullmatch(_ALLOWED[key], quote, re.IGNORECASE)
            or quote not in note.texto
        ):
            raise ValueError(_BLOCKED)
    elif finding.status not in (Status.SIN_INFO, Status.NO_APLICA):
        raise ValueError(_BLOCKED)
    evidence = {"status": finding.status.value, "quote": quote}
    if key == "diagnostico":
        expected = "E11" if quote and "tipo 1" not in quote.casefold() else None
        if finding.icd10 != expected:
            raise ValueError(_BLOCKED)
        evidence["icd10"] = expected
    return evidence


def _notice(code: str, outcome: Outcome, fields: dict[str, Finding]) -> str:
    headline = {
        Outcome.CANDIDATO: f"Potential {code} candidate. Confirm eligibility.",
        Outcome.REVISAR: f"{code} review required.",
        Outcome.NO_CANDIDATO: f"{code} criteria not met.",
    }
    groups: dict[str, list[str]] = {
        label: []
        for label in ("Met", "Exclusions absent", "Disqualifying", "Verify", "N/A")
    }
    for key in ALL_CRITERIA:
        finding = fields[key]
        if finding.status == Status.SIN_INFO:
            label = "Verify"
        elif finding.status == Status.NO_APLICA:
            label = "N/A"
        elif _disqualifies(key, finding):
            label = "Disqualifying"
        elif key in EXCLUSION_CRITERIA:
            label = "Exclusions absent"
        else:
            label = "Met"
        groups[label].append(_NAMES[key])
    parts = [headline[outcome]]
    for label, names in groups.items():
        if names:
            prefix = "Verify " if label == "Verify" else f"{label}: "
            parts.append(prefix + ", ".join(names) + ".")
    return " ".join(parts)


def local_report(note: NoteRecord, result: PatientResult) -> dict[str, object]:
    """Build a physician report locally from verified fields only.

    Parameters
    ----------
    note : NoteRecord
        Original record retained locally for exact quotation checks.
    result : PatientResult
        Rule-based assessment for the same record.

    Returns
    -------
    dict[str, object]
        Local report containing a coded notice and bounded clinical evidence.
        This report remains sensitive and must never be sent to a model.

    Examples
    --------
    >>> report = local_report(note, result)  # doctest: +SKIP
    """
    if (
        type(result.study_code) is not str
        or not re.fullmatch(STUDY_CODE_PATTERN, result.study_code)
        or type(note.paciente_id) is not str
        or not re.fullmatch(r"PAC-[0-9]{3}", note.paciente_id)
        or (note.nota_id, note.paciente_id, note.medico_id)
        != (result.nota_id, result.paciente_id, result.medico_id)
        or type(result.outcome) is not Outcome
        or set(result.findings) != set(ALL_CRITERIA)
    ):
        raise ValueError(_BLOCKED)
    fields = dict(result.findings)
    if (
        any(
            type(f) is not Finding or (f.status == Status.NO_APLICA and k != "embarazo")
            for k, f in fields.items()
        )
        or _decide(fields) != result.outcome
    ):
        raise ValueError(_BLOCKED)
    evidence = {key: _evidence(note, key, fields[key]) for key in ALL_CRITERIA}
    return {
        "notice": f"{note.paciente_id} — {_notice(result.study_code, result.outcome, fields)}",
        "outcome": result.outcome.value,
        "findings": evidence,
    }
