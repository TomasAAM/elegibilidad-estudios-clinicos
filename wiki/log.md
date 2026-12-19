## [2026-12-19] refactor | Separate the screening package, scripts and tests

Created the repository wiki and documented data handling, rules and development results. Preserved the original study inputs locally. Shared CSV ingestion and evidence patterns now serve the package and tests.

All nine original tests passed before restructuring. All eleven passed afterward, including two new ingestion checks. Without local inputs, nine passed and two skipped. Both input directories produced identical evaluation output. Black checked twelve Python files. No clinical rule changes or new runtime dependencies.

## [2026-12-19] test | Separate unit and integration suites

Kept the test_ prefix and split discovery by input requirements. Nine unit tests and two integration tests passed independently and together. With inputs unavailable, only the two integration tests skipped. Updated the README and privacy links.

## [2026-12-19] chore | Organize the initial local history

Grouped the project into seven approved commits covering setup, ingestion, exploration, privacy, screening, evaluation and documentation. Tests accompany the features they exercise. Study files remain local.
