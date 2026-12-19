"""Local-only output boundary for EST-01. No model transport is available."""

import re

from .models import (
    ALL_CRITERIA,
    Finding,
    NoteRecord,
    Outcome,
    PatientResult,
    Source,
    Status,
)
from .patterns import EVIDENCE_PATTERNS

_NOTICE = {
    Outcome.CANDIDATO: "Potential EST-01 candidate. Confirm eligibility.",
    Outcome.NO_CANDIDATO: "Does not meet EST-01 criteria.",
    Outcome.REVISAR: "Review required. Confirm missing or ambiguous EST-01 evidence.",
}
_BLOCKED = "Local output blocked by privacy checks."


def _evidence(note: NoteRecord, key: str, finding: Finding) -> dict[str, str | None]:
    if type(finding.status) is not Status or finding.source is not Source.RULE:
        raise ValueError(_BLOCKED)
    quote = finding.quote
    if quote is not None:
        if (
            type(quote) is not str
            or not re.fullmatch(EVIDENCE_PATTERNS[key], quote, re.IGNORECASE)
            or quote not in note.texto
        ):
            raise ValueError(_BLOCKED)
    elif finding.status not in (Status.SIN_INFO, Status.NO_APLICA):
        raise ValueError(_BLOCKED)
    return {"status": finding.status.value, "quote": quote}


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
        type(note.paciente_id) is not str
        or not re.fullmatch(r"PAC-[0-9]{3}", note.paciente_id)
        or (note.nota_id, note.paciente_id, note.medico_id)
        != (result.nota_id, result.paciente_id, result.medico_id)
        or type(result.outcome) is not Outcome
        or result.llm_calls != 0
        or set(result.findings) != set(ALL_CRITERIA)
    ):
        raise ValueError(_BLOCKED)
    evidence = {key: _evidence(note, key, result.findings[key]) for key in ALL_CRITERIA}
    return {
        "notice": f"{note.paciente_id} — {_NOTICE[result.outcome]}",
        "outcome": result.outcome.value,
        "findings": evidence,
    }
