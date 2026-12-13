"""Título de navegación derivado solo de la primera pregunta del usuario."""

import re

DEFAULT_TITLE = "Nueva conversación"


def conversation_title(question: str) -> str:
    value = " ".join(question.split()).strip("¿?¡! .")
    value = re.sub(
        r"^(?:cuánt[oa]s?|qué|cuál(?:es)?|busca|lista|muestra|consulta)\s+",
        "",
        value,
        flags=re.I,
    )
    value = re.sub(r"\s+(?:tenemos|hay|existen)$", "", value, flags=re.I)
    if not value:
        return "Consulta empresarial"
    value = value[0].upper() + value[1:]
    if value == DEFAULT_TITLE:
        return "Consulta empresarial"
    if len(value) > 80:
        value = value[:77].rstrip() + "…"
    return value
