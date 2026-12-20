"""Synthetic checks for model invariants and demo output."""

import io
import unittest
from contextlib import redirect_stdout
from dataclasses import replace

from eligibility.config import load_config
from eligibility.models import Finding, NoteRecord, Status
from eligibility.rules import assess
from scripts.demo import _main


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
        cfg = replace(load_config(), male_sex_code="M", female_sex_code="F")
        text = "Paciente mujer de 45 años. Test de embarazo negativo."
        for code, expected in (
            ("M", Status.NO_APLICA),
            ("F", Status.NO_CUMPLE),
            ("2", Status.SIN_INFO),
        ):
            note = NoteRecord("", "", "", code, "", text)
            self.assertEqual(assess(note, cfg).findings["embarazo"].status, expected)

    def test_synthetic_demo(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            _main()
        text = output.getvalue()
        self.assertEqual(text.count("PAC-"), 3)
        for phrase in (
            "Potential EST-01 candidate",
            "criteria not met",
            "Verify renal function",
            "Usa insulina NPH",
        ):
            self.assertIn(phrase, text)
