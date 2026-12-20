"""Check TOML validation, variant selection and reporting isolation."""

import io
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from eligibility.config import DEFAULT_STUDY, STANDARDS, cli_config, load_config
from eligibility.models import NoteRecord, Outcome
from eligibility.privacy import local_report
from eligibility.rules import assess, baseline
from scripts.demo import _main


class _ConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "variant.toml"
        self.template = DEFAULT_STUDY.read_text(encoding="utf8")

    def test_native_date_and_standards(self) -> None:
        cfg = load_config()
        self.assertEqual(cfg.reference_date, date(2026, 12, 16))
        self.assertEqual(cfg.medical_record_code, "7")
        self.assertEqual((cfg.male_sex_code, cfg.female_sex_code), ("1", "2"))

    def test_variant_applies_to_both_methods_and_notice(self) -> None:
        text = self.template.replace("EST-01", "EST-02").replace(
            "minimum = 40", "minimum = 60"
        )
        self.path.write_text(text, encoding="utf8")
        with patch("sys.argv", ["demo", "--study", str(self.path)]):
            cfg = cli_config()
        note = NoteRecord("demo", "PAC-001", "7", "1", "test", "Paciente de 58 años.")
        self.assertEqual(assess(note).outcome, Outcome.REVISAR)
        self.assertEqual(baseline(note, cfg), Outcome.NO_CANDIDATO)
        self.assertEqual(assess(note, cfg).outcome, Outcome.NO_CANDIDATO)
        output = io.StringIO()
        with redirect_stdout(output):
            _main(cfg)
        self.assertIn("EST-02 criteria not met", output.getvalue())
        self.assertNotIn("EST-01", output.getvalue())

    def test_invalid_study_rejected(self) -> None:
        for original, replacement in (
            ("E11", "E10"),
            ("EST-01", "name@example.invalid"),
            ("2026-12-16", '"2026-12-16"'),
            ("minimum = 40", "minimum = 80"),
            ("maximum = 10.0", "maximum = 5.0"),
            ("minimum_years = 1", "minimum_years = true"),
            ("lookback_months = 6", "lookback_months = 0"),
            ("egfr_threshold = 30.0", "egfr_threshold = nan"),
            ("maximum_age = 50", ""),
            ("maximum_age = 50", "extra = 2"),
            ("[study]", "[unsupported]"),
        ):
            with self.subTest(setting=original):
                self.path.write_text(
                    self.template.replace(original, replacement), encoding="utf8"
                )
                with self.assertRaises(ValueError):
                    load_config(self.path)

    def test_duplicate_sex_codes_rejected(self) -> None:
        text = STANDARDS.read_text(encoding="utf8").replace('"2"', '"1"')
        self.path.write_text(text, encoding="utf8")
        with self.assertRaises(ValueError):
            load_config(standards=self.path)

    def test_notice_rechecks_code(self) -> None:
        note = NoteRecord("demo", "PAC-001", "7", "1", "test", "")
        with self.assertRaises(ValueError):
            local_report(note, replace(assess(note), study_code="name@example.invalid"))
