# AGENTS.md

## Scope

This repo builds and evaluates frozen MTG Commander card embeddings and publishes an offline cache. Follow `PLAN.md` and the companion `answer-key schema.json`. This file is a working guide; the plan defines the contracts and acceptance gates.

## Python workflow

- Use **uv** for Python environments, dependencies and commands. Do not install dependencies with bare `pip` or rely on a global Python environment.
- Use `uv sync --locked` to set up an existing locked project and `uv run --locked pytest` to run the test suite. For the offline checkpoint, run `uv run --offline --locked --no-sync pytest` after setup.
- Add dependencies with `uv add` only when needed. Keep `pyproject.toml` and `uv.lock` in sync. Keep the default setup CPU-only; model and hosted-provider dependencies must not be required for fixture tests.

## Start with Phase 0

- Implement the tiny offline fixture pipeline: render, validate, encode with a deterministic test encoder, resume, score in test mode, and look up vectors by synthetic face key.
- Prove that a fresh process reuses valid committed shards and rebuilds incomplete ones. Clean and resumed runs must produce identical indexed vector bytes and scores.
- Keep fixture artefacts explicitly `test_only` and separate from real benchmark and production outputs. The real scorer and publisher must reject them. Never treat a fixture approval as human sign-off.
- Do not fetch the corpus, call Voyage or OpenRouter, load model weights, modify the Rust engine or training harness, or publish a production cache in Phase 0. Stop at C0 unless asked to proceed.

## Working rules

- Keep changes small, deterministic and covered by tests. Use stable IDs and SHA-256 for persisted identities, not Python's `hash()`.
- Validate the answer key beyond JSON Schema: resolve roles, verify evidence bytes and hashes, and require exactly one matching candidate consistent with the answer side. Do not invent IDs, labels, approvals or results.
- Do not commit credentials, downloaded models, generated corpora or caches.
- At handoff, report the checkpoint status, exact test command and result, and any blocker. Do not mark a checkpoint passed without evidence.
