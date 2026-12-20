# Project conventions

Use English for code, documentation and communication. Preserve the Spanish input schema, labels and matching vocabulary.

Read [the repository wiki](wiki/index.md) first and follow [its conventions](wiki/AGENTS.md). Maintain this wiki here only.

Before implementation, explain the plan and wait for approval. Explain statistical decisions before changing analysis. Flag new dependencies and consult Context7 before using external libraries.

Keep local study inputs and reports private. Never send them to a model or put them in logs, version control or the wiki. Use synthetic fixtures for new tests.

Keep ingestion, rules and reporting separate. Use typed Python, frozen configuration, NumPy-style public docstrings and Black formatting. Run the README checks and report any skipped tests.

Show the proposed Conventional Commit and wait for explicit approval before committing. Never push.
