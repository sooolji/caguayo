# Demo experimental B3

Desde backend: `uv run --no-sync python -m scripts.setup_agent_demo`. Usa DATABASE_URL local o AGENT_TEST_DATABASE_URL; crea una base nueva desde template0 y reutiliza datos sintéticos de desarrollo. No ejecutar migraciones ERP sobre esta base mínima. Los archivos privados quedan en `.dev/agent-demo/<tenant>/`. No subir credenciales. Arrancar API y worker en terminales distintas con `uv run --no-sync python -m scripts.run_agent_demo api RUTA/environment.json` y el mismo comando con `worker`. Detener previamente API normal en puerto 8000. Mantener llama.cpp en 8080 y frontend Vite con proxy habitual, sin VITE_AGENT_DEMO. Iniciar sesión con los alias y contraseñas de credentials.json. Validar búsqueda de alias, login, /auth/me, /agente/estado, conversación, respuesta y citas, aislamiento entre usuarios y abstención. Solo se soporta el flujo del agente, no los demás módulos ERP. No evaluado aún contra PostgreSQL ni navegador. No publicar archivos privados.


### Interacción conversacional (Hardening v4)

Los saludos, presentación, agradecimientos y el caso explícito de programación fuera de alcance reciben respuestas fijas sin inferencia ni lectura de datos. El estado `conversational` se distingue de las respuestas fundamentadas y abstenciones. Las consultas mixtas continúan por el flujo autorizado habitual; no existe generación libre de respaldo ante fallos de recuperación. La visibilidad histórica exige sesión y grupo vigentes y valida que el texto conversacional sea una respuesta fija sin herramienta ni citas. Los listados generales y stock positivo siguen pendientes.

### Eliminar conversaciones

El botón de papelera solicita confirmación. `DELETE /api/v1/agente/conversaciones/{id}` elimina exclusivamente una conversación propia y sus trabajos mediante el FK existente con ON DELETE CASCADE. Devuelve 404 para conversaciones ajenas o inexistentes y 429 si hay trabajos pendientes o en ejecución. Se serializa con enqueue y claim usando el bloqueo de la cola. No modifica registros empresariales. La eliminación es irreversible en la base activa.

### Listados generales (B4)

Las herramientas listar_clientes, listar_productos y listar_contratos reutilizan las proyecciones autorizadas de lectura, orden por ID y límite de 1 a 10 (5 por defecto). Se conservan los permisos clientes, productos y contratos, respectivamente. Una consulta de existencias no equivale a un listado de catálogo. Cada registro recuperado conserva su referencia de evidencia.

### Enrutamiento de intención v5.1

El demo activa AGENT_INTENT_ROUTING por defecto; se puede iniciar con `env AGENT_INTENT_ROUTING=false uv run --no-sync python -m scripts.run_agent_demo worker ...` para conservar B4. El enrutador clasifica mensajes sin evidencia. Las consultas empresariales claras mantienen el flujo autorizado. La generación general no recibe historial ni registros; se etiqueta explícitamente como no fundamentada. No es un mecanismo de recuperación alternativo ante abstenciones. Se registran métricas de enrutamiento. La clasificación puede equivocarse y la generación general puede alucinar: se requiere evaluación con casos mixtos y adversariales. Memoria, navegación y SQL dinámico quedan pendientes.

### Presentación de respuestas generales

La interfaz presenta bloques de código delimitados por triple acento grave como texto preformateado con un control de copia. También admite el formato compacto con lenguaje y código en la misma línea. El contenido se renderiza como nodos de texto React, sin HTML arbitrario ni ejecución de código. Se conservan los saltos de línea de los ejercicios matemáticos. No se incorpora un renderizador Markdown o LaTeX completo.
