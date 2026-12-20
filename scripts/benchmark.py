"""Measure local screening and report validation without logging records."""

from math import ceil
from statistics import mean, median
from time import perf_counter_ns

from eligibility.config import cli_config, default_config
from eligibility.ingestion import read_rows
from eligibility.models import NoteRecord, StudyConfig
from eligibility.privacy import local_report
from eligibility.rules import assess


def _measure(
    notes: list[NoteRecord], rounds: int = 20, cfg: StudyConfig | None = None
) -> dict[str, float]:
    cfg = cfg or default_config()
    if not notes or rounds < 1:
        raise ValueError("At least one note and one round are required.")
    for note in notes:
        local_report(note, assess(note, cfg))

    times = []
    start = perf_counter_ns()
    for _ in range(rounds):
        for note in notes:
            t0 = perf_counter_ns()
            local_report(note, assess(note, cfg))
            times.append((perf_counter_ns() - t0) / 1_000_000)
    elapsed = (perf_counter_ns() - start) / 1_000_000
    return {
        "mean ms/note": mean(times),
        "median ms/note": median(times),
        "p95 ms/note": sorted(times)[ceil(len(times) * 0.95) - 1],
        "mean ms/batch": elapsed / rounds,
        "notes/second": 1000 * len(times) / elapsed,
    }


def _main() -> None:
    cfg = cli_config()
    print(f"Study: {cfg.study_code}")
    notes = [NoteRecord(**row) for row in read_rows("notas_clinicas.csv")]
    rounds = 20
    print(f"{len(notes)} notes per batch, {rounds} timed batches")
    for key, value in _measure(notes, rounds, cfg).items():
        print(f"{key}: {value:.3f}")


if __name__ == "__main__":
    _main()
