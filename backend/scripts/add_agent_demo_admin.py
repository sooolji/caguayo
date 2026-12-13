"""Añade un administrador exclusivamente al tenant sintético persistente."""

import argparse
import asyncio
import json
import os
import re
import secrets
from pathlib import Path

import bcrypt
from sqlalchemy.engine import make_url
from scripts.validar_agente_postgres import connect
from src.core.funcionalidades import FUNCIONALIDADES_CATALOGO


async def run(environment):
    env = json.loads(environment.read_text(encoding="utf-8"))
    tenant = env["AGENT_TEST_TENANT"]
    url = make_url(env["DATABASE_URL"])
    if (
        not re.fullmatch(r"agent_tesis_[0-9a-f]{32}_a", tenant)
        or url.database != tenant
        or env["AUTH_DATABASE"] != tenant
        or url.get_backend_name() != "postgresql"
        or url.host not in {"localhost", "127.0.0.1", "::1"}
        or url.query
    ):
        raise SystemExit("Configuración experimental inválida.")
    credentials = environment.with_name("credentials.json")
    saved = json.loads(credentials.read_text(encoding="utf-8"))
    password = secrets.token_urlsafe(18)
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    conn = await connect(url, tenant)
    try:
        async with conn.transaction():
            if await conn.fetchval("SELECT current_database()") != tenant:
                raise RuntimeError("Base incorrecta.")
            await conn.execute(
                "LOCK TABLE grupo, usuarios, funcionalidad, grupo_funcionalidad IN SHARE ROW EXCLUSIVE MODE"
            )
            if (
                await conn.fetchval(
                    "SELECT count(*) FROM usuarios WHERE alias IN ('tesis_completo','tesis_limitado','tesis_sin_permisos')"
                )
                != 3
            ):
                raise RuntimeError("No se reconoce el conjunto sintético.")
            if await conn.fetchval("SELECT 1 FROM usuarios WHERE alias='tesis_admin'"):
                raise RuntimeError("tesis_admin ya existe; no se modifica.")
            gid = await conn.fetchval("SELECT coalesce(max(id_grupo),0)+1 FROM grupo")
            uid = await conn.fetchval(
                "SELECT coalesce(max(id_usuario),0)+1 FROM usuarios"
            )
            await conn.execute(
                "INSERT INTO grupo(id_grupo,nombre,descripcion) VALUES ($1,'ADMINISTRADOR','Administrador experimental')",
                gid,
            )
            for name in sorted(
                FUNCIONALIDADES_CATALOGO | {"agente", "agente_documentos"}
            ):
                fid = await conn.fetchval(
                    "SELECT id_funcionalidad FROM funcionalidad WHERE nombre=$1", name
                )
                if fid is None:
                    fid = await conn.fetchval(
                        "SELECT coalesce(max(id_funcionalidad),0)+1 FROM funcionalidad"
                    )
                    await conn.execute(
                        "INSERT INTO funcionalidad(id_funcionalidad,nombre) VALUES ($1,$2)",
                        fid,
                        name,
                    )
                await conn.execute(
                    "INSERT INTO grupo_funcionalidad(id_grupo,id_funcionalidad) VALUES ($1,$2)",
                    gid,
                    fid,
                )
            await conn.execute(
                """
                INSERT INTO usuarios(id_usuario,id_grupo,nombre,contrasenia,ci,primer_apellido,cargo,alias,id_dependencia)
                VALUES ($1,$2,'Administrador',$3,'SINTETICO-ADMIN','Prueba','Administrador experimental','tesis_admin',1)
            """,
                uid,
                gid,
                hashed,
            )
            # No otorgar acceso implícito a documentos de otros grupos.
            # Copiar únicamente el documento sintético autorizado para este perfil.
            await conn.execute(
                """
                INSERT INTO agent_document_chunks(document_key,id_grupo,titulo,version,fragmento,texto,sha256)
                SELECT document_key,$1,titulo,version,fragmento,texto,sha256
                FROM agent_document_chunks WHERE id_grupo=1 AND document_key='embalaje'
            """,
                gid,
            )
    finally:
        await conn.close()
    saved["tesis_admin"] = password
    os.umask(0o077)
    credentials.write_text(json.dumps(saved, indent=2), encoding="utf-8")
    credentials.chmod(0o600)
    print("Administrador experimental creado. Consulte credentials.json localmente.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("environment", type=Path)
    asyncio.run(run(parser.parse_args().environment))
