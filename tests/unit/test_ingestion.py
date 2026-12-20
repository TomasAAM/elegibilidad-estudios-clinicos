"""Check study input handling using synthetic files only."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from eligibility.ingestion import read_rows


class _InputTests(unittest.TestCase):
    def test_bom_and_quoted_fields(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "notas_clinicas.csv"
            path.write_text('texto\n"one, two"\n', encoding="utf-8-sig")
            with patch("eligibility.ingestion.DATA_DIR", path.parent):
                self.assertEqual(read_rows(path.name), [{"texto": "one, two"}])

    def test_reject_unexpected_input(self) -> None:
        with self.assertRaises(ValueError):
            read_rows("../etiquetas.csv")
