"""Demonstrate all three outcomes using synthetic notes only."""

from eligibility.config import cli_config, default_config
from eligibility.models import EXCLUSION_CRITERIA, NoteRecord, Status, StudyConfig
from eligibility.privacy import local_report
from eligibility.rules import assess

_BASE = (
    "Paciente de 58 años. Diabetes mellitus tipo 2 diagnosticada en marzo de 2020. "
    "Hemoglobina glicosilada 8,4. No participa en otros estudios clínicos. "
)
_CASES = (
    "VFG estimada 72 mL/min. No usa insulina.",
    "VFG estimada 72 mL/min. Usa insulina NPH.",
    "No usa insulina.",
)
_TITLES = {
    "edad": "Age",
    "diagnostico": "Diabetes history",
    "hba1c": "HbA1c",
    "embarazo": "Pregnancy",
    "renal": "Renal function",
    "insulina": "Insulin",
    "otro_estudio": "Other trial",
}


def _label(key: str, status: str) -> str:
    if status == Status.NO_APLICA.value:
        return "N/A"
    if status == Status.SIN_INFO.value:
        return "Unknown"
    present = status == Status.CUMPLE.value
    if key in EXCLUSION_CRITERIA:
        return "Excluded" if present else "Clear"
    return "Pass" if present else "Failed"


def _main(cfg: StudyConfig | None = None) -> None:
    cfg = cfg or default_config()
    print(f"{cfg.study_code} | Synthetic examples only")
    for index, suffix in enumerate(_CASES, start=1):
        note = NoteRecord(
            f"demo-{index}",
            f"PAC-{index:03d}",
            cfg.medical_record_code,
            cfg.male_sex_code,
            "demo",
            _BASE + suffix,
        )
        report = local_report(note, assess(note, cfg))
        print(f"\n{report['notice']}")
        print("  ICD-10:", report["findings"]["diagnostico"]["icd10"] or "-")
        for key, field in report["findings"].items():
            label = _label(key, field["status"])
            print(f"  {_TITLES[key]:18} {label:10} {field['quote'] or '-'}")


if __name__ == "__main__":
    _main(cli_config())
