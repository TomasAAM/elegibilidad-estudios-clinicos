"""Synthetic boundary tests."""

import json
import unittest

from eligibility.models import NoteRecord, Outcome, Status
from eligibility.privacy import local_report
from eligibility.rules import assess


def _note(text: str, sex: str = "1") -> NoteRecord:
    return NoteRecord("internal", "PAC-001", "7", sex, "doctor", text)


class _RuleTests(unittest.TestCase):
    def test_numeric_limits(self) -> None:
        for age in (39, 40, 75, 76):
            result = assess(_note(f"Paciente hombre de {age} años"))
            self.assertEqual(
                result.findings["edad"].status == Status.CUMPLE, age in (40, 75)
            )
        for value in ("7,4", "7,5", "10.0", "10.1"):
            result = assess(_note(f"HbA1c {value} %"))
            self.assertEqual(
                result.findings["hba1c"].status == Status.CUMPLE,
                value in ("7,5", "10.0"),
            )
        for value in (29, 30):
            result = assess(_note(f"VFG estimada {value} mL/min"))
            self.assertEqual(
                result.findings["renal"].status == Status.CUMPLE, value == 29
            )

    def test_dates(self) -> None:
        dates = (
            ("noviembre de 2025", "mayo de 2026", Status.CUMPLE, Status.NO_CUMPLE),
            ("diciembre de 2025", "junio de 2026", Status.SIN_INFO, Status.SIN_INFO),
            ("enero de 2026", "julio de 2026", Status.NO_CUMPLE, Status.CUMPLE),
        )
        for diagnosis, trial, first, second in dates:
            text = (
                f"Diabetes mellitus tipo 2 diagnosticada en {diagnosis}. "
                f"Participó en un estudio que terminó en {trial}."
            )
            fields = assess(_note(text)).findings
            self.assertEqual(fields["diagnostico"].status, first)
            self.assertEqual(fields["otro_estudio"].status, second)

    def test_priority_and_applicability(self) -> None:
        self.assertEqual(assess(_note("")).outcome, Outcome.REVISAR)
        self.assertEqual(assess(_note("Insulina NPH")).outcome, Outcome.NO_CANDIDATO)
        for age, status in ((50, Status.SIN_INFO), (51, Status.NO_APLICA)):
            fields = assess(_note(f"Paciente mujer de {age} años", "2")).findings
            self.assertEqual(fields["embarazo"].status, status)
        note = _note("HbA1c 8,0 %. HbA1c 11,0 %.")
        self.assertEqual(assess(note).findings["hba1c"].status, Status.SIN_INFO)

    def test_synthetic_privacy(self) -> None:
        note = _note(
            "Paciente hombre de 45 años. HbA1c 8,0 %. "
            "Example Person, +56 9 0000 0000, name@example.invalid, "
            "00.000.000-K."
        )
        output = json.dumps(local_report(note, assess(note)))
        for token in ("Example", "+56", "@", "0000", "000-K"):
            self.assertNotIn(token, output)
