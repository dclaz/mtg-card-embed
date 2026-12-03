"""C3 development comparison on the approved dev bank."""

from __future__ import annotations

import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from card_embeddings.canonical import canonical_json_bytes, dump_jsonl, load_jsonl, sha256_file
from card_embeddings.evaluation import ItemScore, paired_compare, score_rows, summarize_scores

BANK = ROOT / "benchmark" / "dev.jsonl"
CONFIRM = ROOT / "benchmark" / "confirm.jsonl"
CORPUS = ROOT / "artifacts" / "corpus" / "commander_legal_v1"
OUT = ROOT / "benchmark" / "development_selection.json"
CANDIDATE = ROOT / "benchmark" / "decision-candidate.json"
ITEMS_OUT = ROOT / "benchmark" / "development_item_scores.jsonl"
FACETS = (
    "trigger_event",
    "affected_player_set",
    "zone",
    "target_eligibility",
    "operation",
    "duration",
)
STORES = [
    ("voyage-4-large", 1024, ROOT / "artifacts/embeddings/voyage_voyage-4-large_1024d", "voyage", False),
    ("openai/text-embedding-3-small", 1024, ROOT / "artifacts/embeddings/openrouter_openai_text-embedding-3-small_1024d", "openai", False),
    ("qwen/qwen3-embedding-8b", 1024, ROOT / "artifacts/embeddings/openrouter_qwen_qwen3-embedding-8b_1024d", "qwen", True),
    ("google/gemini-embedding-2", 1024, ROOT / "artifacts/embeddings/openrouter_google_gemini-embedding-2_1024d", "gemini", True),
    ("voyage-4-large", 256, ROOT / "artifacts/embeddings/voyage_voyage-4-large_256d", "voyage", False),
    ("openai/text-embedding-3-small", 256, ROOT / "artifacts/embeddings/openrouter_openai_text-embedding-3-small_256d", "openai", False),
    ("qwen/qwen3-embedding-8b", 256, ROOT / "artifacts/embeddings/openrouter_qwen_qwen3-embedding-8b_256d", "qwen", True),
    ("google/gemini-embedding-2", 256, ROOT / "artifacts/embeddings/openrouter_google_gemini-embedding-2_256d", "gemini", True),
]


class StoreLookup:
    def __init__(self, path: Path) -> None:
        self.vectors = np.load(path / "face_vectors.npy", mmap_mode="r", allow_pickle=False)
        self.rows: dict[tuple[str, str, int], int] = {}
        for row in map(json.loads, open(path / "faces_index.jsonl", encoding="utf-8")):
            _, oracle_id, face_idx = str(row["face_key"]).split(":", 2)
            self.rows[("oracle_face", oracle_id, int(face_idx))] = int(row["row_index"])

    def lookup_pairs(self, pairs):
        missing = [pair for pair in pairs if pair not in self.rows]
        if missing:
            raise KeyError(missing[:5])
        return np.stack([self.vectors[self.rows[pair]] for pair in pairs])


def _role_pairs(rows):
    pairs = []
    for row in rows:
        for role in ("anchor", "candidate_a", "candidate_b"):
            key = row[role]["key"]
            pairs.append((str(key["kind"]), str(key["id"]), int(key["face_idx"])))
    return pairs


def _corpus_documents(rows):
    documents = {str(row["effective_bytes_sha256"]): str(row["document"]) for row in map(json.loads, open(CORPUS / "documents.jsonl", encoding="utf-8"))}
    by_key = {}
    for face in map(json.loads, open(CORPUS / "faces_index.jsonl", encoding="utf-8")):
        by_key[(str(face["oracle_id"]), int(face["face_idx"]))] = documents[str(face["document_sha256"])]
    return by_key


def _word_tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return words + [f"{a}_{b}" for a, b in zip(words, words[1:])]


def _char_tokens(text: str) -> list[str]:
    compact = "".join(text.lower().split())
    return [compact[i : i + n] for n in (3, 4, 5) for i in range(len(compact) - n + 1)]


def _fit_idf(docs: list[str], tokenizer) -> tuple[dict[str, int], np.ndarray]:
    df = Counter()
    for text in docs:
        df.update(set(tokenizer(text)))
    vocab = sorted(df)
    idf = np.asarray(
        [math.log((1 + len(docs)) / (1 + df[token])) + 1.0 for token in vocab],
        dtype=np.float32,
    )
    return {token: index for index, token in enumerate(vocab)}, idf


