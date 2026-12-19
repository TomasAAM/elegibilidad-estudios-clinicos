# Arquitectura

1. **Lectura de datos.** El [módulo de entrada](../../src/eligibility/ingestion.py) lee los dos archivos CSV autorizados desde `data/raw/` o desde la carpeta indicada en `EST01_DATA_DIR`.
2. **Representación de los datos.** Los [modelos](../../src/eligibility/models.py) definen la nota local, la configuración del protocolo, los hallazgos y la decisión. Cada resultado conserva una copia de solo lectura de los hallazgos.
3. **Evaluación e informe.** Las [reglas](../../src/eligibility/rules.py) identifican la evidencia y combinan los siete hallazgos. Los [patrones de extracción](../../src/eligibility/patterns.py) son independientes de la [lista de citas permitidas](../../src/eligibility/privacy.py). Al generar el informe, el sistema verifica de nuevo la decisión y aplica las mismas reglas para explicar los motivos de exclusión.
4. **Análisis de resultados.** La [evaluación](../../scripts/evaluate.py) comprueba que cada identificador sea único en su archivo y que cada etiqueta tenga una nota correspondiente. Genera los informes en memoria y muestra resultados agregados. El [análisis exploratorio](../../scripts/explore.py) examina por separado la estructura de las notas y la coherencia de las etiquetas.

La [demostración](../../scripts/demo.py) sigue el mismo proceso para tres casos ficticios fijos sin leer archivos del estudio.

Ejecuta las [pruebas](../../tests/) con y sin los archivos locales para distinguir las verificaciones independientes de los datos de las pruebas de aceptación.
