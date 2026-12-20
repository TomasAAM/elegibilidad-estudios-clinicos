# Arquitectura

1. **Lectura de datos.** El [módulo de entrada](../../src/eligibility/ingestion.py) lee los dos archivos CSV autorizados desde `data/raw/` o desde la carpeta indicada en `EST01_DATA_DIR`.
2. **Representación de los datos.** Los [modelos](../../src/eligibility/models.py) definen la nota local, la configuración del protocolo, los hallazgos y la decisión. Cada resultado conserva una copia de solo lectura de los hallazgos.
3. **Evaluación e informe.** Las [reglas](../../src/eligibility/rules.py) identifican la evidencia y combinan los siete hallazgos. Los [patrones de extracción](../../src/eligibility/patterns.py) son independientes de la [lista de citas permitidas](../../src/eligibility/privacy.py). Al generar el informe, el sistema verifica de nuevo la decisión y aplica las mismas reglas para explicar los motivos de exclusión.
4. **Análisis de resultados.** La [evaluación](../../scripts/evaluate.py) comprueba que cada identificador sea único en su archivo y que cada etiqueta tenga una nota correspondiente. Genera los informes en memoria y muestra resultados agregados. El [análisis exploratorio](../../scripts/explore.py) examina por separado la estructura de las notas y la coherencia de las etiquetas.

La regla simple y el asistente [ocultan los datos de contacto reconocidos](../../src/eligibility/redaction.py) antes de interpretar la nota. El análisis exploratorio se ejecuta por separado sobre los archivos originales locales.

La [demostración](../../scripts/demo.py) muestra tres casos ficticios sin leer archivos del estudio. La [función de registro](../../src/eligibility/review.py) requiere una llamada explícita por acción. Ni la demostración ni la evaluación registran lecturas o decisiones médicas automáticamente.

Ejecuta las [pruebas](../../tests/) con y sin los archivos locales para distinguir las verificaciones independientes de los datos de las pruebas de aceptación.
