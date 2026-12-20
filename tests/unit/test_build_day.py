"""Synthetic checks for diagnosis coding, temporal rules and local measurement."""

import io
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from unittest.mock import patch

from eligibility.config import load_config
from eligibility.models import NoteRecord, Outcome, Status
from eligibility.privacy import local_report
from eligibility.rules import assess
from scripts.benchmark import _measure
from scripts.defense import _CASES, _main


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

    def test_recent_trial_overrides_present_denial(self) -> None:
        denial = "No participa en otros estudios clínicos."
        recent = "Finalizó su participación en otro estudio hace dos meses."
        for text in (denial + " " + recent, recent + " " + denial):
            note = _note(text)
            result = assess(note)
            self.assertEqual(result.outcome, Outcome.NO_CANDIDATO)
            finding = local_report(note, result)["findings"]["otro_estudio"]
            self.assertEqual(finding["quote"], recent.rstrip("."))

    def test_relative_trial_dates(self) -> None:
        for elapsed, expected in (
            ("un mes", Status.CUMPLE),
            ("5 meses", Status.CUMPLE),
            ("seis meses", Status.SIN_INFO),
            ("7 meses", Status.NO_CUMPLE),
            ("varios meses", Status.SIN_INFO),
        ):
            with self.subTest(elapsed=elapsed):
                note = _note(
                    "No participa en otros estudios clínicos. "
                    "Terminó su participación en un estudio clínico hace " + elapsed
                )
                result = assess(note)
                self.assertEqual(result.findings["otro_estudio"].status, expected)
                local_report(note, result)

    def test_threshold_changes_do_not_change_defaults(self) -> None:
        note = _note(_CASES[1][0])
        self.assertEqual(assess(note).outcome, Outcome.NO_CANDIDATO)
        custom = replace(load_config(), other_study_months=1)
        self.assertEqual(assess(note, custom).outcome, Outcome.CANDIDATO)
        self.assertEqual(assess(note).outcome, Outcome.NO_CANDIDATO)

    def test_defense_demo(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            _main()
        self.assertIn(
            "Expected: no_candidato | Observed: no_candidato", output.getvalue()
        )
        self.assertIn("Expected: candidato | Observed:", output.getvalue())

    def test_benchmark_excludes_warmup(self) -> None:
        with patch(
            "scripts.benchmark.perf_counter_ns",
            side_effect=[0, 0, 1000000, 1000000, 4000000, 4000000],
        ):
            stats = _measure([_note("DM2")], rounds=2)
        self.assertEqual(stats["mean ms/note"], 2)
        self.assertEqual(stats["median ms/note"], 2)
        self.assertEqual(stats["p95 ms/note"], 3)
        self.assertEqual(stats["mean ms/batch"], 2)
        self.assertEqual(stats["notes/second"], 500)
        with self.assertRaises(ValueError):
            _measure([])
