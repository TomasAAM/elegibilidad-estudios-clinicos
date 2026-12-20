"""Local physician action history for the single-user prototype."""

import csv
from datetime import datetime, timezone
from pathlib import Path

from .models import NoteRecord, PatientResult
from .privacy import local_report

_HISTORY = Path(__file__).resolve().parents[2] / "data/processed/reviews.csv"
_ACTIONS = ("viewed", "accepted_for_evaluation", "dismissed")


def record_action(note: NoteRecord, result: PatientResult, action: str) -> None:
    """Append a physician action after validating the associated report.

    Parameters
    ----------
    note : NoteRecord
        Original local record.
    result : PatientResult
        Assessment displayed to the physician.
    action : str
        One of viewed, accepted_for_evaluation or dismissed.

    Returns
    -------
    None
        The local history contains UTC time, study, patient code and action.

    Examples
    --------
    >>> record_action(note, result, "viewed")  # doctest: +SKIP
    """
    if type(action) is not str or action not in _ACTIONS:
        raise ValueError("Unknown physician action.")
    local_report(note, result)
    _HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with _HISTORY.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        if stream.tell() == 0:
            writer.writerow(("utc", "study", "patient", "action"))
        writer.writerow(
            (
                datetime.now(timezone.utc).isoformat(),
                result.study_code,
                note.paciente_id,
                action,
            )
        )
