# Decisiones técnicas

## 19 de diciembre de 2026

- **Documentación.** La wiki se mantiene en el repositorio para revisar juntos los cambios de código y documentación. Los archivos originales del estudio se conservan intactos fuera de Git.
- **Organización.** Los programas ejecutables y las pruebas están separados del paquete importable. Un lector común evita discrepancias entre rutas y permite que las pruebas lean los datos sin importar programas de línea de comandos.
- **Entorno.** El proyecto usa uv con Python 3.12.10 y una versión fija de Black en el grupo de desarrollo. El asistente solo necesita la biblioteca estándar. El README indica cómo configurar `PYTHONPATH` para importar el código directamente desde el repositorio.
- **Compatibilidad con Windows.** Windows Application Control bloqueó una extensión compilada del paquete precompilado de Black. Por eso, solo Black se instala desde el código fuente. La instalación con las versiones fijadas funcionó en un entorno nuevo. La sincronización inicial necesita acceso a las herramientas de compilación.
- **Datos locales.** La carpeta con los archivos originales está excluida de Git. Por defecto se usan copias locales. Para trabajar con una sola fuente, configura `EST01_DATA_DIR` con la ruta de la carpeta original.
- **Evaluación.** Las reglas son deterministas y se ejecutan localmente. La falta de evidencia requiere revisión salvo que otro hallazgo ya descarte el caso. Ningún modelo recibe el texto de las notas.
- **Informes.** Las restricciones de divulgación son independientes de la extracción. Los avisos siguen el mismo orden de decisión y explican qué revisar sin insertar texto libre de la nota.
- **Métricas.** Se informa por separado la sensibilidad y el número de derivaciones a revisión. Un clasificador que derivara todos los casos a revisión cumpliría el requisito de no rechazar candidatos sin identificar a ninguno.
