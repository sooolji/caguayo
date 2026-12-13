from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.agent.application.grounded_orchestrator import GroundedOrchestrator
from src.agent.application.intent_router import Intent, route
from src.agent.domain.contracts import LLMResponse
from src.agent.domain.grounded import GroundedStatus


def response(content):
    return LLMResponse(content=content, finish_reason="stop", latency_ms=1)


@pytest.mark.asyncio
@pytest.mark.parametrize("question", ["hola dime cuantos clientes tenemos", "cuanto cuesta", "consulta SQL", "elimina el cliente 1"])
async def test_business_guard(question):
    llm = SimpleNamespace(generate=AsyncMock())
    intent, result = await route(llm, question, 4500)
    assert intent == Intent.BUSINESS and result is None
    llm.generate.assert_not_awaited()


@pytest.mark.asyncio
async def test_invalid_route_fails_closed():
    llm = SimpleNamespace(generate=AsyncMock(return_value=response('{"intent":"unknown"}')))
    assert (await route(llm, "hola", 4500))[0] == Intent.BUSINESS


@pytest.mark.asyncio
async def test_general_has_no_erp_context():
    llm = SimpleNamespace(generate=AsyncMock(side_effect=[
        response('{"intent":"social"}'), response("¡Hola! ¿Cómo estás?"),
    ]))
    source = SimpleNamespace(permissions=AsyncMock(), read_authorized=AsyncMock(),
                             search_authorized=AsyncMock(), aggregate_authorized=AsyncMock())
    result = await GroundedOrchestrator(provider=llm, intent_routing=True).run(
        "hola como estas", source=source, reference_date=date(2026, 12, 1))
    assert result.status == GroundedStatus.GENERAL
    assert not result.citations and result.tool is None
    assert result.metrics.routing_attempts == result.metrics.generation_attempts == 1
    source.permissions.assert_not_awaited()
    source.read_authorized.assert_not_awaited()
    source.search_authorized.assert_not_awaited()
    source.aggregate_authorized.assert_not_awaited()
