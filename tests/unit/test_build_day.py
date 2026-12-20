"""Synthetic checks for diagnosis coding, temporal rules and local measurement."""

import unittest
from dataclasses import replace

from eligibility.models import NoteRecord, Outcome, Status
from eligibility.privacy import local_report
from eligibility.rules import assess


def _note(text: str) -> NoteRecord:
    return NoteRecord("test", "PAC-001", "7", "1", "demo", text)


class _BuildDayTests(unittest.TestCase):
    def test_diagnosis_code_and_duration(self) -> None:
        for description, status in (
            ("DM2", Status.SIN_INFO),
            ("DM tipo 2 desde marzo de 2020", Status.CUMPLE),
            ("E11 diagnosticada en noviembre de 2026", Status.NO_CUMPLE),
            ("DM2 (E11). Diabetes mellitus tipo 2 desde marzo de 2020", Status.CUMPLE),
            ("DM2 desde diciembre de 2025", Status.SIN_INFO),
        ):
            with self.subTest(description=description):
                note = _note(description)
                result = assess(note)
                diagnosis = result.findings["diagnostico"]
                self.assertEqual(diagnosis.status, status)
                self.assertEqual(diagnosis.icd10, "E11")
                report = local_report(note, result)["findings"]["diagnostico"]
                self.assertEqual(report["icd10"], "E11")
                self.assertIn(report["quote"], description)

    def test_no_unsubstantiated_code(self) -> None:
        for text in (
            "No tiene DM2",
            "Sin DM2",
            "Niega DM tipo 2",
            "Madre con DM2",
            "¿E11?",
            "Sospecha de DM2",
            "Diabetes mellitus tipo 1",
            "E110",
            "Diabetes mellitus tipo 1. DM2.",
            "Sin antecedentes de DM2",
            "DM2 descartada",
        ):
            with self.subTest(text=text):
                note = _note(text)
                report = local_report(note, assess(note))
                self.assertIsNone(report["findings"]["diagnostico"]["icd10"])

    def test_untrusted_code_blocked(self) -> None:
        note = _note("DM2")
        result = assess(note)
        fields = dict(result.findings)
        fields["diagnostico"] = replace(fields["diagnostico"], icd10="unverified")
        with self.assertRaises(ValueError):
            local_report(note, replace(result, findings=fields))
