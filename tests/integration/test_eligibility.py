"""Check eligibility against the local study package."""

import json
import re
import unittest
from unittest.mock import patch

from eligibility.ingestion import DATA_DIR, read_rows
from eligibility.models import ALL_CRITERIA, NoteRecord
from eligibility.privacy import local_report
from eligibility.redaction import _masked_text
from eligibility.rules import assess


class _EligibilityTests(unittest.TestCase):
    def test_acceptance(self) -> None:
        files = ("notas_clinicas.csv", "etiquetas.csv", "ejemplos_aceptacion.json")
        if not all((DATA_DIR / name).exists() for name in files):
            self.skipTest("Local package unavailable")
        examples = json.loads((DATA_DIR / files[2]).read_text(encoding="utf-8-sig"))
        notes = [NoteRecord(**row) for row in read_rows(files[0])]
        labels = read_rows(files[1])
        self.assertEqual((len(notes), len(labels)), (60, 30))
        reports = {}
        contacts = 0
        with patch("socket.socket") as network:
            for note in notes:
                report = local_report(note, assess(note))
                reports[note.nota_id] = report
                notice = report["notice"]
                self.assertTrue(notice.startswith(note.paciente_id + " "))
                self.assertLessEqual(len(notice.split()), 60)
                contacts += "contacto" in note.texto.casefold()
                masked = _masked_text(note.texto)
                self.assertFalse(
                    bool(
                        re.search(
                            r"contacto|@|\+56|(?:\d[ .-]?){7,8}-[0-9kK]|(?:\d[ -]?){9}",
                            masked,
                            re.I,
                        )
                    )
                )
                output = json.dumps(report, ensure_ascii=False)
                self.assertFalse(
                    bool(
                        re.search(
                            r"@|\+56|(?:\d[ .-]?){7,8}-[0-9kK]|(?:\d[ -]?){9}", output
                        )
                    )
                )
                for field in report["findings"].values():
                    quote = field["quote"]
                    self.assertTrue(quote is None or quote in note.texto)
            network.assert_not_called()
        self.assertEqual(contacts, 10)
        self.assertEqual(len(reports), 60)
        for row in labels:
            report = reports[row["nota_id"]]
            self.assertTrue(report["outcome"] == row["resultado"])
            for key in ALL_CRITERIA:
                self.assertTrue(report["findings"][key]["status"] == row[key])
        for key in ("CA4", "CA5"):
            example = examples[key]
            report = reports[example["nota_id"]]
            for name, value in example["esperado"].items():
                if name == "resultado":
                    self.assertTrue(report["outcome"] == value)
                else:
                    self.assertTrue(report["findings"][name]["status"] == value)
