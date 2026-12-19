# Análisis exploratorio

De las 60 notas ficticias, 56 contenían los cuatro encabezados principales. Los encabezados presentes siempre seguían el orden esperado. Cada paciente aparecía una sola vez, por lo que no fue posible comparar distintas consultas de la misma persona.

Para estudiar si la redacción dependía del autor, se comparó la similitud media de Jaccard entre notas del mismo médico y de médicos distintos. Participaron seis médicos.

| Elementos comparados | Mismo médico | Médicos distintos |
| --- | ---: | ---: |
| Secuencias normalizadas de tres palabras que se repiten en la muestra | 54,60 % | 55,31 % |
| Nueve frases opcionales | 22,05 % | 22,96 % |

El [programa de análisis](../../scripts/explore.py) realiza 9.999 permutaciones con la semilla 42. Ninguna comparación mostró mayor similitud entre notas de un mismo médico.

La regla simple acertó 17 de 30 resultados. El asistente acertó los 30 resultados y los 210 estados de los criterios. Todas las etiquetas se usaron durante la exploración. Para validar estos resultados de forma independiente se necesitarían ejemplos nuevos. Consulta el [resumen de la evaluación](../../README.md#resultados-en-las-30-notas-etiquetadas).
