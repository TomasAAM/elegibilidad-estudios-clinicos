## [2026-12-19] refactor | Separate the screening package, scripts and tests

Created the repository wiki and documented data handling, rules and development results. Preserved the original study inputs locally. Shared CSV ingestion and evidence patterns now serve the package and tests.

All nine original tests passed before restructuring. All eleven passed afterward, including two new ingestion checks. Without local inputs, nine passed and two skipped. Both input directories produced identical evaluation output. Black checked twelve Python files. No clinical rule changes or new runtime dependencies.

## [2026-12-19] test | Separate unit and integration suites

Kept the test_ prefix and split discovery by input requirements. Nine unit tests and two integration tests passed independently and together. With inputs unavailable, only the two integration tests skipped. Updated the README and privacy links.

## [2026-12-19] chore | Organize the initial local history

Grouped the project into seven approved commits covering setup, ingestion, exploration, privacy, screening, evaluation and documentation. Tests accompany the features they exercise. Study files remain local.

## [2026-12-19] fix | P0 and P1 screening review

Separated report permissions from extraction, checked decision consistency, added criterion-specific notices and extended context and wording coverage. Both wording experiments matched 30/30 labeled outcomes. The original data retained 210/210 criterion matches. All 17 tests passed with inputs present. Without inputs only the two integration tests skipped. No model integration or new dependencies.

## [2026-12-19] refactor | Submission cleanup and synthetic demonstration

Removed unused model fallback fields, centralized N°231 codes and made finding maps read-only snapshots. The new demo runs three fictional cases without data files. A clean working-tree copy on Python 3.12.10 passed 18 unit tests with two integration skips without inputs. With local inputs all 20 passed, including the acceptance examples. Evaluation reproduced 30/30 outcomes and 210/210 criteria.

## [2026-12-19] chore | Lock development environment with uv

Pinned Python 3.12.10 and Black 26.3.1. Verified a fresh Git index checkout of the pending submission with uv 0.10.12, an empty cache and a new virtual environment. The demo and 18 unit tests ran without study inputs, with two integration skips. Pointing the checkout at local inputs passed 20 tests, 30 outcomes and 210 criteria. Black checked 20 Python files. No study files were copied.

## [2026-12-19] fix | Unresolved insulin references and submission checks

An unrecognized insulin mention alongside a denial now prevents clearance. The regression suite reproduces both false candidate cases and checks family history, past treatment, positive evidence and suppression of unresolved quotations. The first seven submission snapshots passed their respective suites with local study inputs, reaching 22 passing tests. Run the locked checks from the committed revision for final reproducibility verification.

## [2026-12-19] docs | Documentación del proyecto en español

Se tradujeron el README, el índice y las ocho páginas de la wiki. El [historial en español](historial.md) recoge las entradas anteriores sin modificar el registro original. Se conservaron los comandos, los identificadores y las rutas del proyecto.

## [2026-12-19] feat | Preparación del Build Day y análisis por criterio

Se mantuvo el alcance de EST-01 con umbrales configurables. Se incorporaron E11, abreviaturas, plazos relativos de participación, resultados por criterio y una medición local de rendimiento. Se reprodujo con datos sintéticos la falsa candidatura de la versión `18b1a8e` y se verificó la corrección. La demostración también explica una limitación vigente al interpretar la antigüedad en años escritos con palabras. Las 30 pruebas pasaron con los datos locales. Se conservaron 30/30 decisiones y 210/210 estados de referencia.

## [2026-12-19] refactor | Configuración del estudio en TOML

Se separaron los umbrales del protocolo y los códigos de la Norma Técnica N.º 231. La demostración, la evaluación y la medición de rendimiento aceptan variantes mediante `--study`. Se verificaron 35 pruebas con los archivos locales. La configuración original mantuvo 30/30 decisiones y 210/210 estados de referencia.

## [2026-12-19] chore | Remove unused directory placeholders

Setup creates only the study input directory. Removed the empty wiki source marker and kept private paths ignored. All 35 tests passed without skips.

## [2026-12-19] feat | Prepare EST-01 submission

Added pre-screening contact masking, grouped notices and explicit physician actions. Updated the submission summary, privacy guidance and benchmark. All 38 tests passed locally without skips. The labeled results remained 30/30 decisions and 210/210 criterion states. Private inputs and action history remain outside the submission.

## [2026-12-19] docs | Documentación de entrega en español

Se contrastaron los textos con el código y las pruebas. Se aclaró que el registro de acciones requiere una llamada explícita y que el prototipo no envía los avisos. Se conservó el registro original fuera del paquete de entrega.
