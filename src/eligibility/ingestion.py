"""Read local study inputs without logging record contents."""

import csv
import os
from pathlib import Path

_DEFAULT_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
DATA_DIR = Path(os.environ.get("EST01_DATA_DIR") or _DEFAULT_DIR)


def read_rows(name: str) -> list[dict[str, str]]:
    """Load a study CSV from the configured input directory.

    Parameters
    ----------
    name : str
        Notes or reference labels filename.

    Returns
    -------
    list of dict
        Sensitive records for local use only.

    Examples
    --------
    >>> rows = read_rows("etiquetas.csv")  # doctest: +SKIP
    """
    if name not in {"notas_clinicas.csv", "etiquetas.csv"}:
        raise ValueError("Unsupported study input.")
    with (DATA_DIR / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))
