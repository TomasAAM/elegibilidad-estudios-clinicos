"""Run the current assistant on synthetic Build Day cases only."""

from eligibility.config import default_config
from eligibility.models import NoteRecord, Outcome
from eligibility.privacy import local_report
from eligibility.rules import assess

_COMMON = (
    "Paciente de 58 años. HbA1c 8,4 %. VFG estimada 72 mL/min. "
    "No usa insulina. No participa en otros estudios clínicos. "
)
_CASES = (
    (
        _COMMON + "DM2 desde hace ocho años.",
        Outcome.CANDIDATO,
        "diagnostico",
    ),
    (
        "Paciente de 58 años. Diabetes mellitus tipo 2 diagnosticada en marzo de 2020. "
        "Hemoglobina glicosilada 8,4. No participa en otros estudios clínicos. "
        "Finalizó su participación en otro estudio hace dos meses. "
        "VFG estimada 72 mL/min. No usa insulina.",
        Outcome.NO_CANDIDATO,
        "otro_estudio",
    ),
)


def _main() -> None:
    cfg = default_config()
    print(f"{cfg.study_code} | Build Day | Synthetic examples only")
    for text, expected, key in _CASES:
        note = NoteRecord(
            "demo", "PAC-001", cfg.medical_record_code, cfg.male_sex_code, "demo", text
        )
        report = local_report(note, assess(note, cfg))
        print(f"\n{text}")
        print(f"Expected: {expected.value} | Observed: {report['outcome']}")
        print(f"{key}: {report['findings'][key]['status']}")
        print(report["notice"])


if __name__ == "__main__":
    _main()
