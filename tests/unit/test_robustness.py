"""Standalone, synthetic wording and report-integrity tests."""

import unittest
from dataclasses import replace
from unittest.mock import patch

from eligibility.models import NoteRecord, Outcome
from eligibility.patterns import EVIDENCE_PATTERNS
from eligibility.privacy import local_report
from eligibility.rules import assess, baseline

_BASE = (
    "Paciente hombre de 58 años. Diabetes mellitus tipo 2 diagnosticada en marzo "
    "de 2020. HbA1c 8,4 %. VFG estimada 72 mL/min. No usa insulina. "
    "No participa en otros estudios clínicos."
)


def _case(old: str, new: str) -> NoteRecord:
    return NoteRecord("local", "PAC-001", "7", "1", "staff", _BASE.replace(old, new))


class _RobustnessTests(unittest.TestCase):
    def test_changed_outcome_blocked(self) -> None:
        note = _case("No usa insulina", "Insulina NPH")
        self.assertEqual(baseline(note), Outcome.CANDIDATO)
        result = assess(note)
        self.assertEqual(result.outcome, Outcome.NO_CANDIDATO)
        with self.assertRaises(ValueError):
            local_report(note, replace(result, outcome=Outcome.CANDIDATO))

    def test_extraction_cannot_expand_output(self) -> None:
        note = _case("No usa insulina", "Usa insulina +56900000000")
        with patch.dict(EVIDENCE_PATTERNS, {"insulina": r"Usa insulina \+[0-9]+"}):
            result = assess(note)
            self.assertIn("+569", result.findings["insulina"].quote)
            with self.assertRaisesRegex(
                ValueError, "^Local output blocked by privacy checks[.]$"
            ):
                local_report(note, result)
