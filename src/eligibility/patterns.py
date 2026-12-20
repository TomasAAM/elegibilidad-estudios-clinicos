"""Local extraction vocabulary. Never use these patterns to authorize disclosure."""

_MONTH = (
    r"(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|"
    r"septiembre|octubre|noviembre|diciembre)"
)
EVIDENCE_PATTERNS = {
    "edad": r"paciente (?:(?:hombre|mujer) )?de [0-9]{1,3} años",
    "diagnostico": (
        r"(?:diabetes mellitus tipo [12]|dm2|dm tipo 2|e11)"
        rf"(?:(?: diagnosticada en| desde) {_MONTH} de [0-9]{{4}})?"
    ),
    "hba1c": (
        r"(?:hba1c|hemoglobina glicosilada) [0-9]{1,2}"
        r"(?:[.,][0-9]{1,2})?(?: ?%)?(?![.,][0-9])"
    ),
    "embarazo": r"test de embarazo negativo|embarazo de [0-9]{1,2} semanas",
    "renal": r"vfg estimada [0-9]{1,3} ml/min",
    "insulina": (
        r"(?:(?:sin|no usa|usa|utiliza|no utiliza|recibe|no recibe) insulina"
        r"(?: (?:glargina|nph|rápida))?|insulina (?:glargina|nph|rápida))"
    ),
    "otro_estudio": (
        r"no participa actualmente en el estudio|no participa en otros estudios clínicos|"
        r"participa actualmente en el estudio|"
        r"(?:finalizó|terminó) su participación en (?:otro|un) estudio(?: clínico)? "
        r"hace (?:[0-9]{1,3}|un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|"
        r"diez|once|doce) mes(?:es)?|"
        rf"participó en un estudio que terminó en {_MONTH} de [0-9]{{4}}"
    ),
}
