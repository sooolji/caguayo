# Hallazgos del experimento

Las cuatro configuraciones completaron los 16 casos previstos, sin respuestas inesperadas ni falsas abstenciones.

La incorporación de generación híbrida permitió presentar cuatro resultados agregados sin recurrir a una segunda llamada al modelo de lenguaje.

B3 realizó 21 llamadas frente a las 25 realizadas por las restantes configuraciones, lo que representa una reducción del 16 %.

La latencia media observada disminuyó de 53,58 segundos en B0 a 35,00 segundos en B3. Esta diferencia debe interpretarse con cautela debido a la ausencia de repeticiones y mediciones de carga computacional comparables.

Se selecciona B3 como configuración candidata para continuar el desarrollo del prototipo.

## Trabajo posterior

- Mejorar la interpretación de campos temporales.
- Evaluar la presentación determinista de listas estructuradas.
- Instrumentar el consumo de memoria.
- Controlar las condiciones de carga.
- Integrar el agente con la interfaz de usuario.
- Ampliar las herramientas de recuperación autorizada.
- Diseñar la evaluación independiente prevista en el protocolo.
