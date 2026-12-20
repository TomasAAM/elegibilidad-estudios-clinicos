# Reglas de elegibilidad de EST-01

La [configuración](../../config/studies/EST-01.toml) fija el 16 de diciembre de 2026 como fecha de referencia para que la evaluación sea reproducible. Las [reglas implementadas](../../src/eligibility/rules.py) corresponden al estudio ficticio EST-01.

| Criterio | Condición |
| --- | --- |
| `edad` | Se requieren entre 40 y 75 años, ambos inclusive. |
| `diagnostico` | Se requiere diabetes tipo 2 diagnosticada hace al menos un año. |
| `hba1c` | Se requiere una HbA1c entre 7,5 % y 10,0 %, ambos inclusive. |
| `embarazo` | El embarazo es motivo de exclusión cuando corresponde evaluar este criterio. No se aplica al código 1 ni a mayores de 50 años. Para el código 2, con edad conocida de hasta 50 años, se necesita evidencia. |
| `renal` | Se excluye a quienes tienen una velocidad de filtración glomerular estimada inferior a 30 mL/min. |
| `insulina` | El uso actual de insulina es motivo de exclusión. |
| `otro_estudio` | Se excluye a quienes participan en otro estudio o terminaron su participación en los últimos seis meses. |

Los códigos de sexo biológico se leen de [standards.toml](../../config/standards.toml) según la Norma Técnica N.º 231 suministrada. Si la edad no exime de evaluar el embarazo y el código es desconocido, el criterio queda sin resolver.

## Orden de decisión

1. `no_candidato` si se incumple algún criterio de inclusión o se cumple alguno de exclusión.
2. `revisar` si quedan criterios sin resolver y no hay motivos para descartar el caso.
3. `candidato` si se cumplen todos los requisitos de inclusión y no se presenta ninguna exclusión aplicable.

## Interpretación de la evidencia

El asistente reconoce la edad sin mención del sexo y la HbA1c escrita con palabras sin el símbolo de porcentaje. Agrupa valores numéricos equivalentes. Si solo se conocen el mes y el año y coinciden con el límite del plazo, el día exacto podría cambiar la decisión y el criterio queda pendiente.

Las preguntas, los datos contradictorios sobre el uso actual de insulina y la negación de participación actual en un único estudio pueden dejar sin resolver el criterio correspondiente. El análisis del contexto se limita a expresiones reconocidas dentro de cada enunciado.

Una mención de insulina que el sistema no logra interpretar impide concluir que la persona no la usa. Se omiten las referencias familiares y pasadas que el sistema reconoce. El uso activo confirmado sigue siendo motivo de exclusión. El informe omite las expresiones de insulina sin resolver. Si solo aparece el nombre del fármaco, sin la palabra «insulina», el tratamiento puede pasar inadvertido.

## Diagnóstico y participación reciente

La descripción completa de la diabetes tipo 2 y las formas `DM2`, `DM tipo 2` y `E11` pueden aportar la categoría CIE-10 E11 aunque el criterio de antigüedad quede pendiente o no se cumpla. Las negaciones y los antecedentes familiares reconocidos impiden atribuir ese diagnóstico al paciente.

Una negación de participación actual es compatible con haber terminado otro estudio recientemente. La regla admite plazos en meses expresados con cifras o con palabras del uno al doce en las construcciones reconocidas. Usa como referencia la fecha del protocolo. Si el plazo coincide exactamente con el límite en meses, se solicita revisión por la precisión temporal disponible. Una participación confirmada dentro del plazo tiene prioridad sobre la negación actual.
