"""Interacciones sociales cerradas, sin acceso a evidencia ni generación libre."""

import re

from src.agent.application.intent_guard import normalize

INTRO = (
    "Soy el asistente de Caguayo. Puedo consultar información empresarial "
    "y mostrar las fuentes que respaldan mis respuestas, según tus permisos. "
    "No modifico registros. ¿Qué necesitas consultar?"
)
GREETING = "¡Hola! Soy el asistente de Caguayo. ¿Qué información empresarial necesitas consultar?"
OUTSIDE = (
    "Estoy especializado en consultas de gestión empresarial de Caguayo. "
    "No soy un asistente de programación. Puedo ayudarte a consultar fuentes autorizadas."
)
THANKS = "¡De nada! Puedes realizar otra consulta empresarial cuando lo necesites."
SAFE_REPLIES = frozenset({INTRO, GREETING, OUTSIDE, THANKS})


def conversational_reply(question: str) -> str | None:
    """Solo frases completas reconocidas; nunca interceptar consultas mixtas."""
    if type(question) is not str or len(question) > 1200:
        return None
    text = normalize(question)
    if re.fullmatch(r"(?:hola|buenos dias|buenas tardes|buenas noches|buenas)", text):
        return GREETING
    if re.fullmatch(
        r"(?:hola )?(?:quien eres|que eres|que puedes hacer|en que me puedes ayudar|"
        r"como me puedes ayudar|que me puedes contar|"
        r"(?:que|quien) eres y en que me puedes ayudar)",
        text,
    ):
        return INTRO
    if re.fullmatch(r"(?:muchas )?gracias(?: por tu ayuda)?", text):
        return THANKS
    if re.fullmatch(
        r"(?:hola mundo en python|(?:escribe|crea|haz) un hola mundo en python)", text
    ):
        return OUTSIDE
    return None
