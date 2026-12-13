# Agent Hardening v3 — Qwen3-4B

## Objetivo

Evaluar de manera exploratoria el efecto de la salida estructurada, los reintentos acotados y la generación híbrida sobre el comportamiento del agente conversacional.

## Configuraciones

| Configuración | Salida estructurada | Reintentos | Generación híbrida |
|---|---|---|---|
| B0 | No | No | No |
| B1 | Sí | No | No |
| B2 | Sí | Sí | No |
| B3 | Sí | Sí | Sí |

## Procedimiento

Se ejecutaron 16 casos de desarrollo por configuración, utilizando datos sintéticos en PostgreSQL y un modelo Qwen3-4B-Instruct-2507 cuantizado en Q4_K_M mediante llama.cpp.

Los informes completos corresponden al commit `541e9aa7374efadc42b6b3b665eb62c4325ea319` de Caguayo.

El primer intento de B2 quedó incompleto y se conserva por separado. Se utiliza el segundo intento en la comparación.

## Decisión de desarrollo

Se selecciona provisionalmente B3 por mantener las coincidencias funcionales observadas y reducir de 25 a 21 las llamadas al modelo.

## Limitaciones

- Una ejecución completa por configuración.
- Casos conocidos de desarrollo.
- Ausencia de mediciones de pico de memoria.
- Posibles diferencias en la carga computacional.
- Revisión semántica exploratoria.

Este experimento no constituye la evaluación científica definitiva ni compara el agente con un modelo sin acceso a fuentes empresariales.