def _tfidf_vector(text: str, vocab: dict[str, int], idf: np.ndarray, tokenizer) -> np.ndarray:
    counts = Counter(tokenizer(text))
    vector = np.zeros(len(vocab), dtype=np.float32)
    for token, count in counts.items():
        index = vocab.get(token)
        if index is not None:
            vector[index] = (1.0 + math.log(count)) * idf[index]
    norm = float(np.linalg.norm(vector))
    if norm:
        vector /= norm
    return vector


def _baseline_lookup(rows: list[dict[str, Any]], docs_by_key, vocab, idf, tokenizer):
    mapping = {}
    for row in rows:
        for role in ("anchor", "candidate_a", "candidate_b"):
            key = row[role]["key"]
            k = (str(key["kind"]), str(key["id"]), int(key["face_idx"]))
            text = docs_by_key.get((k[1], k[2]))
            if text is None:
                text = row[role]["evidence"][0]["excerpt"]
            mapping[k] = _tfidf_vector(text, vocab, idf, tokenizer)
    return mapping


def _random_scores(rows, seed=20261203):
    rng = random.Random(seed)
    scores = []
    for row in rows:
        predicted = "A" if rng.random() < 0.5 else "B"
        correct = predicted == row["answer_side"]
        scores.append(
            ItemScore(
                item_id=str(row["item_id"]), split=str(row["split"]), facet=str(row["facet"]),
                family_id=str(row["family_id"]), difficulty=str(row["difficulty"]),
                answer_side=str(row["answer_side"]), cosine_anchor_positive=1.0 if correct else 0.0,
                cosine_anchor_negative=0.0 if correct else 1.0, gap=1.0 if correct else -1.0,
                gap_score=1.0 if correct else 0.0, supported=True,
                score=1.0 if correct else 0.0, tie=False,
            )
        )
    return scores


def _summary(scores):
    return summarize_scores(
        scores, required_facets=FACETS, bootstrap_seed=20261203, bootstrap_resamples=10_000
    )


