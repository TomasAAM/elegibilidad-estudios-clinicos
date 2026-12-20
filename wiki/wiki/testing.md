# Pruebas

La entrega incluye 36 pruebas unitarias y dos de integración. Las [pruebas de revisión médica](../../tests/unit/test_review.py) verifican el contenido de los avisos, el ocultamiento de datos y el historial de acciones. Una prueba de robustez simula una falla del filtro de entrada para comprobar que el informe siga bloqueando citas no autorizadas. Sin los archivos locales del estudio, se omiten únicamente las dos pruebas de integración.

Ejecuta los [comandos de PowerShell](../../README.md#ejecución) desde la raíz del repositorio. Conserva el prefijo `test_` en los nombres de archivo y los archivos `__init__.py` para que `unittest` pueda detectar ambos conjuntos de pruebas.

- Las [pruebas unitarias](../../tests/unit/) usan datos sintéticos y archivos temporales para comprobar la lectura de CSV, los límites de las reglas y la privacidad. Deben funcionar sin los archivos del estudio.
- Las [pruebas de integración](../../tests/integration/) usan archivos locales. La prueba de privacidad requiere el CSV de notas. La prueba de elegibilidad también necesita las etiquetas de referencia y los ejemplos de aceptación. Verifica el proceso completo desde la entrada hasta el informe local.

Una prueba de integración omitida deja parte del proceso sin verificar. Revisa el número de omisiones antes de informar que la verificación fue completa. Si una prueba falla, no imprimas registros individuales.

Las [pruebas de robustez](../../tests/unit/test_robustness.py) cubren variantes de redacción, contexto, evidencia contradictoria, alteraciones de la decisión, cambios en la extracción y sensibilidad para detectar candidatos. También comprueban que una mención de insulina sin interpretar no permita aceptar una negación como concluyente.

En diciembre de 2026, las dos pruebas de redacción conservaron a los diez candidatos de referencia. Consulta las limitaciones en los [resultados de desarrollo](../../README.md#pruebas-de-redacción-y-contexto).

Las [pruebas de la defensa](../../tests/unit/test_build_day.py) comprueban la codificación CIE-10, la separación entre diagnóstico y antigüedad, el plazo de participación en otro estudio, el aislamiento de configuraciones y las métricas de rendimiento con un reloj simulado. La [demostración del Build Day](../../scripts/defense.py) compara la salida real con dos resultados esperados definidos para casos sintéticos. La [medición de rendimiento](../../scripts/benchmark.py) requiere las notas locales y solo imprime estadísticas agregadas.

Las [pruebas de configuración](../../tests/unit/test_config.py) verifican la lectura de fechas y códigos, el efecto de una variante en ambos métodos, el código del aviso y el rechazo de parámetros incompatibles. Las etiquetas de EST-01 solo validan los valores de referencia del estudio original.
