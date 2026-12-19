"""Shared evidence patterns for extraction and local output checks."""

_MONTH = (
    r"(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|"
    r"septiembre|octubre|noviembre|diciembre)"
)
EVIDENCE_PATTERNS = {
    "edad": r"paciente (?:hombre|mujer) de [0-9]{1,3} años",
    "diagnostico": (
        rf"diabetes mellitus tipo [12](?: diagnosticada en {_MONTH} de [0-9]{{4}})?"
    ),
    "hba1c": r"hba1c [0-9]{1,2}(?:[.,][0-9]{1,2})? ?%",
    "embarazo": r"test de embarazo negativo|embarazo de [0-9]{1,2} semanas",
    "renal": r"vfg estimada [0-9]{1,3} ml/min",
    "insulina": r"(?:sin|no usa) insulina|insulina (?:glargina|nph)",
    "otro_estudio": (
        r"no participa en otros estudios clínicos|"
        r"participa actualmente en el estudio|"
        rf"participó en un estudio que terminó en {_MONTH} de [0-9]{{4}}"
    ),
}
