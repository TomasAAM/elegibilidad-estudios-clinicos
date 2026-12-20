# Diccionario de datos

| Archivo local | Contenido y uso |
| --- | --- |
| `notas_clinicas.csv` | Una nota por `nota_id`. El campo `texto` contiene la nota clínica. El campo `sexo_biologico_codigo` ayuda a determinar si corresponde evaluar el embarazo. Los campos `paciente_id`, `tipo_identificador` y `medico_id` son metadatos locales. |
| `etiquetas.csv` | Incluye el `resultado` de referencia y los estados de los siete criterios. Se vincula con las notas mediante `nota_id`. |
| `ejemplos_aceptacion.json` | Contiene los casos de aceptación que verifica la prueba de integración. |

## Estados de los criterios

| Estado | Significado |
| --- | --- |
| `cumple` | Se cumple la condición. Si es un criterio de exclusión, el caso queda descartado. |
| `no_cumple` | No se cumple la condición. Si es un criterio de inclusión, el caso queda descartado. |
| `sin_info` | La información disponible no permite resolver el criterio. |
| `no_aplica` | El criterio no corresponde al caso. |

Las [reglas de elegibilidad](eligibility-rules.md) explican cómo se combinan los estados para determinar el resultado.

## Código diagnóstico del informe

`findings.diagnostico.icd10` contiene la categoría CIE-10 `E11` para diabetes tipo 2 reconocida o `None` cuando no se puede asignar. Es un valor derivado independiente de la antigüedad del diagnóstico. El campo `quote` conserva la evidencia literal permitida. El informe local no acepta códigos arbitrarios.
