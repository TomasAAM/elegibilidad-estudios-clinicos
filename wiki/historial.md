# Historial del proyecto

Esta página resume las principales etapas del desarrollo. Las cifras de pruebas corresponden a cada etapa.

## 19 de diciembre de 2026

### Separación del paquete, los programas y las pruebas

Se creó la wiki del repositorio y se documentaron el manejo de datos, las reglas y los resultados de desarrollo. Los archivos originales del estudio se conservaron localmente. El paquete y las pruebas pasaron a compartir la lectura de CSV y los patrones de evidencia.

Antes de la reorganización pasaron las nueve pruebas originales. Después pasaron once, incluidas dos nuevas pruebas de lectura de datos. Sin los archivos locales pasaron nueve y se omitieron dos. Ambas carpetas de entrada produjeron los mismos resultados. Black revisó doce archivos de Python. Se mantuvieron las reglas clínicas y las dependencias de ejecución.

### Separación de las pruebas unitarias y de integración

Se conservó el prefijo `test_` y se organizaron las pruebas según los archivos que requieren. Las nueve pruebas unitarias y las dos de integración pasaron tanto por separado como en conjunto. Sin los archivos del estudio se omitieron únicamente las dos de integración. Se actualizaron el README y los enlaces de privacidad.

### Organización del historial inicial de Git

Se agruparon los cambios en siete commits aprobados para la configuración, la lectura de datos, la exploración, la privacidad, la evaluación de elegibilidad, la medición del desempeño y la documentación. Cada funcionalidad se incluyó junto con sus pruebas. Los datos del estudio permanecieron en el equipo local.

### Revisión de prioridades P0 y P1

Se separaron los permisos de divulgación de los patrones de extracción, se verificó la coherencia de la decisión y se incorporaron avisos específicos por criterio. También se amplió la cobertura de expresiones y contextos. En ambos experimentos de redacción se acertaron los 30 resultados de referencia. En los datos originales se mantuvieron los 210 aciertos por criterio.

Con los archivos locales pasaron las 17 pruebas. Sin ellos solo se omitieron las dos de integración. No se incorporaron modelos ni dependencias nuevas.

### Preparación de la entrega y demostración con datos sintéticos

Se eliminaron los campos reservados para recurrir a modelos, se centralizaron los códigos de la Norma Técnica N.º 231 y se protegieron los hallazgos mediante copias de solo lectura. La demostración incorporó tres casos ficticios que funcionan sin los archivos del estudio.

En una copia limpia con Python 3.12.10 pasaron 18 pruebas unitarias y se omitieron dos de integración al faltar los archivos. Con los datos locales pasaron las 20 pruebas. Se reprodujeron los 30 resultados de referencia y los 210 estados de los criterios.

### Entorno de desarrollo reproducible con uv

Se fijaron Python 3.12.10 y Black 26.3.1. Se verificó una copia de los cambios pendientes obtenida desde un índice temporal de Git con uv 0.10.12, una caché vacía y un entorno virtual nuevo. La demostración y las 18 pruebas unitarias funcionaron sin los archivos del estudio. Se omitieron dos pruebas de integración.

Al indicar la ruta de los datos locales pasaron las 20 pruebas y se acertaron los 30 resultados y los 210 estados de los criterios. Black revisó 20 archivos de Python. No se copiaron archivos del estudio.

### Referencias ambiguas a la insulina y verificación de la entrega

Una mención de insulina sin interpretar junto a una negación impide dar por descartado el uso actual. Las pruebas de regresión reproducen los dos casos de falsas candidaturas y comprueban los antecedentes familiares, los tratamientos previos, el uso activo y la omisión de citas ambiguas en los informes.

Las primeras siete versiones de la entrega pasaron sus respectivas pruebas con los datos locales, hasta llegar a 22 pruebas aprobadas. Para verificar la reproducibilidad de la versión registrada en Git, sigue las [instrucciones de ejecución](../README.md#ejecución).

### Documentación en español

Se tradujeron el README, el índice y las ocho páginas de la wiki. Se conservaron los ejemplos ejecutables y se creó este historial en español para mantener intactas las entradas originales.

### Preparación de la entrega

Se incorporaron la codificación E11, la detección de estudios terminados recientemente, la configuración en TOML y la demostración de un error de interpretación de la antigüedad del diagnóstico. En la revisión final se ampliaron los avisos, se agregó el registro explícito de acciones médicas y se ocultaron los datos de contacto reconocidos antes de evaluar los criterios.

Pasaron las 38 pruebas con los archivos locales. En una extracción limpia del ZIP pasaron las 36 pruebas unitarias y se omitieron las dos de integración por falta de los datos privados. Ambas demostraciones funcionaron sin esos datos.
