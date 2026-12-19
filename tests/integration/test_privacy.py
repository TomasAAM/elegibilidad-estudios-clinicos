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
    Source,
    Status,
)
from eligibility.patterns import EVIDENCE_PATTERNS
from eligibility.privacy import local_report


class _PrivacyTests(unittest.TestCase):
    def test_local_package(self) -> None:
        path = DATA_DIR / "notas_clinicas.csv"
        if not path.exists():
            self.skipTest("Local package unavailable")
        total = contacts = 0
        coverage = dict.fromkeys(ALL_CRITERIA, 0)
        for row in read_rows(path.name):
            note = NoteRecord(**row)
            total += 1
            contacts += "contacto" in note.texto.lower()
            findings = {
                key: Finding(Status.SIN_INFO, None, Source.RULE, detail=note.texto)
                for key in ALL_CRITERIA
            }
            result = PatientResult(
                note.nota_id,
                note.paciente_id,
                note.medico_id,
                Outcome.REVISAR,
                findings,
                notice=note.texto,
            )
            report = local_report(note, result)
            output = json.dumps(report, ensure_ascii=False)
            self.assertTrue(note.texto not in output)
            items = report["findings"].values()
            self.assertTrue(all(v["quote"] is None for v in items))
            for key, pattern in EVIDENCE_PATTERNS.items():
                match = re.search(pattern, note.texto, re.IGNORECASE)
                if match:
                    coverage[key] += 1
                    finding = Finding(Status.CUMPLE, match[0], Source.RULE)
                    trial = replace(result, findings={**findings, key: finding})
                    checked = local_report(note, trial)
                    quote = checked["findings"][key]["quote"]
                    self.assertTrue(quote in note.texto)
            findings["edad"] = Finding(Status.CUMPLE, note.texto, Source.RULE)
            with self.assertRaises(ValueError):
                local_report(note, result)
        self.assertEqual((total, contacts), (60, 10))
        self.assertEqual(list(coverage.values()), [60, 60, 58, 15, 58, 58, 58])
