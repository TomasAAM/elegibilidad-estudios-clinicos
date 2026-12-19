# Decisions

## 2026-12-19

- Keep the wiki inside the repository so documentation and source changes can be reviewed together. Keep immutable source material out of Git.
- Separate scripts and tests from the importable package. A common reader avoids conflicting data paths and importing command-line code from tests.
- Use uv with the Python 3.12.10 pin and locked Black development group. Runtime code uses the standard library. The README sets `PYTHONPATH` explicitly to import from the source checkout.
- Keep original study materials in the ignored source directory. The default working inputs are local copies. Point `EST01_DATA_DIR` at the original directory to work from a single source.
- Preserve deterministic local screening. Missing evidence triggers review unless another finding already disqualifies the record. No model receives note text.

Keep output permissions independent from extraction. Reuse decision precedence for notice consistency and show actionable reasons without interpolating source text. Report recall and review referrals separately because an all-review classifier can satisfy the no-rejection condition.

Build only Black from source because Windows Application Control blocked a compiled extension in the default wheel. The locked source build passed in a fresh environment. The initial sync requires access to build tools. Keep runtime dependencies empty.
