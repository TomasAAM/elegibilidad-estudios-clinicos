# Privacidad

Ambos métodos aplican el [filtro de datos de contacto](../../src/eligibility/redaction.py) antes de evaluar los criterios. Los nombres fuera de los campos reconocidos pueden quedar visibles en el texto procesado. Otro filtro independiente limita las citas del informe. El [registro de acciones médicas](../../src/eligibility/review.py) se guarda localmente en `data/processed/`. Este historial es confidencial y debe quedar fuera de la entrega.

Mantén los registros originales y los informes en el entorno local. No guardes el texto de las notas en registros de ejecución, no entregues identificadores a un modelo ni copies registros individuales en la documentación. Usa resultados agregados para las comparaciones.

El [módulo de informes](../../src/eligibility/privacy.py) comprueba que la nota y la evaluación correspondan al mismo registro, que el código de paciente tenga el formato esperado y que la decisión concuerde con los hallazgos. También verifica que las citas sean literales y estén permitidas. El informe sigue siendo sensible porque contiene información clínica y un código de paciente.

La lista de expresiones permitidas se mantiene por separado. Ampliar un patrón de extracción no autoriza por sí solo la divulgación de información adicional. El módulo verifica el resultado contra una copia inmutable de los hallazgos y redacta los avisos con nombres de criterios predefinidos. No autentica los hallazgos ni vuelve a interpretar la nota original. Superar estos controles no garantiza la validez clínica del resultado.

El sistema no envía datos a modelos ni gestiona el consentimiento. Al cambiar los patrones o el contenido de los informes, revisa las [pruebas con datos sintéticos](../../tests/unit/test_privacy.py) y las [pruebas con archivos locales](../../tests/integration/test_privacy.py).
