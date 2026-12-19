"""Synthetic checks for model invariants."""

import unittest
from dataclasses import replace

from eligibility.models import Finding, NoteRecord, Status, StudyConfig
from eligibility.rules import assess


class _SubmissionTests(unittest.TestCase):
    def test_snapshot_is_read_only(self) -> None:
        result = assess(NoteRecord("", "", "", "", "", ""))
        original = dict(result.findings)
        snapshot = replace(result, findings=original)
        original.clear()
        self.assertEqual(snapshot.findings, result.findings)
        with self.assertRaises(TypeError):
            snapshot.findings["edad"] = Finding(Status.CUMPLE)

    def test_configurable_codes(self) -> None:
        cfg = StudyConfig(male_sex_code="M", female_sex_code="F")
        text = "Paciente mujer de 45 años. Test de embarazo negativo."
        for code, expected in (
            ("M", Status.NO_APLICA),
            ("F", Status.NO_CUMPLE),
            ("2", Status.SIN_INFO),
        ):
            note = NoteRecord("", "", "", code, "", text)
            self.assertEqual(assess(note, cfg).findings["embarazo"].status, expected)
