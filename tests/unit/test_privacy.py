"""Synthetic regression checks for local-only reporting."""

import json
import unittest
from dataclasses import replace
from unittest.mock import patch

from eligibility.models import (
    ALL_CRITERIA,
    Finding,
    NoteRecord,
    Outcome,
    PatientResult,
    Source,
    Status,
)
from eligibility.privacy import local_report

_PRIVATE = "Example Person, example@example.invalid, +56 9 0000 0000, 00.000.000-K"
_QUOTE = "HbA1c 8,4 %"


class _PrivacyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.note = NoteRecord(
            "internal", "PAC-001", "7", "1", "doctor", _QUOTE + ". " + _PRIVATE
        )
        findings = {
            key: Finding(Status.SIN_INFO, None, Source.RULE, detail=_PRIVATE)
            for key in ALL_CRITERIA
        }
        findings["hba1c"] = Finding(Status.CUMPLE, _QUOTE, Source.RULE, value=_PRIVATE)
        self.result = PatientResult(
            "internal", "PAC-001", "doctor", Outcome.REVISAR, findings, notice=_PRIVATE
        )

    def test_local_projection(self) -> None:
        with patch("socket.socket") as network:
            report = local_report(self.note, self.result)
            network.assert_not_called()
        self.assertLessEqual(len(report["notice"].split()), 60)
        self.assertIn("PAC-001", report["notice"])
        self.assertIn(_QUOTE, json.dumps(report))
        for token in _PRIVATE.split(", ") + ["internal", "doctor"]:
            self.assertNotIn(token, json.dumps(report))
            records = (self.note, self.result, self.result.findings)
            self.assertNotIn(token, repr(records))

    def test_unsafe_or_invented_evidence(self) -> None:
        for quote in [
            *_PRIVATE.split(", "),
            _QUOTE + ". " + _PRIVATE,
            "HbA1c 9,0 %",
            _QUOTE.lower(),
            None,
        ]:
            finding = replace(self.result.findings["hba1c"], quote=quote)
            fields = {**self.result.findings, "hba1c": finding}
            result = replace(self.result, findings=fields)
            message = "^Local output blocked by privacy checks[.]$"
            with self.assertRaisesRegex(ValueError, message):
                local_report(self.note, result)

    def test_untrusted_metadata(self) -> None:
        for result in (
            replace(self.result, llm_calls=1),
            replace(self.result, nota_id="other"),
            replace(self.result, findings={}),
            replace(
                self.result,
                findings={
                    **self.result.findings,
                    "edad": Finding(Status.SIN_INFO, None, Source.LLM),
                },
            ),
        ):
            with self.assertRaises(ValueError):
                local_report(self.note, result)
        with self.assertRaises(ValueError):
            local_report(
                replace(self.note, paciente_id=_PRIVATE),
                replace(self.result, paciente_id=_PRIVATE),
            )
