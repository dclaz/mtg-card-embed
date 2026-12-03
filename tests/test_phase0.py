from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from card_embeddings.answer_key import DEFAULT_SCHEMA_PATH, validate_answer_key_rows
from card_embeddings.cache import encode_fixture_cache, publish_test_cache
from card_embeddings.encoder import EncoderConfig
from card_embeddings.fixtures import load_corpus, load_question_bank, render_inventory
from card_embeddings.pipeline import run_fixture_pipeline

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "fixtures" / "test_corpus" / "corpus.json"
BANK = ROOT / "fixtures" / "test_corpus" / "answer_key.jsonl"
APPROVAL = ROOT / "fixtures" / "test_corpus" / "fixture_approval.json"
EXPECTED_SCORES = ROOT / "fixtures" / "test_corpus" / "expected_scores.json"


def run_cli(args: list[str], *, hashseed: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    for key in (
        "OPENROUTER_API_KEY",
        "VOYAGE_API_KEY",
        "HF_TOKEN",
        "HUGGING_FACE_HUB_TOKEN",
    ):
        env.pop(key, None)
    env["PYTHONHASHSEED"] = hashseed
    env["CUDA_VISIBLE_DEVICES"] = ""
    return subprocess.run(
        [sys.executable, "-m", "card_embeddings", *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def clean_fixture_run(work_dir: Path, *, hashseed: str = "11") -> subprocess.CompletedProcess[str]:
    result = run_cli(
        [
            "fixture-run",
            "--corpus",
            str(CORPUS),
            "--bank",
            str(BANK),
            "--work-dir",
            str(work_dir),
            "--shard-size",
            "4",
        ],
        hashseed=hashseed,
    )
    assert result.returncode == 0, result.stderr
    return result


def make_cache(tmp_path: Path) -> tuple[Path, list[dict], EncoderConfig]:
    corpus = load_corpus(CORPUS)
    inventory = render_inventory(corpus)
    config = EncoderConfig()
    cache_dir = tmp_path / "cache"
    encode_fixture_cache(
        cache_dir=cache_dir,
        inventory=inventory,
        config=config,
        shard_size=4,
    )
    return cache_dir, inventory, config


def publish(cache_dir: Path, out_dir: Path, inventory: list[dict], config: EncoderConfig) -> None:
    publish_test_cache(
        cache_dir=cache_dir,
        out_dir=out_dir,
        inventory=inventory,
        config=config,
        shard_size=4,
    )


def test_answer_key_and_expected_score_oracle_are_valid() -> None:
    corpus = load_corpus(CORPUS)
    rows = load_question_bank(BANK)
    report = validate_answer_key_rows(rows, corpus, DEFAULT_SCHEMA_PATH)
    assert report["item_count"] == 4
    assert {item["item_id"] for item in report["items"]} == {
        "FIX-Q01",
        "FIX-Q02",
        "FIX-Q03",
        "FIX-Q04",
    }

    expected = json.loads(EXPECTED_SCORES.read_text())
    assert expected["encoder_config_hash"] == EncoderConfig().config_hash
    assert set(expected["items"]) == {row["item_id"] for row in rows}
    assert any(item["score"] == 1.0 for item in expected["items"].values())
    approval = json.loads(APPROVAL.read_text())
    assert approval["row_sha256"] == {
        item["item_id"]: item["row_sha256"] for item in report["items"]
    }


def test_answer_key_validator_rejects_bad_evidence_and_nonunique_candidates(
    tmp_path: Path,
) -> None:
    import copy

    from card_embeddings.canonical import load_jsonl
    from card_embeddings.errors import ValidationError

    corpus = load_corpus(CORPUS)
    rows = load_question_bank(BANK)
    base = copy.deepcopy(rows[0])

    bad_hash = copy.deepcopy(base)
    bad_hash["anchor"]["evidence"][0]["raw_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="raw_sha256 mismatch"):
        validate_answer_key_rows([bad_hash], corpus)

    bad_span = copy.deepcopy(base)
    bad_span["anchor"]["evidence"][0]["span"]["end_byte"] = 10_000
    with pytest.raises(ValidationError, match="span"):
        validate_answer_key_rows([bad_span], corpus)

    bad_side = copy.deepcopy(base)
    bad_side["answer_side"] = "A"
    with pytest.raises(ValidationError, match="answer_side"):
        validate_answer_key_rows([bad_side], corpus)

    nonunique = copy.deepcopy(base)
    nonunique["candidate_a"]["normalized_value"] = nonunique["anchor"]["normalized_value"]
    with pytest.raises(ValidationError, match="exactly one candidate"):
        validate_answer_key_rows([nonunique], corpus)

    duplicate_item = copy.deepcopy(base)
    with pytest.raises(ValidationError, match="duplicate answer-key item_id"):
        validate_answer_key_rows([base, duplicate_item], corpus)

    duplicate_key_file = tmp_path / "duplicate-key.jsonl"
    duplicate_key_file.write_text('{"item_id":"x","item_id":"y"}\n')
    with pytest.raises(ValueError, match="duplicate JSON object key"):
        load_jsonl(duplicate_key_file)


def test_render_is_deterministic_and_matches_structured_contract() -> None:
    corpus = load_corpus(CORPUS)
    first = render_inventory(corpus)
    second = render_inventory(corpus)
    assert [item["document"] for item in first] == [item["document"] for item in second]
    assert [item["effective_bytes_sha256"] for item in first] == [
        item["effective_bytes_sha256"] for item in second
    ]

    row = next(item for item in first if item["key"]["id"] == "FIX-Q02-ANCHOR")
    assert row["document"] == (
        "GAME: Magic: The Gathering\n"
        "\n"
        "MANA COST: {1}{B}\n"
        "TYPE: Sorcery\n"
        "COMMANDER: colour identity B; cannot be your commander\n"
        "\n"
        "RULES TEXT:\n"
        "Destroy target creature.\n"
    )
    assert row["document"].endswith("\n") and not row["document"].endswith("\n\n")


def test_fixture_approval_cannot_open_benchmark_or_confirmation_gates() -> None:
    from card_embeddings.errors import GateClosed
    from card_embeddings.gates import gate_decision, open_benchmark_gate, open_confirmation_gate

    approval = json.loads(APPROVAL.read_text())
    required = approval["approved_item_ids"]
    assert gate_decision(
        gate="benchmark", approvals=approval, required_item_ids=required
    ).allowed is False
    assert gate_decision(
        gate="confirmation",
        approvals=approval,
        required_item_ids=required,
        decision_lock={"status": "locked", "approval_scope": "benchmark"},
    ).allowed is False
    with pytest.raises(GateClosed):
        open_benchmark_gate(approvals=approval, required_item_ids=required)
    with pytest.raises(GateClosed):
        open_confirmation_gate(
            approvals=approval,
            required_item_ids=required,
            decision_lock={"status": "locked", "approval_scope": "benchmark"},
        )


def test_encoder_is_deterministic_finite_nonzero_and_preserves_row_indices() -> None:
    from card_embeddings.encoder import encode_bytes, encode_rows

    config = EncoderConfig(width=32)
    payload = b"GAME: Magic: The Gathering\n\nRULES TEXT:\nDestroy target creature.\n"
    first = encode_bytes(payload, config)
    second = encode_bytes(payload, config)
    assert first.shape == (32,)
    assert first.tobytes() == second.tobytes()
    assert bool((first != 0).any())
    assert bool(__import__("numpy").isfinite(first).all())
    assert encode_bytes(payload + b"!", config).tobytes() != first.tobytes()

    rows = [
        {"row_index": index, "effective_bytes": payload + str(index).encode()}
        for index in range(6)
    ]
    shuffled = [rows[index] for index in (4, 0, 5, 2, 1, 3)]
    encoded = encode_rows(shuffled, config, batch_size=2)
    assert list(encoded.row_indices) == [4, 0, 5, 2, 1, 3]
    by_row = encoded.by_row_index()
    for row in rows:
        assert by_row[row["row_index"]].tobytes() == encode_bytes(
            row["effective_bytes"], config
        ).tobytes()


def test_clean_and_interrupted_resumed_runs_are_identical(tmp_path: Path) -> None:
    clean = tmp_path / "clean"
    resumed = tmp_path / "resumed"
    clean_result = clean_fixture_run(clean, hashseed="11")
    assert clean_result.returncode == 0

    interrupted = run_cli(
        [
            "fixture-run",
            "--corpus",
            str(CORPUS),
            "--bank",
            str(BANK),
            "--work-dir",
            str(resumed),
            "--shard-size",
            "4",
            "--interrupt-after-commit",
            "1",
        ],
        hashseed="22",
    )
    assert interrupted.returncode == 75, interrupted.stderr
    assert (resumed / "cache" / "committed" / "shard-000000").is_dir()
    assert not (resumed / "cache" / "committed" / "shard-000001").exists()
    staged = list((resumed / "cache" / "staging").glob("shard-000001-*"))
    assert len(staged) == 1
    assert not (resumed / "published").exists()
    interrupt_report = json.loads((resumed / "cache" / "interrupt_report.json").read_text())
    assert interrupt_report["committed_this_run"] == 1
    assert interrupt_report["staged_shard_index"] == 1

    resume_result = run_cli(
        [
            "fixture-run",
            "--corpus",
            str(CORPUS),
            "--bank",
            str(BANK),
            "--work-dir",
            str(resumed),
            "--shard-size",
            "4",
        ],
        hashseed="33",
    )
    assert resume_result.returncode == 0, resume_result.stderr
    resume_report = json.loads(resume_result.stdout)["encode_report"]
    assert resume_report["reused_shards"] == [0]
    assert resume_report["rebuilt_shards"] == [1, 2]
    assert resume_report["staged_ignored_shards"] == [1]
    assert list((resumed / "cache" / "staging").iterdir()) == []

    # Effective inputs, ordered face-key mappings, indexed vector bytes, and scores.
    assert (clean / "render" / "effective_inputs.jsonl").read_bytes() == (
        resumed / "render" / "effective_inputs.jsonl"
    ).read_bytes()
    assert (clean / "published" / "face_index.json").read_bytes() == (
        resumed / "published" / "face_index.json"
    ).read_bytes()
    assert (clean / "published" / "face_vectors.npy").read_bytes() == (
        resumed / "published" / "face_vectors.npy"
    ).read_bytes()
    assert (clean / "scores" / "scores.jsonl").read_bytes() == (
        resumed / "scores" / "scores.jsonl"
    ).read_bytes()
    assert (clean / "scores" / "score_summary.json").read_bytes() == (
        resumed / "scores" / "score_summary.json"
    ).read_bytes()

    summary = json.loads((resumed / "scores" / "score_summary.json").read_text())
    expected = json.loads(EXPECTED_SCORES.read_text())
    assert summary["test_only"] is True
    for item in summary["items"]:
        oracle = expected["items"][item["item_id"]]
        assert item["gap"] == pytest.approx(oracle["gap"], rel=0, abs=1e-12)
        assert item["score"] == oracle["score"]
        assert item["tie"] == oracle["tie"]
    assert next(item for item in summary["items"] if item["item_id"] == "FIX-Q04")[
        "score"
    ] == 1.0


@pytest.mark.parametrize("tamper", ["content", "config_hash", "input_hash"])
def test_corrupt_or_mismatched_shards_are_rejected_and_rebuilt(
    tmp_path: Path, tamper: str
) -> None:
    cache_dir, inventory, config = make_cache(tmp_path)
    reference = tmp_path / "reference"
    publish(cache_dir, reference, inventory, config)
    shard_dir = cache_dir / "committed" / "shard-000001"

    if tamper == "content":
        vectors_path = shard_dir / "vectors.f32"
        payload = bytearray(vectors_path.read_bytes())
        payload[0] ^= 0xFF
        vectors_path.write_bytes(bytes(payload))
    else:
        manifest_path = shard_dir / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        if tamper == "config_hash":
            manifest["encoder"]["config_hash"] = "0" * 64
        else:
            manifest["inputs"][0]["effective_bytes_sha256"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n")

    report = encode_fixture_cache(
        cache_dir=cache_dir,
        inventory=inventory,
        config=config,
        shard_size=4,
    )
    assert [item["shard_index"] for item in report["rejected_shards"]] == [1]
    assert 1 in report["rebuilt_shards"]
    assert report["reused_shards"] == [0, 2]
    assert any((cache_dir / "quarantine").iterdir())

    rebuilt = tmp_path / "rebuilt"
    publish(cache_dir, rebuilt, inventory, config)
    assert (reference / "face_vectors.npy").read_bytes() == (
        rebuilt / "face_vectors.npy"
    ).read_bytes()


def test_test_cache_lookup_preserves_order_and_repeated_keys(tmp_path: Path) -> None:
    cache_dir, inventory, config = make_cache(tmp_path)
    published = tmp_path / "published"
    publish(cache_dir, published, inventory, config)

    from card_embeddings.cache import open_test_cache

    cache = open_test_cache(published)
    keys = [cache.index[6]["face_key"], cache.index[0]["face_key"], cache.index[6]["face_key"], cache.index[3]["face_key"]]
    result = cache.lookup_face_keys(keys)
    assert result.shape == (4, cache.manifest["width"])
    for position, key in enumerate(keys):
        expected_row = next(item["row_index"] for item in cache.index if item["face_key"] == key)
        assert result[position].tobytes() == cache.vectors[expected_row].tobytes()
    assert result[0].tobytes() == result[2].tobytes()

    from card_embeddings.errors import ArtifactMismatch

    with pytest.raises(ArtifactMismatch):
        cache.lookup_face_keys(["authored_fixture:NOT-A-REAL-KEY:0"])


def test_production_publish_and_benchmark_score_reject_test_artifacts(
    tmp_path: Path,
) -> None:
    from card_embeddings.cache import publish_cache, publish_production
    from card_embeddings.errors import TestArtifactRejected
    from card_embeddings.scoring import score_benchmark

    clean = tmp_path / "clean"
    clean_fixture_run(clean, hashseed="44")
    cache_dir = clean / "cache"
    published = clean / "published"

    production_out = tmp_path / "production-cache"
    with pytest.raises(TestArtifactRejected):
        publish_production(cache_dir, production_out)
    assert not production_out.exists()
    with pytest.raises(TestArtifactRejected):
        publish_cache(
            cache_dir=cache_dir,
            out_dir=production_out,
            namespace="production",
        )
    assert not production_out.exists()

    score_out = tmp_path / "benchmark-scores"
    with pytest.raises(TestArtifactRejected):
        score_benchmark(
            bank_path=BANK,
            cache_dir=published,
            out_dir=score_out,
        )
    assert not score_out.exists()

    cli_score = run_cli(
        [
            "score",
            "--bank",
            str(tmp_path / "missing-benchmark-bank.jsonl"),
            "--cache-dir",
            str(published),
            "--out",
            str(score_out),
        ],
        hashseed="55",
    )
    assert cli_score.returncode == 2
    assert "TestArtifactRejected" in cli_score.stderr
    assert not score_out.exists()


def test_fixture_pipeline_uses_no_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def forbidden(*args, **kwargs):  # noqa: ANN002, ANN003
        raise AssertionError("network access attempted during fixture pipeline")

    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("VOYAGE_API_KEY", raising=False)

    result = run_fixture_pipeline(
        corpus_path=CORPUS,
        bank_path=BANK,
        work_dir=tmp_path / "offline",
        shard_size=4,
    )
    assert result["score_summary"]["test_only"] is True
    assert result["publish_manifest"]["test_only"] is True
    assert result["publish_manifest"]["provenance"] == "test_only"
