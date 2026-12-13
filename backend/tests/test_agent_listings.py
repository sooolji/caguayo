"""Listados acotados con permisos existentes y sin filtros inventados."""
from unittest.mock import AsyncMock
from types import SimpleNamespace

import pytest

from src.agent.application.tool_catalog import ToolCatalog
from src.agent.application.intent_guard import narrow_tools
from src.agent.domain.tools import ToolDenied, ToolInvalid, ToolName


@pytest.mark.asyncio
@pytest.mark.parametrize("name,permission", [
    ("listar_clientes", "clientes"),
    ("listar_productos", "productos"),
    ("listar_contratos", "contratos"),
])
async def test_list_permission_and_limit(name, permission):
    source = SimpleNamespace(permissions=AsyncMock(return_value=frozenset()),
                             search_authorized=AsyncMock(return_value=[]))
    catalog = ToolCatalog(source)
    with pytest.raises(ToolDenied):
        await catalog.invoke(name, {"limit": 3})
    source.search_authorized.assert_not_awaited()
    source.permissions.return_value = frozenset({permission})
    for args in ({"limit": 11}, {"limit": True}, {"estado": "ACTIVO"}):
        with pytest.raises(ToolInvalid):
            await catalog.invoke(name, args)
    result = await catalog.invoke(name, {"limit": 3})
    assert result.matches == ()
    assert source.search_authorized.await_args.args[1].limit == 3


def test_stock_is_not_catalog_listing():
    assert narrow_tools("¿Qué productos tienen existencias físicas positivas?",
                        frozenset({ToolName.LISTAR_PRODUCTOS})) == frozenset()
