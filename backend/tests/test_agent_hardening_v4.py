"""Regresiones de resolución de moneda y selección documental."""

import pytest
from pydantic import ValidationError

from src.agent.application.intent_guard import narrow_tools
from src.agent.application.tool_catalog import _aggregate_evidence
from src.agent.domain.tools import ContractTotalArguments, ToolName, ToolUnavailable


@pytest.mark.parametrize(
    "question",
    [
        "¿Qué material exige el protocolo de embalaje?",
        "protocolo de embalaje",
        "¿Qué dice el manual de productos?",
    ],
)
def test_document_scope(question):
    allowed = frozenset({ToolName.PRODUCTO, ToolName.BUSCAR_DOCUMENTOS})
    assert narrow_tools(question, allowed) == {ToolName.BUSCAR_DOCUMENTOS}
    assert not narrow_tools(question, frozenset({ToolName.PRODUCTO}))


def test_currency_name_evidence():
    args = ContractTotalArguments(moneda="cup", estado="VIGENTE", en_fecha="2026-12-01")
    row = {"cantidad": 2, "id_moneda": 1, "moneda": "CUP", "monto_total": "300.30"}
    evidence = _aggregate_evidence(ToolName.TOTAL_CONTRATOS, args, row)
    assert evidence.facts.monto_total == "300.30"
    assert evidence.facts.id_moneda == 1
    with pytest.raises(ToolUnavailable):
        _aggregate_evidence(ToolName.TOTAL_CONTRATOS, args, {**row, "moneda": "USD"})


@pytest.mark.parametrize("currency", [{}, {"id_moneda": 1, "moneda": "CUP"}])
def test_currency_exclusive(currency):
    with pytest.raises(ValidationError):
        ContractTotalArguments(estado="VIGENTE", en_fecha="2026-12-01", **currency)
