"""Run the isolated demo API or worker with the same private configuration."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from sqlalchemy.engine import make_url


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("api", "worker"))
    parser.add_argument("environment", type=Path)
    args = parser.parse_args()
    env = json.loads(args.environment.read_text(encoding="utf-8"))
    tenant = env["AGENT_TEST_TENANT"]
    url = make_url(env["DATABASE_URL"])
    if not re.fullmatch(r"agent_tesis_[0-9a-f]{32}_a", tenant):
        raise SystemExit("Tenant no experimental")
    if (
        url.get_backend_name() != "postgresql"
        or url.host not in {"localhost", "127.0.0.1", "::1"}
        or url.query
        or url.database != tenant
        or env["AUTH_DATABASE"] != tenant
        or env["CENTRAL_DATABASE"] != tenant
        or env["ADMIN_DB_HOST"] != url.host
    ):
        raise SystemExit("Configuración no aislada")
    env.update(
        PYTHON_DOTENV_DISABLED="1",
        KAFKA_ENABLED="false",
        SQL_ECHO="false",
        AGENT_ENABLED="true",
        AGENT_STRUCTURED_OUTPUT="true",
        AGENT_RETRY_INVALID="true",
        AGENT_HYBRID_GENERATION="true",
        AGENT_INTENT_ROUTING=os.environ.get("AGENT_INTENT_ROUTING", env.get("AGENT_INTENT_ROUTING", "true")),
    )
    os.environ.update(env)
    if args.mode == "api":
        import uvicorn

        uvicorn.run("main:app", host="127.0.0.1", port=8000)
    else:
        import asyncio
        from scripts.agent_worker import main as worker

        asyncio.run(worker())


if __name__ == "__main__":
    main()
