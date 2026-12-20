"""Check privacy against the local study package."""

import json
import re
import unittest
from dataclasses import replace

from eligibility.ingestion import DATA_DIR, read_rows
from eligibility.models import (
    ALL_CRITERIA,
    Finding,
    NoteRecord,
    Outcome,
    PatientResult,
    Status,
)
from eligibility.rules import assess
from eligibility.privacy import local_report


class _PrivacyTests(unittest.TestCase):
    def test_local_package(self) -> None:
        path = DATA_DIR / "notas_clinicas.csv"
        if not path.exists():
            self.skipTest("Local package unavailable")
        total = contacts = 0
        for row in read_rows(path.name):
            note = NoteRecord(**row)
            total += 1
            contacts += "contacto" in note.texto.lower()
            findings = {
                key: Finding(Status.SIN_INFO, None, detail=note.texto)
                for key in ALL_CRITERIA
            }
            result = PatientResult(
                note.nota_id,
                note.paciente_id,
                note.medico_id,
                Outcome.REVISAR,
                findings,
                study_code="EST-01",
                notice=note.texto,
            )
            report = local_report(note, result)
            output = json.dumps(report, ensure_ascii=False)
            self.assertTrue(note.texto not in output)
            items = report["findings"].values()
            self.assertTrue(all(v["quote"] is None for v in items))
            checked = local_report(note, assess(note))
            rendered = json.dumps(checked, ensure_ascii=False)
            for contact in re.findall(
                r"[^\s@]+@[^\s@]+|\+56[0-9 ]+|\b[0-9]{1,2}\.\d{3}\.\d{3}-[\dkK]",
                note.texto,
            ):
                self.assertTrue(contact.rstrip(".") not in rendered)
            findings["edad"] = Finding(Status.CUMPLE, note.texto)
            with self.assertRaises(ValueError):
                local_report(note, replace(result, findings=findings))
        self.assertEqual((total, contacts), (60, 10))
