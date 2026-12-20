"""Run local EST-01 evaluation with aggregate-only output."""

from collections import Counter

from eligibility.config import cli_config, default_config
from eligibility.ingestion import read_rows
from eligibility.models import (
    ALL_CRITERIA,
    EXCLUSION_CRITERIA,
    NoteRecord,
    Outcome,
    Status,
)
from eligibility.privacy import local_report
from eligibility.rules import assess, baseline


def _rate(numerator: int, denominator: int) -> str:
    if not denominator:
        return "undefined"
    return f"{numerator}/{denominator} ({numerator / denominator:.1%})"


def _metrics(matrix: Counter[tuple[str, str]]) -> dict[str, str | int]:
    candidate = Outcome.CANDIDATO.value
    review = Outcome.REVISAR.value
    total = matrix.total()
    correct = sum(matrix[v.value, v.value] for v in Outcome)
    hits = matrix[candidate, candidate]
    alerts = sum(matrix[v.value, candidate] for v in Outcome)
    candidates = sum(matrix[candidate, v.value] for v in Outcome)
    reviews = sum(matrix[v.value, review] for v in Outcome)
    return {
        "accuracy": _rate(correct, total),
        "candidate precision": _rate(hits, alerts),
        "candidate recall": _rate(hits, candidates),
        "review rate": _rate(reviews, total),
        "false alerts": alerts - hits,
        "candidates sent to review": matrix[candidate, review],
        "candidates rejected": matrix[candidate, Outcome.NO_CANDIDATO.value],
    }


def _main() -> None:
    cfg = cli_config()
    print(f"Study: {cfg.study_code}")
    if cfg != default_config():
        print(
            "Variant compared with original labels. These are not validation results for the variant."
        )
    labels = read_rows("etiquetas.csv")
    notes = read_rows("notas_clinicas.csv")
    expected = {r["nota_id"]: r for r in labels}
    ids = {r["nota_id"] for r in notes}
    if (
        len(ids) != len(notes)
        or len(expected) != len(labels)
        or not expected.keys() <= ids
    ):
        raise ValueError("Invalid evaluation join.")
    matrices = {"Baseline": Counter(), "Assistant": Counter()}
    errors = Counter()
    inapplicable = Counter()
    missing = Counter()
    reasons = Counter()
    totals = Counter()
    for row in notes:
        note = NoteRecord(**row)
        result = assess(note, cfg)
        report = local_report(note, result)
        totals[report["outcome"]] += 1
        if note.nota_id not in expected:
            continue
        gold = expected[note.nota_id]
        simple = baseline(note, cfg).value
        truth = next((v.value for v in Outcome if v.value == gold["resultado"]), None)
        if truth is None:
            raise ValueError("Invalid outcome label.")
        matrices["Baseline"][truth, simple] += 1
        matrices["Assistant"][truth, report["outcome"]] += 1
        for key in ALL_CRITERIA:
            inapplicable[key] += gold[key] == Status.NO_APLICA.value
            missing[key] += gold[key] == Status.SIN_INFO.value
            if gold[key] != result.findings[key].status.value:
                errors[key] += 1
        if simple != gold["resultado"]:
            for key in ALL_CRITERIA:
                if (
                    gold[key] == "sin_info"
                    or (key == "diagnostico" and gold[key] == "no_cumple")
                    or (key in EXCLUSION_CRITERIA and gold[key] == "cumple")
                ):
                    reasons[key, gold[key]] += 1
    print("All notes:", dict(totals))
    for name, matrix in matrices.items():
        print(name, _metrics(matrix))
        print("Actual and predicted counts:", dict(matrix))
    count = len(labels) * len(ALL_CRITERIA)
    print("Criterion accuracy:", _rate(count - errors.total(), count))
    print("Criterion | Correct/total | Errors | Reference N/A | Reference unknown")
    for key in ALL_CRITERIA:
        score = _rate(len(labels) - errors[key], len(labels))
        print(key, score, errors[key], inapplicable[key], missing[key], sep=" | ")
    print("Baseline error factors:", dict(reasons))


if __name__ == "__main__":
    _main()
