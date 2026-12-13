from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest

from src.agent.infrastructure import agent_queue
from src.agent.infrastructure.agent_queue import (
    AgentBusy,
    AgentNotFound,
    PostgresAgentQueue,
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "owner,active,error",
    [
        (False, False, AgentNotFound),
        (True, True, AgentBusy),
        (True, False, None),
    ],
)
async def test_delete_conversation_owner_and_active(monkeypatch, owner, active, error):
    cid = uuid4()
    conn = SimpleNamespace(execute=AsyncMock())
    lock = Mock()
    owned = Mock()
    owned.scalar_one_or_none.return_value = cid if owner else None
    pending = Mock()
    pending.scalar_one_or_none.return_value = 1 if active else None
    conn.execute.side_effect = [lock, owned, pending, Mock()]
    queue = object.__new__(PostgresAgentQueue)
    queue.tenant = "synthetic"

    @asynccontextmanager
    async def transaction():
        yield conn

    monkeypatch.setattr(queue, "transaction", transaction)
    monkeypatch.setattr(
        agent_queue, "_identity", AsyncMock(return_value=SimpleNamespace(user_id=7))
    )
    if error:
        with pytest.raises(error):
            await queue.delete_conversation("token", cid)
    else:
        assert await queue.delete_conversation("token", cid) == {"deleted": True}
    calls = conn.execute.await_args_list
    assert "pg_advisory_xact_lock" in str(calls[0].args[0])
    assert calls[1].args[1] == {"cid": cid, "uid": 7}
    deletes = [call for call in calls if "DELETE FROM" in str(call.args[0])]
    assert len(deletes) == (0 if error else 1)
    if deletes:
        assert "owner_id=:uid" in str(deletes[0].args[0])