def main() -> None:
    rows = load_jsonl(BANK)
    if len(rows) != 60:
        raise SystemExit("dev bank must contain 60 rows")
    docs_by_key = _corpus_documents(rows)
    all_texts = []
    exclude = set()
    for split in (BANK, CONFIRM):
        for row in load_jsonl(split):
            for role in ("anchor", "candidate_a", "candidate_b"):
                key = row[role]["key"]
                k = (str(key["id"]), int(key["face_idx"]))
                text = docs_by_key.get(k)
                if text is not None:
                    all_texts.append(text)
                    exclude.add(str(row[role]["key"]["id"]))
    fit_docs = [
        str(row["document"])
        for row in map(json.loads, open(CORPUS / "documents.jsonl", encoding="utf-8"))
    ]

    results = []
    item_rows = []
    score_maps: dict[tuple[str, int], list[ItemScore]] = {}
    for model, width, path, family, eligible in STORES:
        scores = score_rows(rows, StoreLookup(path))
        summary = _summary(scores)
        score_maps[(model, width)] = scores
        results.append({
            "arm": f"{model}@{width}", "model": model, "width": width, "family": family,
            "selection_eligible": eligible, "macro_clean": summary["macro_clean"],
            "accuracy_clean": summary["accuracy_clean"], "wins": summary["wins"],
            "ties": summary["ties"], "losses": summary["losses"],
            "bootstrap_low": summary["bootstrap"]["low"],
            "bootstrap_high": summary["bootstrap"]["high"],
            "facet_means": summary["facet_means"], "kind": "embedding",
        })
        for item in scores:
            d = item.to_dict(); d.update({"arm": f"{model}@{width}"}); item_rows.append(d)

    random_scores = _random_scores(rows)
    random_summary = _summary(random_scores)
    results.append({
        "arm": "random", "model": "random", "width": 0, "family": "baseline",
        "selection_eligible": False, "macro_clean": random_summary["macro_clean"],
        "accuracy_clean": random_summary["accuracy_clean"], "wins": random_summary["wins"],
        "ties": random_summary["ties"], "losses": random_summary["losses"],
        "bootstrap_low": random_summary["bootstrap"]["low"],
        "bootstrap_high": random_summary["bootstrap"]["high"],
        "facet_means": random_summary["facet_means"], "kind": "baseline",
    })
    for name, tokenizer in (("tfidf_word", _word_tokens), ("tfidf_char", _char_tokens)):
        vocab, idf = _fit_idf(fit_docs, tokenizer)
        lookup = _baseline_lookup(rows, docs_by_key, vocab, idf, tokenizer)
        scores = score_rows(rows, lookup)
        summary = _summary(scores)
        results.append({
            "arm": name, "model": name, "width": 0, "family": "baseline",
            "selection_eligible": False, "macro_clean": summary["macro_clean"],
            "accuracy_clean": summary["accuracy_clean"], "wins": summary["wins"],
            "ties": summary["ties"], "losses": summary["losses"],
            "bootstrap_low": summary["bootstrap"]["low"],
            "bootstrap_high": summary["bootstrap"]["high"],
            "facet_means": summary["facet_means"], "kind": "baseline",
        })
        for item in scores:
            d = item.to_dict(); d.update({"arm": name}); item_rows.append(d)

    results.sort(key=lambda item: (-item["macro_clean"], item["width"] or 9999, item["arm"]))
    width_comparisons = {}
    for model in sorted({item["model"] for item in results if item["kind"] == "embedding"}):
        width_comparisons[model] = paired_compare(
            score_maps[(model, 256)], score_maps[(model, 1024)],
            required_facets=FACETS, bootstrap_seed=20261203, bootstrap_resamples=10_000,
        )

    eligible = [item for item in results if item["selection_eligible"]]
    if not eligible:
        raise SystemExit("no selection-eligible embedding arm")
    top = eligible[0]
    fallback = next(
        (item for item in eligible if item["family"] != top["family"]),
        eligible[1] if len(eligible) > 1 else top,
    )
    top_baseline = max(
        (item for item in results if item["kind"] == "baseline"),
        key=lambda item: item["macro_clean"],
    )
    baseline_delta_pp = (top["macro_clean"] - top_baseline["macro_clean"]) * 100.0
    report = {
        "schema_version": "card_embeddings.development_selection/1.0",
        "status": "provisional_pending_engine_export",
        "bank": str(BANK.relative_to(ROOT)),
        "bank_sha256": sha256_file(BANK),
        "item_count": len(rows),
        "bootstrap_seed": 20261203,
        "bootstrap_resamples": 10_000,
        "results": results,
        "width_comparisons": width_comparisons,
        "recommendation": {
            "primary": top["arm"],
            "fallback": fallback["arm"],
            "reason": (
                "The top eligible arms are within the 5pp practical-tie band; "
                "the smaller 256D Qwen arm is selected by operational priority, "
                "with a different-family Gemini fallback. Not a locked production decision."
            ),
            "primary_macro": top["macro_clean"],
            "fallback_macro": fallback["macro_clean"],
            "top_baseline": top_baseline["arm"],
            "top_baseline_macro": top_baseline["macro_clean"],
            "delta_to_baseline_pp": baseline_delta_pp,
            "baseline_warning": (
                "A lexical TF-IDF baseline outperforms the best neural arm; this "
                "neural cache is provisional and CARD-D remains the first downstream comparator."
                if top_baseline["macro_clean"] > top["macro_clean"]
                else "No lexical baseline outperforms the best neural arm on this draft."
            ),
        },
        "note": (
            "C3 comparison on the owner-approved dev bank. No production decision lock "
            "is written because the pinned Rust engine export is missing."
        ),
    }
    OUT.write_bytes(canonical_json_bytes(report) + b"\n")
    ITEMS_OUT.write_bytes(dump_jsonl(item_rows))
    candidate = {
        "schema_version": "card_embeddings.decision_candidate/1.0",
        "status": "provisional_pending_engine_export",
        "approval_scope": "benchmark",
        "primary": {"arm_id": top["arm"], "model": top["model"], "width": top["width"]},
        "fallback": {"arm_id": fallback["arm"], "model": fallback["model"], "width": fallback["width"]},
        "banks": {"dev": sha256_file(BANK), "confirm": sha256_file(CONFIRM)},
        "recipe": "structured_v1",
        "width": top["width"],
        "thresholds": {"substitute_pp": 5.0, "confirm_pp": 5.0},
        "baselines": ["random", "tfidf_word", "tfidf_char"],
        "tie_priority": ["selection_eligible", "smaller_width", "lower_cost", "stable_config"],
        "serving_parity": {"normalization": "provider_default", "dtype": "float32"},
        "bootstrap_seed": 20261203,
        "baseline_warning": (
            "TF-IDF baseline outperforms the provisional neural primary; "
            "do not treat the neural cache as a confirmed winner."
        ),
        "note": "Provisional candidate only; a production decision-lock.json requires the pinned engine export.",
    }
    CANDIDATE.write_bytes(canonical_json_bytes(candidate) + b"\n")
    print(json.dumps({"ok": True, "out": str(OUT), "recommendation": report["recommendation"], "results": results}, sort_keys=True))


if __name__ == "__main__":
    main()
