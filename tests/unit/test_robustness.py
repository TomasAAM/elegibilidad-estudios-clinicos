"""Standalone, synthetic wording and report-integrity tests."""

import unittest
from collections import Counter
from dataclasses import replace
from unittest.mock import patch

from eligibility.models import NoteRecord, Outcome, Status
from eligibility.patterns import EVIDENCE_PATTERNS
from eligibility.privacy import local_report
from eligibility.rules import assess, baseline
from scripts.evaluate import _metrics

_BASE = (
    "Paciente hombre de 58 años. Diabetes mellitus tipo 2 diagnosticada en marzo "
    "de 2020. HbA1c 8,4 %. VFG estimada 72 mL/min. No usa insulina. "
    "No participa en otros estudios clínicos."
)


def _case(old: str, new: str) -> NoteRecord:
    return NoteRecord("local", "PAC-001", "7", "1", "staff", _BASE.replace(old, new))


class _RobustnessTests(unittest.TestCase):
    def test_protocol_variants(self) -> None:
        for old, new in (
            ("Paciente hombre de 58 años", "Paciente de 58 años"),
            ("HbA1c 8,4 %", "hemoglobina glicosilada 8,4"),
            ("HbA1c 8,4 %", "HbA1c 8.4%. HbA1c 8,4 %"),
            ("No usa insulina", "Sin insulina glargina"),
        ):
            with self.subTest(variant=new):
                note = _case(old, new)
                result = assess(note)
                self.assertEqual(result.outcome, Outcome.CANDIDATO)
                report = local_report(note, result)
                quotes = [f["quote"] for f in report["findings"].values()]
                self.assertTrue(any(q in quotes for q in new.split(". ")))

    def test_medication_context(self) -> None:
        for phrase, expected in (
            ("Usa insulina", Outcome.NO_CANDIDATO),
            ("No usa insulina glargina", Outcome.CANDIDATO),
            ("Suspendió insulina glargina en 2022", Outcome.REVISAR),
            ("Insulina NPH suspendida", Outcome.REVISAR),
            ("Antes no usa insulina. Actualmente usa insulina", Outcome.NO_CANDIDATO),
            ("Su madre no usa insulina. Usa insulina rápida", Outcome.NO_CANDIDATO),
            ("Su padre usa insulina", Outcome.REVISAR),
            ("No usa insulina. Usa insulina NPH", Outcome.REVISAR),
            ("Considerar insulina glargina", Outcome.REVISAR),
            ("¿Usa insulina?", Outcome.REVISAR),
            ("No usa actualmente insulina NPH", Outcome.REVISAR),
            ("Antes no usa insulina, ahora usa insulina", Outcome.NO_CANDIDATO),
        ):
            with self.subTest(phrase=phrase):
                note = _case("No usa insulina", phrase)
                result = assess(note)
                self.assertEqual(result.outcome, expected)
                notice = local_report(note, result)["notice"]
                if expected != Outcome.CANDIDATO:
                    self.assertIn("current insulin use", notice)
                self.assertLessEqual(len(notice.split()), 60)

    def test_denial_of_one_trial_is_incomplete(self) -> None:
        note = _case(
            "No participa en otros estudios clínicos",
            "No participa actualmente en el estudio",
        )
        result = assess(note)
        self.assertEqual(result.findings["otro_estudio"].status, Status.SIN_INFO)
        self.assertIn(
            "recent study participation", local_report(note, result)["notice"]
        )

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
            self.assertIsNone(assess(note).findings["insulina"].quote)
            # Simulate failure of both upstream controls to isolate the report filter.
            with patch("eligibility.rules._masked_text", return_value=note.texto):
                result = assess(note)
            self.assertIn("+569", result.findings["insulina"].quote)
            with self.assertRaisesRegex(
                ValueError, "^Local output blocked by privacy checks[.]$"
            ):
                local_report(note, result)

    def test_unresolved_insulin_prevents_clearance(self) -> None:
        for phrase in (
            "No usa insulina. Actualmente se administra insulina lispro",
            "No usa insulina. Actualmente recibe tratamiento con insulina lispro",
            "Insulina lispro en tratamiento. Sin insulina",
            "Sin insulina, tratamiento con INSULINA lispro",
        ):
            with self.subTest(phrase=phrase):
                note = _case("No usa insulina", phrase)
                result = assess(note)
                self.assertEqual(result.outcome, Outcome.REVISAR)
                report = local_report(note, result)
                field = report["findings"]["insulina"]
                self.assertEqual(field["status"], Status.SIN_INFO.value)
                self.assertIsNone(field["quote"])
                self.assertIn("current insulin use", report["notice"])

    def test_unresolved_insulin_respects_context(self) -> None:
        for phrase, expected in (
            ("Su madre recibe insulina lispro. Sin insulina", Outcome.CANDIDATO),
            ("Suspendió insulina lispro. No usa insulina", Outcome.CANDIDATO),
            ("Usa insulina NPH. Además insulina lispro", Outcome.NO_CANDIDATO),
        ):
            with self.subTest(phrase=phrase):
                note = _case("No usa insulina", phrase)
                self.assertEqual(assess(note).outcome, expected)

    def test_review_only_metrics(self) -> None:
        scores = _metrics(Counter({("candidato", "revisar"): 2}))
        self.assertEqual(scores["candidate recall"], "0/2 (0.0%)")
        self.assertEqual(scores["candidate precision"], "undefined")
        self.assertEqual(scores["candidates sent to review"], 2)
        self.assertEqual(scores["candidates rejected"], 0)
