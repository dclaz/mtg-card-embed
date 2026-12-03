# EMB-1 Phase 1 benchmark draft

**Status:** `tentative_approved` — review issues 1–3 resolved and tentative approval carried forward.

## Current artefacts

- `calibration_cases_v2.md` — deconfounded authored calibration design for all 36 cases.
- `source_manifest.json` — pinned Scryfall sources plus the authored calibration source bank.
- `authored_calibration_source.json` — exact authored CAL-01–CAL-36 excerpts.
- `calibration.draft.jsonl` — 36 authored calibration rows before freeze.
- `calibration.jsonl` — frozen 36-row calibration bank matching the current review hashes.
- `review_log.jsonl` — 36 tentative approvals bound to the current row hashes.
- `review_amendments.json` — record of the three resolved review issues.
- `manifest.json` — tentative freeze manifest, rendering policy and hashes.
- `review_pack.1.md` — clean review format for all 36 CAL cases.
- `review_pack.1.reviewed.md` — original reviewed pack used for the tentative approval.
- `review_pack.draft.md` — generated 36-case review pack with full evidence.

All 36 calibration rows use `source_kind=authored_fixture`; the pinned Scryfall snapshot remains
available for development, confirmation and diagnostic corpus work. The downloaded Scryfall archive
lives under `artifacts/sources/` and is intentionally ignored by git.

## Resolved review issues

1. **CAL-21:** token definitions are reviewer-only referenced-object evidence and are not expanded
   by base recipes. The anchor remains `Create a Clue token.`
2. **Apostrophes:** CAL-31, CAL-33 and CAL-34 were normalised to straight apostrophes; their row
   hashes were regenerated.
3. **Rendering dependencies:** CAL-22 requires linked-face rendering; CAL-33 omits menace reminder
   text.

Any further row change invalidates the current review hashes and requires a fresh review.

## Validate the frozen bank

```bash
uv run --offline --locked --no-sync python -m card_embeddings benchmark-validate \
  --bank benchmark/calibration.jsonl \
  --source-manifest benchmark/source_manifest.json \
  --authored-source benchmark/authored_calibration_source.json
```

## Rebuild the draft and review pack

```bash
uv run --offline --locked --no-sync python scripts/build_phase1_draft.py
uv run --offline --locked --no-sync python scripts/build_review_pack.py
```

## Phase 1 audit and current checkpoint state

`phase1_audit.json` and `render_evidence.jsonl` are generated evidence, not approvals.
The audit checks the frozen manifest, bank/review-log/source hashes, exact
CAL-01–CAL-36 membership, review binding, split isolation, scored-split review
coverage and rendered evidence. It is deliberately conservative: the current
`tentative_owner_copilot_assisted` log cannot open C1.

```bash
uv run --offline --locked --no-sync python -m card_embeddings benchmark-audit \
  --benchmark-dir benchmark \
  --out benchmark/phase1_audit.json \
  --render-evidence benchmark/render_evidence.jsonl
```

Current result: **C1 blocked**. Structural validation passes for all 36 rows and
there are zero render defects, but final independent human approval and the
development/confirmation/diagnostics banks are still missing. The checkpoint log
is in `checkpoint_log.json`.

## Phase 2 public canaries

`public_canaries.json` contains 12 ordinary public card texts explicitly excluded
from benchmark construction. The default command is a dry run; it makes no network
request. A live Voyage run requires an explicit budget ceiling and `--enable-live`.

```bash
uv run --offline --locked --no-sync python -m card_embeddings canary
uv run --offline --locked --no-sync python -m card_embeddings canary --enable-live \
  --max-tokens 5000 --max-cost-usd 0.05 --usd-per-million-tokens 120
```

The live path fails closed without `VOYAGE_API_KEY`, writes each attempt to
`artifacts/provider/attempts.jsonl` before the request, charges reserved estimates
for timeouts/unknown outcomes, validates response indices/width/finite values and
requires two tranches to agree within the predeclared cosine tolerance.

## Phase 3 and Phase 5 scaffolding

- `evaluate` scores a frozen bank against a release-format cache and writes
  per-item scores plus a facet-macro summary with a family-cluster bootstrap.
  Confirmation scoring requires `decision-lock.json` and a human approval record.
- `decision-lock` builds and hash-binds the predeclared lock. It does not invent
  thresholds, baselines, bank hashes or configuration hashes.
- `verify-release` validates the immutable fp16 release cache, numeric
  `(card_def_id, face_idx)` index, engine export hash and recomputed dataset ID.

These stages are implemented and CPU-tested with fixture engine exports, but C3–C5
remain blocked on their real upstream inputs (dev/confirm banks, C2 budget approval,
a pinned Rust engine export and the selected configuration).

## Public Scryfall catalogue (exploratory)

`catalogue_summary.json` records a deterministic build of the pinned Oracle Cards
snapshot using `structured_v1`. It is a public exploratory catalogue, not an RL
release inventory, and it never assigns engine `(card_def_id, face_idx)` keys.

```bash
uv run --offline --locked --no-sync python -m card_embeddings catalogue-build \
  --source-manifest benchmark/source_manifest.json \
  --out artifacts/catalogue/scryfall_20261202_structured_v1 \
  --repo-root .
```

