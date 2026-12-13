"""Create an isolated persistent synthetic agent demo; never seed business DBs."""

import asyncio
import os
import secrets
from pathlib import Path
from uuid import uuid4

import bcrypt
from scripts.validar_agente_postgres import configuration, connect, seed
from scripts.validar_agente_real import install

ALIASES = ("tesis_completo", "tesis_limitado", "tesis_sin_permisos")


async def prepare():
    url = configuration()
    tenant = f"agent_tesis_{uuid4().hex}_a"
    root = Path(__file__).resolve().parents[2]
    folder = root / ".dev" / "agent-demo" / tenant
    os.umask(0o077)
    folder.mkdir(parents=True, exist_ok=False)
    passwords = [secrets.token_urlsafe(18) for _ in ALIASES]
    admin = await connect(url, "postgres")
    created = False
    try:
        await admin.execute(f'CREATE DATABASE "{tenant}" TEMPLATE template0')
        created = True
        await seed(url, tenant, first=True)
        env = {
            "DATABASE_URL": url.set(database=tenant).render_as_string(
                hide_password=False
            ),
            "AUTH_DATABASE": tenant,
            "CENTRAL_DATABASE": tenant,
            "SECRET_KEY": secrets.token_urlsafe(48),
            "ADMIN_DB_HOST": url.host,
            "ADMIN_DB_PORT": str(url.port or 5432),
            "ADMIN_DB_USER": url.username,
            "ADMIN_DB_PASSWORD": url.password or "",
            "AGENT_ENABLED": "true",
            "AGENT_TEST_TENANT": tenant,
            "AGENT_STRUCTURED_OUTPUT": "true",
            "AGENT_RETRY_INVALID": "true",
            "AGENT_HYBRID_GENERATION": "true",
            "KAFKA_ENABLED": "false",
            "SQL_ECHO": "false",
            "LLM_PROVIDER": "llama.cpp",
            "LLM_BASE_URL": "http://127.0.0.1:8080/v1",
            "LLM_MODEL": "local-model",
            "PYTHON_DOTENV_DISABLED": "1",
            "CORS_ORIGINS": "http://127.0.0.1:5173,http://localhost:5173",
        }
        os.environ.update(env)
        await install(url, tenant)
        conn = await connect(url, tenant)
        try:
            async with conn.transaction():
                await conn.execute("""
                    ALTER TABLE grupo ADD COLUMN descripcion text;
                    CREATE TABLE tipo_dependencia (id_tipo_dependencia integer PRIMARY KEY, nombre varchar(20), descripcion text);
                    CREATE TABLE provincia (id_provincia integer PRIMARY KEY, nombre varchar(100));
                    CREATE TABLE municipio (id_municipio integer PRIMARY KEY, nombre varchar(100), id_provincia integer);
                    CREATE TABLE dependencia (
                        id_dependencia integer PRIMARY KEY, id_tipo_dependencia integer NOT NULL,
                        codigo_padre integer, nombre varchar(100), denominacion varchar(3),
                        nit varchar(20), reeup varchar(15), direccion varchar(255),
                        telefono varchar(20), email varchar(100), web varchar(100),
                        base_datos varchar(100), host varchar(100), puerto integer,
                        id_provincia integer, id_municipio integer, descripcion text, codigo_postal varchar(10)
                    );
                    INSERT INTO tipo_dependencia VALUES (1,'Experimental',NULL);
                    ALTER TABLE usuarios ADD COLUMN ci varchar(20) UNIQUE,
                        ADD COLUMN primer_apellido varchar(100),
                        ADD COLUMN segundo_apellido varchar(100),
                        ADD COLUMN cargo varchar(200),
                        ADD COLUMN alias varchar(50) UNIQUE,
                        ADD COLUMN contrasenia_plana varchar(255),
                        ADD COLUMN id_dependencia integer REFERENCES dependencia;
                    ALTER TABLE sesion ADD COLUMN fecha_login timestamp NOT NULL DEFAULT now();
                    CREATE TABLE conexion_database (
                        id_conexion integer PRIMARY KEY, host varchar(100), puerto integer,
                        usuario varchar(100), contrasenia varchar(255), nombre_database varchar(100)
                    );
                """)
                await conn.execute(
                    """
                    INSERT INTO dependencia
                    (id_dependencia,id_tipo_dependencia,nombre,denominacion,direccion,telefono,base_datos,host,puerto)
                    VALUES (1,1,'Empresa sintética','TES','Sin dirección real','000',$1,$2,$3)
                """,
                    tenant,
                    url.host,
                    url.port or 5432,
                )
                await conn.execute(
                    """
                    INSERT INTO conexion_database VALUES (1,$1,$2,$3,NULL,$4)
                """,
                    url.host,
                    url.port or 5432,
                    url.username,
                    tenant,
                )
                for uid, (alias, password) in enumerate(zip(ALIASES, passwords), 1):
                    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
                    await conn.execute(
                        """
                        UPDATE usuarios SET ci=$1, primer_apellido='Prueba', cargo='Experimental',
                            alias=$2, contrasenia=$3, id_dependencia=1 WHERE id_usuario=$4
                    """,
                        f"SINTETICO-{uid}",
                        alias,
                        hashed,
                        uid,
                    )
        finally:
            await conn.close()
        import json

        (folder / "environment.json").write_text(
            json.dumps(env, indent=2), encoding="utf-8"
        )
        (folder / "credentials.json").write_text(
            json.dumps(dict(zip(ALIASES, passwords)), indent=2), encoding="utf-8"
        )
        print(f"Tenant persistente: {tenant}")
        print(f"Configuración y credenciales locales: {folder}")
    except BaseException:
        if created:
            await admin.execute(f'DROP DATABASE "{tenant}"')
        raise
    finally:
        await admin.close()


if __name__ == "__main__":
    asyncio.run(prepare())
