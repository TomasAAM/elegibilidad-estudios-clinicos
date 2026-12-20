"""Synthetic checks for alerts, input masking and local physician actions."""

import csv
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from eligibility.models import NoteRecord, Outcome
from eligibility.privacy import local_report
from eligibility.redaction import _masked_text
from eligibility.review import record_action
from eligibility.rules import assess, baseline
from scripts.demo import _BASE, _CASES


class _ReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.note = NoteRecord(
            "synthetic", "PAC-000", "7", "1", "doctor", _BASE + _CASES[0]
        )

    def test_notice_groups(self) -> None:
        for suffix, expected in zip(
            _CASES,
            (
                "renal function, current insulin use",
                "Disqualifying: current insulin use",
                "Verify renal function",
            ),
            strict=True,
        ):
            note = replace(self.note, texto=_BASE + suffix)
            notice = local_report(note, assess(note))["notice"]
            self.assertIn("Met: age, diabetes type and duration, HbA1c", notice)
            self.assertIn("Exclusions absent:", notice)
            self.assertIn("N/A: pregnancy status", notice)
            self.assertIn(expected, notice)
            self.assertLessEqual(len(notice.split()), 60)

    def test_mask_before_both_methods(self) -> None:
        contact = (
            "Contacto: Example Person, HbA1c 12, usa insulina, example@example.invalid."
        )
        text = contact + " " + self.note.texto
        self.assertEqual(_masked_text(text), ";. " + self.note.texto)
        self.assertEqual(
            _masked_text("12.345.678-K +56 9 0000 0000 a@b.invalid"), "; ; ;"
        )
        note = replace(self.note, texto=text)
        self.assertEqual(assess(note).outcome, Outcome.CANDIDATO)
        self.assertEqual(baseline(note), Outcome.CANDIDATO)

    def test_minimal_history(self) -> None:
        result = assess(self.note)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "private/reviews.csv"
            with patch("eligibility.review._HISTORY", path):
                with self.assertRaises(ValueError):
                    record_action(self.note, result, self.note.texto)
                with self.assertRaises(ValueError):
                    record_action(
                        replace(self.note, paciente_id="PAC-999"), result, "viewed"
                    )
                self.assertFalse(path.exists())
                for action in ("viewed", "accepted_for_evaluation", "dismissed"):
                    record_action(self.note, result, action)
            with path.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.reader(stream))
            self.assertEqual(rows[0], ["utc", "study", "patient", "action"])
            self.assertEqual(
                [row[1:] for row in rows[1:]],
                [
                    ["EST-01", "PAC-000", action]
                    for action in ("viewed", "accepted_for_evaluation", "dismissed")
                ],
            )
