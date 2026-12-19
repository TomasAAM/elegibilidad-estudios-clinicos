# Decisions

## 2026-12-19

- Keep the wiki inside the repository so documentation and source changes can be reviewed together. Keep immutable source material out of Git.
- Separate scripts and tests from the importable package. A common reader avoids conflicting data paths and importing command-line code from tests.
- Use the standard library and a source checkout for execution. The README sets `PYTHONPATH` explicitly so setup requires no package installation.
- Keep original study materials in the ignored source directory. The default working inputs are local copies. Point `EST01_DATA_DIR` at the original directory to work from a single source.
- Preserve deterministic local screening. Missing evidence triggers review unless another finding already disqualifies the record. No model receives note text.
