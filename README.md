# Evaluación de elegibilidad para el estudio EST-01

**Guía de entrega** · [Decisiones técnicas y uso de IA](SUBMISSION.md) · [Demostración para la defensa](scripts/defense.py) · [Resultados](#resultados-en-las-30-notas-etiquetadas)

En las 30 notas etiquetadas, el asistente acertó las 30 decisiones y la regla simple acertó 17. Ambos métodos detectaron a los 10 candidatos. Se priorizó la sensibilidad porque descartar a un candidato podría dejarlo sin evaluación médica. La precisión indica qué proporción de los avisos de candidatura fue correcta. La exactitud también considera los casos que debían quedar en revisión. Estos resultados corresponden a la muestra de desarrollo.

El asistente analiza notas clínicas ficticias en español y aplica siete reglas para identificar posibles candidatos, explicar las exclusiones y señalar qué antecedentes faltan. Todo el procesamiento se realiza localmente en Python. El equipo médico debe confirmar la elegibilidad. El sistema carece de validación clínica externa.

[Wiki del proyecto](wiki/index.md) · [Arquitectura](wiki/wiki/architecture.md) · [Privacidad](wiki/wiki/privacy.md)

## Decisiones de diseño y alcance

- **Reglas locales.** Las notas comparten una estructura estable y los siete criterios están definidos de antemano. Las reglas permiten mostrar la evidencia literal y reproducir la decisión sin enviar información a servicios externos.
- **Revisión médica.** El sistema distingue la ausencia de datos de un resultado negativo. Una exclusión confirmada tiene prioridad sobre la información pendiente. La lista de citas que pueden incluirse en el informe se controla por separado.
- **Un protocolo configurable.** El alcance es EST-01. La clase [`StudyConfig`](src/eligibility/models.py) centraliza la fecha de referencia, los límites de edad y HbA1c, la antigüedad del diagnóstico, el umbral renal, los parámetros de embarazo y el plazo de participación en otros estudios.

### Configuración del protocolo

El archivo [EST-01.toml](config/studies/EST-01.toml) define los umbrales y la fecha de referencia. Los códigos de la Norma Técnica N.º 231 se guardan por separado en [standards.toml](config/standards.toml). El [lector](src/eligibility/config.py) usa `tomllib`, incluido en Python 3.12, y convierte la fecha TOML en una fecha de Python. No se necesitan bibliotecas adicionales.

Para probar una variante después de la instalación, copia el archivo del estudio, usa un código distinto con el formato `EST-` seguido de dos a cuatro cifras y ajusta los límites. Conserva la fecha sin comillas. El siguiente ejemplo ejecuta la configuración original. Sustituye la ruta por la de tu copia para probar los cambios.

```powershell
$env:PYTHONPATH = "$PWD\src"
uv run --locked python -m scripts.demo --study config/studies/EST-01.toml
```

También puedes usar `--study` con `scripts.evaluate` y `scripts.benchmark`. Sin esa opción se usa EST-01. La demostración de la defensa y la exploración se mantienen vinculadas a la configuración predeterminada. En Python, carga la configuración una vez y pásala a ambos métodos.

```python
from pathlib import Path
from eligibility.config import load_config
from eligibility.rules import assess, baseline

cfg = load_config(Path("config/studies/EST-01.toml"))
result = assess(note, cfg)
comparison = baseline(note, cfg)
```

El ejemplo supone que ya se cargó una nota en `note`. Los avisos muestran el código del protocolo seleccionado. Los archivos con parámetros desconocidos, intervalos inválidos o diagnósticos distintos de E11 se rechazan. Los criterios y los permisos de divulgación siguen definidos en el código.

**Límite de la comparación.** Las etiquetas suministradas corresponden a EST-01. Comparar otra configuración con ellas permite observar cambios, pero no valida la variante. Para incorporar otra enfermedad se necesitan criterios, extractores, controles de privacidad, avisos y pruebas con etiquetas propias.

## Instalación

Instala [uv](https://docs.astral.sh/uv/getting-started/installation/) y ejecuta los siguientes comandos en PowerShell desde la raíz del repositorio. El proyecto se probó con uv 0.10.12 y usa Python 3.12.10. Mantén `.python-version`, `pyproject.toml` y `uv.lock` juntos en el control de versiones.

El asistente usa únicamente la biblioteca estándar de Python. Black 26.3.1 se usa durante el desarrollo. Para evitar problemas de compatibilidad con Windows Application Control, la primera sincronización instala Black desde el código fuente. Necesitarás acceso al índice de paquetes para descargar las herramientas de compilación y los paquetes que falten en la caché.

```powershell
uv sync --locked
uv run --locked python --version
uv run --locked black --check src scripts tests
New-Item -ItemType Directory -Force data/raw | Out-Null
```

La demostración y las pruebas unitarias funcionan sin los archivos del estudio. Para la evaluación completa, guarda copias locales de `notas_clinicas.csv`, `etiquetas.csv` y `ejemplos_aceptacion.json` en `data/raw/`. Conserva los originales sin cambios. Si prefieres leerlos desde otra carpeta, asigna su ruta absoluta a `$env:EST01_DATA_DIR`. Ningún programa guarda informes de pacientes en disco.

## Demostración con datos ficticios

Después de la instalación, ejecuta la demostración desde la raíz del repositorio. Los tres casos ilustran una posible candidatura, una exclusión y una derivación a revisión. Los avisos aparecen en inglés y las citas reproducen literalmente el texto en español.

```powershell
$env:PYTHONPATH = "$PWD\src"
uv run --locked python -X utf8 -m scripts.demo
```

### Defensa del Build Day

La [demostración de la defensa](scripts/defense.py) ejecuta el asistente sobre dos notas sintéticas y compara la decisión observada con la que se espera según el protocolo. No lee archivos de pacientes.

```powershell
$env:PYTHONPATH = "$PWD\src"
uv run --locked python -X utf8 -m scripts.defense
```

**Un error que todavía se puede reproducir**

> Paciente de 58 años. HbA1c 8,4 %. VFG estimada 72 mL/min. No usa insulina. No participa en otros estudios clínicos. DM2 desde hace ocho años.

El protocolo indica `candidato`, pero el asistente devuelve `revisar`. Reconoce la diabetes tipo 2 y asigna E11. Para estimar la antigüedad del diagnóstico busca un mes y un año. No convierte «desde hace ocho años» en una duración, de modo que deja ese criterio en `sin_info`. Esto genera una revisión adicional.

**Una falsa candidatura que se corrigió**

En el segundo caso, la persona ya no participa en otros estudios, pero terminó uno hace dos meses. La versión `18b1a8e` devolvía `candidato`. La versión actual reconoce la participación dentro de los últimos seis meses y devuelve `no_candidato`. La negación en presente y el antecedente reciente son compatibles.

**¿Por qué debe decidir el equipo médico?** Una cita puede ser literal y omitir otro antecedente que cambia la decisión. El profesional debe contrastar el aviso con la nota completa, verificar la cronología, aclarar las dudas y confirmar la elegibilidad según el protocolo. Los aciertos en una muestra de desarrollo no garantizan el mismo desempeño ante otra forma de redactar.

## Ejecución

En cada sesión nueva de PowerShell, configura `PYTHONPATH` antes de ejecutar las pruebas, el análisis exploratorio y la evaluación.

```powershell
$env:PYTHONPATH = "$PWD\src"
uv run --locked python -m unittest discover -s tests -v
uv run --locked python -m scripts.explore
uv run --locked python -m scripts.evaluate
```

Para ejecutar por separado las [pruebas unitarias y de integración](wiki/wiki/testing.md), conserva el mismo valor de `PYTHONPATH` y elige el comando correspondiente.

```powershell
uv run --locked python -m unittest discover -s tests/unit -v
uv run --locked python -m unittest discover -s tests/integration -v
```

Las pruebas unitarias usan datos sintéticos. Las de integración se omiten cuando faltan los archivos locales que necesitan. El análisis exploratorio y la evaluación requieren ambos archivos CSV. La prueba de aceptación también requiere el archivo JSON.

## Costo y rendimiento local

**Costo por servicios externos durante la evaluación: $0 CLP.** El asistente no necesita API de pago, alojamiento en la nube ni una base de datos externa. La ejecución consume CPU, memoria y electricidad del equipo local. No se estimaron los costos de hardware, conectividad, mantenimiento ni revisión clínica.

Para repetir la [medición](scripts/benchmark.py), configura la ruta de los datos como se indica en la instalación. Solo se necesita `notas_clinicas.csv`.

```powershell
$env:PYTHONPATH = "$PWD\src"
uv run --locked python -m scripts.benchmark
```

En una ejecución local con Python 3.12.10, se procesaron las 60 notas una vez para preparar el entorno y luego se midieron 20 pasadas completas. Cada medición incluye la evaluación de los siete criterios y la validación del informe en memoria. Se excluyen el inicio de Python, la lectura del CSV y la impresión de resultados.

| Indicador | Resultado observado |
| --- | ---: |
| Tiempo medio por nota | 0,373 ms |
| Mediana por nota | 0,367 ms |
| Percentil 95 por nota | 0,424 ms |
| Tiempo medio por lote de 60 notas | 22,411 ms |
| Rendimiento secuencial | 2.677 notas/s |

El percentil 95 corresponde al valor en la posición 1.140 de los 1.200 tiempos ordenados de menor a mayor. Se repitieron las mismas 60 notas. El rendimiento depende del equipo, de su carga y de la longitud de los textos.

## Análisis exploratorio

El análisis muestra únicamente resultados agregados. Examina el orden de las secciones, la frecuencia con que detecta expresiones clínicas y la concordancia entre el resultado de referencia y las etiquetas de cada criterio. Detectar una expresión por sí solo no demuestra que el asistente la haya interpretado correctamente.

Las 60 notas corresponden a 60 pacientes y seis médicos. De ellas, 56 contienen los cuatro encabezados principales. Todas conservan el orden relativo de los encabezados presentes. Como cada paciente aparece una sola vez, no es posible comparar consultas sucesivas.

| Similitud media de Jaccard | Mismo médico | Médicos distintos |
| --- | ---: | ---: |
| Secuencias normalizadas de tres palabras presentes en al menos tres notas | 54,60 % | 55,31 % |
| Nueve frases opcionales seleccionadas en esta muestra | 22,05 % | 22,96 % |

En cada prueba unilateral se reasignaron las notas a los médicos 9.999 veces, conservando el tamaño de cada grupo y usando la semilla 42. Ninguna comparación mostró mayor similitud entre notas del mismo médico. Estos resultados se limitan a la muestra sintética. Las 30 notas etiquetadas participaron en la exploración.

## Privacidad de los informes

Usa `eligibility.privacy.local_report` para generar el informe médico local. Evita serializar los registros originales, guardar el texto de las notas en registros de ejecución o enviar informes a un modelo. El informe contiene un código de paciente e información clínica sensible.

Los avisos usan frases predefinidas y nombres de criterios para indicar qué información falta o qué motiva la exclusión. Una lista independiente limita las citas textuales permitidas. El sistema bloquea el informe si una cita incumple esas restricciones o si la decisión contradice los hallazgos. Esta comprobación no garantiza que la interpretación clínica sea correcta.

El proyecto no integra modelos de lenguaje ni gestiona el consentimiento. Mantén el procesamiento en el entorno local. Cualquier tratamiento externo futuro requeriría un diseño específico y la verificación previa del permiso del paciente. Ocultar los identificadores no sustituye ese permiso.

## Evaluación local de la elegibilidad

El programa de evaluación solo muestra resultados agregados. Una aplicación local puede generar un informe sensible en memoria a partir de una fila validada, representada aquí por `row`.

```python
from eligibility.models import NoteRecord
from eligibility.privacy import local_report
from eligibility.rules import assess

note = NoteRecord(**row)
result = assess(note)
report = local_report(note, result)
```

### Revisión médica y privacidad

Antes de evaluar los criterios, ambos métodos ocultan los campos de contacto reconocidos, los correos electrónicos, los teléfonos chilenos y los RUT que coinciden con los patrones previstos. La nota original se conserva localmente para comprobar las citas. Los nombres que aparecen fuera de los campos reconocidos pueden pasar inadvertidos. Un filtro independiente limita las citas del informe a expresiones clínicas permitidas. El prototipo se diseñó para los datos ficticios del desafío.

El aviso distingue los requisitos de inclusión cumplidos, las exclusiones descartadas, los motivos de exclusión, los datos pendientes y los criterios que no corresponden. La aplicación que muestra el informe debe registrar cada acción del médico de forma explícita. Generar el informe por sí solo no registra una lectura.

```python
from eligibility.review import record_action

# Registrar la lectura solo cuando el médico abra el informe.
record_action(note, result, "viewed")
# Si acepta evaluar al paciente, usar "accepted_for_evaluation". Si lo descarta, usar "dismissed".
```

El prototipo admite un solo usuario y guarda la fecha y hora UTC, el código del estudio, el código del paciente y la acción en `data/processed/reviews.csv`. Git ignora este archivo confidencial. Se supone una evaluación por paciente y estudio. El sistema no autentica al usuario. Las acciones del médico no modifican la clasificación inicial. El sistema no contacta al paciente.

## Uso de inteligencia artificial

Se utilizó OpenAI Codex para revisar la entrega, redactar los avisos, ocultar datos personales, implementar el registro de acciones médicas, preparar pruebas de regresión y verificar la documentación y los resultados. El [resumen de la entrega](SUBMISSION.md) detalla las comprobaciones y correcciones. La evaluación se ejecuta localmente en Python, sin llamadas a modelos ni costos de API.

## Interpretación de los criterios

La Norma Técnica N.º 231 suministrada con el estudio define los códigos de sexo biológico 1 (hombre) y 2 (mujer). Ambos se configuran en `StudyConfig`. En el protocolo ficticio, el criterio de embarazo no se aplica a personas con código 1 ni a mayores de 50 años. Si la edad no permite descartar el criterio y el código es desconocido, su aplicabilidad queda pendiente.

**Codificación CIE-10.** El campo `report["findings"]["diagnostico"]["icd10"]` contiene `E11` cuando se identifica diabetes tipo 2 en el paciente. El asistente reconoce la descripción completa, `DM2`, `DM tipo 2` y `E11`. Si solo se menciona el diagnóstico, el código puede estar presente aunque falte la fecha. Si el diagnóstico tiene menos de un año, se conserva E11 y el requisito de antigüedad queda en `no_cumple`. Una referencia familiar o una negación reconocida no justifican asignar E11.

La **regla simple de referencia** evalúa la edad, el tipo de diabetes explícito y la HbA1c. Descarta el caso si se incumple un requisito conocido y solicita revisión si faltan datos necesarios. El **asistente** considera además la antigüedad del diagnóstico, el embarazo cuando corresponde, la función renal, el uso de insulina y la participación en otro estudio.

Una causa confirmada de exclusión tiene prioridad sobre la falta de información. La fecha de referencia es el 16 de diciembre de 2026. Si solo se conocen el mes y el año y coinciden con el límite del plazo, el criterio queda pendiente porque se desconoce el día exacto.

El asistente agrupa valores numéricos equivalentes y menciones repetidas de insulina con el mismo significado. Si reconoce datos contradictorios, solicita revisión salvo que otro hallazgo ya determine la exclusión.

### Resultados en las 30 notas etiquetadas

La **exactitud** mide la proporción de decisiones que coinciden con la clase de referencia. La **precisión** indica cuántas alertas de candidatura fueron correctas. La **sensibilidad** indica cuántos de los candidatos de referencia se identificaron.

| Método | Exactitud | Precisión de las alertas | Sensibilidad para detectar candidatos |
| --- | ---: | ---: | ---: |
| Regla simple | 17/30 (56,7 %) | 10/23 (43,5 %) | 10/10 |
| Asistente con siete criterios | 30/30 (100 %) | 10/10 (100 %) | 10/10 |

El asistente acertó los 210 estados individuales de los criterios. En las 60 notas identificó 20 posibles candidatos, descartó 28 casos y derivó 12 a revisión. Solo 30 notas tienen etiquetas de referencia.

Estos resultados corresponden al desarrollo del sistema. La muestra ficticia sigue una estructura muy uniforme y se utilizó durante la exploración. Las expresiones nuevas, los antecedentes históricos y las negaciones que no cubren las reglas pueden causar errores. No se realizó una validación externa.

### Análisis de errores por criterio

El [evaluador](scripts/evaluate.py) compara los cuatro estados posibles. Las dos últimas columnas describen las etiquetas de referencia y se incluyen en el total de 30 por fila.

| Criterio | Aciertos | Errores | No aplica | Sin información |
| --- | ---: | ---: | ---: | ---: |
| Edad | 30/30 | 0 | 0 | 0 |
| Diagnóstico y antigüedad | 30/30 | 0 | 0 | 1 |
| HbA1c | 30/30 | 0 | 0 | 1 |
| Embarazo | 30/30 | 0 | 22 | 1 |
| Función renal | 30/30 | 0 | 0 | 1 |
| Insulina | 30/30 | 0 | 0 | 1 |
| Participación en otro estudio | 30/30 | 0 | 0 | 1 |

La cobertura varía aunque todos los criterios tengan la misma exactitud. En embarazo, 22 casos no requerían evaluación y uno carecía de información. Solo siete permitían comprobar una interpretación positiva o negativa. Las etiquetas evalúan los estados de elegibilidad. La codificación E11 se verifica por separado con [pruebas sintéticas](tests/unit/test_build_day.py).

### Pruebas de redacción y contexto

En dos experimentos locales se sustituyó una expresión a la vez en las 30 notas etiquetadas, sin cambiar las etiquetas de referencia. En el segundo experimento solo cambiaron las 29 notas que contenían un valor de HbA1c. No se guardaron las versiones modificadas.

| Cambio de redacción | Exactitud anterior | Exactitud actual | Candidatos detectados antes → después |
| --- | ---: | ---: | ---: |
| Edad sin mención del sexo | 17/30 | 30/30 | 0/10 → 10/10 |
| HbA1c escrita con palabras y sin el símbolo % | 18/30 | 30/30 | 0/10 → 10/10 |

Estas pruebas reutilizan la muestra de desarrollo y comprueban dos variantes del protocolo. Las [pruebas con datos sintéticos](tests/unit/test_robustness.py) también cubren tratamientos suspendidos, antecedentes familiares, negaciones y afirmaciones contradictorias.

El asistente interpreta el contexto mediante expresiones conocidas dentro de cada enunciado. Puede equivocarse ante cambios de sujeto, cronologías complejas o medicamentos desconocidos. Una prescripción pasada por sí sola no aclara el uso actual. Si una negación aparece junto a otra mención de insulina que el asistente no logra interpretar, el caso pasa a revisión salvo que ya exista otra causa de exclusión. Un fármaco mencionado solo por su nombre, sin la palabra «insulina», puede pasar inadvertido.

El programa distingue las alertas de candidatura de las derivaciones a revisión. Entre las notas etiquetadas, el asistente derivó 6 de 30 a revisión y la regla simple derivó 1 de 30. Ambos métodos identificaron a los diez candidatos de referencia. Si no hay alertas de candidatura, la precisión queda indefinida.

### Tres errores observados en la regla simple

La regla simple clasificó como candidatos a ocho personas que debían quedar excluidas y a cinco que requerían revisión. El asistente coincidió con todas las etiquetas disponibles. Estos tres ejemplos explican las diferencias.

1. **Uso actual de insulina.** Dos casos superaron la evaluación inicial pese a usar insulina. El asistente reconoció el tratamiento activo como motivo de exclusión.
2. **Diagnóstico reciente.** Dos casos cumplían el requisito de tipo de diabetes, pero el diagnóstico tenía menos de un año. El asistente comparó el mes del diagnóstico con el plazo mínimo.
3. **Función renal desconocida.** La regla simple emitió una alerta de candidatura en un caso sin datos renales. El asistente mantuvo el criterio sin resolver y solicitó revisión.
