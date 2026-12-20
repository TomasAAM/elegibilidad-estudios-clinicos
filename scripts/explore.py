"""Local EST-01 exploration. Emit aggregate statistics only."""

import random
import re
from collections import Counter
from itertools import combinations
from statistics import mean

from eligibility.config import default_config
from eligibility.ingestion import read_rows

HEADINGS = ("antecedentes:", "exámenes recientes:", "función renal:", "medicamentos:")
PHRASES = (
    "refiere buena adherencia",
    "sin hallazgos relevantes",
    "se conversa sobre",
    "controlada en la consulta",
    "peso estable",
    "se solicitan exámenes",
    "se refuerzan hábitos",
    "pies sin lesiones",
    "sin síntomas nuevos",
)
MARKERS = {
    "age": r"paciente (?:hombre|mujer) de (\d+) años",
    "type 1": r"diabetes mellitus tipo 1\b",
    "type 2": r"diabetes mellitus tipo 2\b",
    "diagnosis date": r"diagnosticada en \w+ de \d{4}",
    "HbA1c value": r"hba1c\s+\d+(?:[.,]\d+)?",
    "renal value": r"vfg estimada \d+",
    "pregnancy": r"embaraz",
    "insulin": r"insulina",
    "negative insulin": r"(?:sin|no usa) insulina",
    "participation": r"particip",
    "negative participation": r"no participa en otros estudios clínicos",
}


def _compare(features: list[set], doctors: list[str]) -> None:
    pairs = list(combinations(range(len(doctors)), 2))
    scores = []
    for i, j in pairs:
        union = features[i] | features[j]
        scores.append(len(features[i] & features[j]) / len(union) if union else 1.0)
    total = sum(scores)
    within = sum(doctors[i] == doctors[j] for i, j in pairs)
    between = len(pairs) - within

    def _same_sum() -> float:
        return sum(s for (i, j), s in zip(pairs, scores) if groups[i] == groups[j])

    groups = doctors.copy()
    observed = _same_sum()
    rng = random.Random(42)
    hits = 0
    # Shuffle whole notes because pairs sharing a note are dependent.
    for _ in range(9999):
        rng.shuffle(groups)
        hits += _same_sum() >= observed - 1e-10
    print(
        f"Same ({within}): {observed / within:.3%}, "
        f"different ({between}): {(total - observed) / between:.3%}, "
        f"one-sided p={(hits + 1) / 10000:.4f}"
    )


def _main() -> None:
    cfg = default_config()
    notes = read_rows("notas_clinicas.csv")
    labels = read_rows("etiquetas.csv")
    texts = [" ".join(row["texto"].casefold().split()) for row in notes]
    doctors = [row["medico_id"] for row in notes]
    print(
        "Notes, patients, doctor volumes:",
        len(notes),
        len({r["paciente_id"] for r in notes}),
        sorted(Counter(doctors).values()),
    )
    print("Lengths:", min(map(len, texts)), mean(map(len, texts)), max(map(len, texts)))
    headings = [
        tuple(sorted((h for h in HEADINGS if h in t), key=t.index)) for t in texts
    ]
    print("Heading counts:", Counter(map(len, headings)))
    print(
        "Order violations:",
        sum(h != tuple(k for k in HEADINGS if k in h) for h in headings),
    )
    print(
        "Complete / total by doctor:",
        sorted(
            (
                sum(h == HEADINGS for h, d in zip(headings, doctors) if d == doctor),
                count,
            )
            for doctor, count in Counter(doctors).items()
        ),
    )
    for name, pattern in MARKERS.items():
        print(name, sum(bool(re.search(pattern, t)) for t in texts))
    applicable = [
        t
        for t, r in zip(texts, notes)
        if r["sexo_biologico_codigo"] == cfg.female_sex_code
        and (match := re.search(MARKERS["age"], t))
        and int(match[1]) <= cfg.pregnancy_max_age
    ]
    print(
        "Pregnancy mentions / applicable:",
        sum("embaraz" in t for t in applicable),
        len(applicable),
    )
    print("Shared word trigrams, numbers and months normalized:")
    grams = []
    for t in texts:
        words = re.findall(r"\w+", re.sub(r"\d+", "0", t))
        months = (
            "enero febrero marzo abril mayo junio julio agosto septiembre "
            "octubre noviembre diciembre"
        ).split()
        words = ["month" if w in months else w for w in words]
        grams.append(set(zip(words, words[1:], words[2:])))
    counts = Counter(g for group in grams for g in group)
    _compare([{g for g in group if counts[g] >= 3} for group in grams], doctors)
    print("Optional phrases only:")
    styles = [{p for p in PHRASES if p in t} for t in texts]
    print(
        "Distinct combinations, sizes:",
        len(set(map(frozenset, styles))),
        Counter(map(len, styles)),
    )
    _compare(styles, doctors)
    print("Outcome counts:", Counter(r["resultado"] for r in labels))
    by_note = {r["nota_id"]: t for r, t in zip(notes, texts)}
    markers = (
        "age",
        "diagnosis date",
        "HbA1c value",
        "pregnancy",
        "renal value",
        "insulin",
        "participation",
    )
    for key, marker in zip(list(labels[0])[2:], markers, strict=True):
        print(key, Counter(r[key] for r in labels))
        known = [
            by_note[r["nota_id"]]
            for r in labels
            if r[key] not in {"sin_info", "no_aplica"}
        ]
        print(
            "Marker present / known:",
            sum(bool(re.search(MARKERS[marker], t)) for t in known),
            len(known),
        )
    print(
        "Type 1 with failed diagnosis criterion:",
        sum(
            bool(re.search(MARKERS["type 1"], by_note[r["nota_id"]]))
            and r["diagnostico"] == "no_cumple"
            for r in labels
        ),
    )
    errors = 0
    for row in labels:
        if "no_cumple" in (row["edad"], row["diagnostico"], row["hba1c"]) or (
            "cumple"
            in (row["embarazo"], row["renal"], row["insulina"], row["otro_estudio"])
        ):
            expected = "no_candidato"
        elif "sin_info" in row.values():
            expected = "revisar"
        else:
            expected = "candidato"
        errors += expected != row["resultado"]
    print("Outcome contradictions:", errors)


if __name__ == "__main__":
    _main()