Current build: 42,796 faces across 39,404 Oracle IDs, including 36,785 card faces,
1,100 token faces, 89 emblem faces and 4,822 art-series faces. Tokens, emblems and
art series stay separate from cards via `component_kind`; paper availability and
Commander legality are recorded per face. Ten non-card faces use an explicit
`type_line_from_card_record` fallback and are marked in the manifest counts.

## Review-log to gate bridge

`approval-build` reformats the authoritative review log into the gate record used
by benchmark and confirmation scoring. It rejects tentative reviews, tool-assisted
reviews, stale row hashes, mismatched independent answers and empty reviewer IDs.

```bash
uv run --offline --locked --no-sync python -m card_embeddings approval-build \
  --bank benchmark/calibration.jsonl \
  --review-log benchmark/review_log.jsonl \
  --out artifacts/approvals/calibration.json
```

The current tentative log is rejected with
`CAL-01: tentative review cannot open the gate`.

## Commander-legal public embeddings (1024D)

The pinned public catalogue was filtered to `component_kind=card` and
`commander_legal=true`, then deduplicated by effective document bytes:

- 33,498 commander-legal card faces
- 32,652 unique Oracle IDs
- 33,175 unique rendered documents (323 duplicate faces share rows)
- 32,452 paper faces; paper-only filtering was **not** applied

Four stores are published under `artifacts/embeddings/` (ignored by git), each
with `face_vectors.npy` shape `[33175, 1024]` float32, `documents.jsonl`,
`faces_index.jsonl`, shard manifests and `manifest.json`:

| Model | Route | Cost |
|---|---|---:|
| `voyage-4-large` | direct Voyage | $0.3289 |
| `openai/text-embedding-3-small` | OpenRouter → OpenAI, fallbacks off | $0.0548 |
| `qwen/qwen3-embedding-8b` | OpenRouter → DeepInfra, fallbacks off | $0.0277 |
| `google/gemini-embedding-2` | OpenRouter → Google AI Studio, fallbacks off | $0.5626 |

Total charged: **$0.9741** of the $20 cap. Full details are in
`embeddings_summary.json`.

```bash
uv run --offline --locked --no-sync python -m card_embeddings verify-embeddings \
  --path artifacts/embeddings/voyage_voyage-4-large_1024d
```

Qwen and Gemini pass bulk canary parity at 1.0. Voyage and OpenAI each have one
bulk canary-parity outlier (Voyage Pacifism 0.99715; OpenAI Murder 0.99966) while
their other canaries are ~1.0, consistent with upstream nondeterminism. Those two
stores are marked `selection_eligible=false` in the summary pending a stricter
rerun; the vectors are retained unchanged.

Lookup by Oracle face key:

```python
import json
from pathlib import Path
import numpy as np

store = Path("artifacts/embeddings/voyage_voyage-4-large_1024d")
vectors = np.load(store / "face_vectors.npy", mmap_mode="r")
rows = {
    row["face_key"]: row["row_index"]
    for row in map(json.loads, open(store / "faces_index.jsonl", encoding="utf-8"))
}
vector = vectors[rows["oracle:<oracle_id>:0"]]
```

### 256D stores

Every provider returned true 256D vectors, so no fallback width was needed. The
256D stores use the same corpus and face index as the 1024D stores:

```text
artifacts/embeddings/voyage_voyage-4-large_256d
artifacts/embeddings/openrouter_openai_text-embedding-3-small_256d
artifacts/embeddings/openrouter_qwen_qwen3-embedding-8b_256d
artifacts/embeddings/openrouter_google_gemini-embedding-2_256d
```

Combined 256D + 1024D charged cost: **$1.9475** of $20. Qwen and Gemini pass
256D parity at 1.0; Voyage and OpenAI retain the same small single-document
parity outliers seen at 1024D and remain `selection_eligible=false` pending a
stricter rerun. `embeddings_summary.json` now lists all eight stores.

## Scored-bank drafts

The 36 calibration rows now have final owner approval. The scored banks are
machine-mined drafts and remain explicitly pending human review:

- `dev.draft.jsonl` — 60 rows, 8 clean + 2 trade-off per facet
- `confirm.draft.jsonl` — 36 rows, 5 clean + 1 trade-off per facet
- `diagnostics.draft.jsonl` — 24 synthetic minimal pairs
- `review_pack.dev_confirm.md` and `review_pack.diagnostics.md`
- `scored_drafts_manifest.json` and `diagnostics.draft.manifest.json`

They are **not** named `dev.jsonl`, `confirm.jsonl` or `diagnostics.jsonl`, and
no scored approval log exists. C1 therefore remains blocked. Promote them only
after human review, then create `scored_review_log.jsonl` and run
`benchmark-audit --require-passed`.

## Provisional dev evaluation (not a decision)

`provisional_dev_scores.json` scores the 60-row machine-mined dev draft against
all eight stores. The bank is **unreviewed**, so these numbers are exploratory
only and cannot open C3 or a decision lock.

| Model | 256D macro | 1024D macro |
|---|---:|---:|
| `qwen/qwen3-embedding-8b` | 0.7083 | 0.7083 |
| `voyage-4-large` | 0.6875 | 0.6667 |
| `openai/text-embedding-3-small` | 0.6458 | 0.6458 |
| `google/gemini-embedding-2` | 0.6458 | 0.6458 |

The 256-vs-1024 paired deltas are all within the bootstrap interval containing
zero; no width preference is justified yet. Qwen3-8B leads provisionally, but the
lead over Voyage is small and the bank must be reviewed before any selection.
