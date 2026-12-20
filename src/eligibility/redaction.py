"""Remove recognized contact fields before local screening."""

import re

_CONTACT = re.compile(
    r"\b(?:contacto\b|nombre(?: completo)?\s*:|datos personales\s*:)"
    r".*?(?=\.(?:\s|$)|\n|$)",
    re.I,
)
_IDENTIFIER = re.compile(
    r"[\w.+-]+@[\w.-]+"
    r"|\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b"
    r"|(?<!\d)(?:\+?56[ -]?)?(?:\d[ -]?){8}\d(?!\d)"
)


def _masked_text(text: str) -> str:
    # A delimiter prevents removal from joining unrelated clinical fragments.
    return _IDENTIFIER.sub(";", _CONTACT.sub(";", text))
