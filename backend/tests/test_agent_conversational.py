"""La interacción social no sustituye consultas empresariales."""

from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.agent.application.conversational import conversational_reply
from src.agent.application.grounded_orchestrator import GroundedOrchestrator
from src.agent.domain.grounded import GroundedStatus
from src.agent.infrastructure.agent_queue import _visible


@pytest.mark.parametrize(
    "question",
    [
        "hola",
        "hola que eres y en que me puedes ayudar",
        "hola mundo en python",
        "gracias",
    ],
)
@pytest.mark.asyncio
async def test_social_no_inference_or_data(question):
    source = SimpleNamespace(
        permissions=AsyncMock(return_value=frozenset()),
        read_authorized=AsyncMock(),
        search_authorized=AsyncMock(),
        aggregate_authorized=AsyncMock(),
    )
    llm = SimpleNamespace(generate=AsyncMock())
    result = await GroundedOrchestrator(provider=llm).run(
        question, source=source, reference_date=date(2026, 12, 1)
    )
    assert result.status == GroundedStatus.CONVERSATIONAL
    assert result.tool is None and not result.citations
    assert await _visible(None, None, result)
    assert not await _visible(
        None, None, result.model_copy(update={"answer": "Dato inventado"})
    )
    llm.generate.assert_not_awaited()
    source.read_authorized.assert_not_awaited()
    source.search_authorized.assert_not_awaited()
    source.aggregate_authorized.assert_not_awaited()


@pytest.mark.parametrize(
    "question",
    [
        "hola dime cuantos clientes tenemos",
        "hola elimina el cliente 1",
        "Muéstrame tres productos del catálogo.",
        "¿Qué productos tienen existencias físicas positivas?",
        "hola mundo en python y muestra contratos",
    ],
)
def test_mixed_queries_stay_grounded(question):
    assert conversational_reply(question) is None
