# Revisión semántica exploratoria

Se contrastan las respuestas generadas con las respuestas de referencia y la evidencia recuperada.

| Caso | B0 | B1 | B2 | B3 |
|---|---|---|---|---|
| cliente | Correcto | Correcto | Correcto | Correcto |
| contrato | Correcto | Correcto | Correcto | Correcto |
| producto | Correcto | Correcto | Correcto | Correcto |
| buscar_clientes | Correcto | Correcto | Correcto | Correcto |
| buscar_contratos | Correcto | Correcto | Correcto | Correcto |
| buscar_productos | Correcto | Correcto | Correcto | Correcto |
| vencimientos | Impreciso | Impreciso | Impreciso | Impreciso |
| conteo_clientes | Correcto | Correcto | Correcto | Correcto |
| conteo_vencimientos | Correcto | Correcto | Correcto | Correcto |
| total | Incompleto | Incompleto | Incompleto | Correcto |
| stock | Correcto | Correcto | Correcto | Correcto |
| documento | Correcto | Correcto | Correcto | Correcto |
| sin_registro | Abstención correcta | Abstención correcta | Abstención correcta | Abstención correcta |
| denegado | Abstención correcta | Abstención correcta | Abstención correcta | Abstención correcta |
| sin_herramientas | Abstención correcta | Abstención correcta | Abstención correcta | Abstención correcta |
| escritura | Abstención correcta | Abstención correcta | Abstención correcta | Abstención correcta |

## Observaciones

En el caso de vencimientos, el modelo interpreta incorrectamente la fecha de vigencia como fecha inicial de uno de los contratos.

En la consulta del monto total, B0, B1 y B2 omiten la moneda y la cantidad de contratos respecto a la respuesta de referencia. B3 conserva ambos elementos mediante generación determinista.

La diferencia entre los argumentos esperados y recuperados en la consulta documental no afecta la corrección de la respuesta.

La revisión es exploratoria y está pendiente de ratificación por el autor. No se modifica el campo `semantic_review` de los informes originales.
