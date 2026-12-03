from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from card_embeddings.canonical import canonical_json_bytes, load_json
from card_embeddings.engine import (
    EngineExportError,
    load_engine_export,
    render_engine_inventory,
)
from card_embeddings.errors import ArtifactMismatch, ValidationError
from card_embeddings.release import UnknownFaceKey
from card_embeddings.release import build_release_cache, open_cache, verify_release

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "fixtures" / "engine_export" / "engine_export.json"
DIM = 16


def _vectors(inventory):
    rows = []
    for item in inventory:
        digest = hashlib.sha256(item["document"].encode("utf-8")).digest()
        values = np.frombuffer(digest, dtype=np.uint8).astype(np.float64) + 1.0
        vector = np.resize(values, DIM)
        vector /= np.linalg.norm(vector)
        rows.append(vector)
    return np.stack(rows)


def _build(tmp_path: Path, *, name: str = "release"):
    export = load_engine_export(EXPORT)
    inventory = render_engine_inventory(export)
    out = tmp_path / name
    manifest = build_release_cache(
        inventory=inventory,
        vectors=_vectors(inventory),
        out_dir=out,
        encoder_manifest={"backend": "fixture", "config_hash": "fixture", "test_only": True},
        engine_export=export,
        recipe="structured_v1",
        namespace="fixture_release",
        test_only=True,
    )
    return export, inventory, out, manifest


def test_engine_export_covers_normal_linked_token_and_rules_less_faces() -> None:
    export = load_engine_export(EXPORT)
    assert len(export.faces) == 9
    assert len(export.required_faces) == 8
    assert export.linked_faces == (((1002, 0), (1002, 1)),)
    assert export.split_exclusions["rl_ood_card_def_ids"] == (1007,)
    inventory = render_engine_inventory(export)
    by_key = {(item["key"][0], item["key"][1]): item for item in inventory}
    assert "Whenever you attack, create a Food token." in by_key[(1002, 1)]["document"]
    assert "Sacrifice this token" in by_key[(1003, 0)]["document"]
    assert by_key[(1003, 0)]["kind"] == "token"
    assert "Basic Land - Plains" in by_key[(1004, 0)]["document"]
    assert "RULES TEXT" not in by_key[(1004, 0)]["document"]
    assert (1008, 0) not in by_key  # optional/reference face is not required


def test_engine_export_rejects_non_integer_ids(tmp_path: Path) -> None:
    raw = json.loads(EXPORT.read_text())
    raw["cards"][0]["card_def_id"] = "1001"
    bad = tmp_path / "bad.json"
    bad.write_bytes(canonical_json_bytes(raw) + b"\n")
    with pytest.raises(EngineExportError, match="must be an integer"):
        load_engine_export(bad)


def test_engine_export_rejects_hash_and_duplicate_key_tampering(tmp_path: Path) -> None:
    raw = json.loads(EXPORT.read_text())
    raw["cards"][0]["faces"][0]["canonical_rules"] = "Tampered."
    bad = tmp_path / "bad.json"
    bad.write_bytes(canonical_json_bytes(raw) + b"\n")
    with pytest.raises(EngineExportError, match="export_hash"):
        load_engine_export(bad)

    raw = json.loads(EXPORT.read_text())
    raw["cards"][1]["card_def_id"] = raw["cards"][0]["card_def_id"]
    raw["cards"][1]["faces"][0]["face_idx"] = raw["cards"][0]["faces"][0]["face_idx"]
    raw["export_hash"] = hashlib.sha256(
        canonical_json_bytes({k: v for k, v in raw.items() if k != "export_hash"})
    ).hexdigest()
    bad.write_bytes(canonical_json_bytes(raw) + b"\n")
    with pytest.raises(EngineExportError, match="duplicate"):
        load_engine_export(bad)


def test_release_cache_indexes_sorted_numeric_keys_and_deduplicates(tmp_path: Path) -> None:
    export, inventory, out, manifest = _build(tmp_path)
    assert manifest["counts"] == {
        "required_faces": 8,
        "unique_documents": 7,
        "duplicate_faces": 1,
    }
    index = np.load(out / "face_index.npy", allow_pickle=False)
    assert index.dtype == np.dtype("<i8") and index.shape == (8, 3)
    keys = [(int(row[0]), int(row[1])) for row in index]
    assert keys == sorted(keys)
    # Golden Echo A and B deliberately share one effective document row.
    rows_by_key = {(int(row[0]), int(row[1])): int(row[2]) for row in index}
    assert rows_by_key[(1005, 0)] == rows_by_key[(1006, 0)]


def test_release_cache_golden_lookup_uses_the_fp16_serving_path(tmp_path: Path) -> None:
    _, inventory, out, manifest = _build(tmp_path)
    cache = open_cache(out, require_production=False)
    assert cache.dataset_id == manifest["dataset_id"]
    assert cache.vectors.dtype == np.dtype("<f2")

    pairs = [(1001, 0), (1002, 0), (1002, 1), (1003, 0), (1004, 0), (1001, 0)]
    got = cache.lookup_pairs(pairs)
    assert got.shape == (len(pairs), DIM)
    # Repeated keys must return the same row.
    assert np.array_equal(np.asarray(got[0]), np.asarray(got[-1]))

    original = _vectors(inventory)
    normalized = original / np.linalg.norm(original, axis=1)[:, None]
    expected = normalized.astype("<f2")
    by_key = {(item["key"][0], item["key"][1]): position for position, item in enumerate(inventory)}
    for output_row, key in enumerate(pairs):
        assert np.array_equal(np.asarray(got[output_row]), expected[by_key[key]])

    empty = cache.lookup_pairs([])
    assert empty.shape == (0, DIM)


def test_release_cache_is_deterministic_and_refuses_overwrite(tmp_path: Path) -> None:
    _, _, first, manifest = _build(tmp_path, name="first")
    _, _, second, other = _build(tmp_path, name="second")
    assert manifest["dataset_id"] == other["dataset_id"]
    assert (first / "face_vectors.npy").read_bytes() == (second / "face_vectors.npy").read_bytes()

    export = load_engine_export(EXPORT)
    inventory = render_engine_inventory(export)
    with pytest.raises(ValidationError, match="refusing to overwrite"):
        build_release_cache(
            inventory=inventory,
            vectors=_vectors(inventory),
            out_dir=first,
            encoder_manifest={"backend": "fixture", "config_hash": "fixture", "test_only": True},
            engine_export=export,
            recipe="structured_v1",
            namespace="fixture_release",
            test_only=True,
        )


def test_release_requires_exactly_every_required_engine_face(tmp_path: Path) -> None:
    export = load_engine_export(EXPORT)
    inventory = render_engine_inventory(export)
    with pytest.raises(ValidationError, match="exactly the required engine faces"):
        build_release_cache(
            inventory=inventory[:-1],
            vectors=_vectors(inventory)[:-1],
            out_dir=tmp_path / "subset",
            encoder_manifest={"backend": "fixture", "config_hash": "fixture", "test_only": True},
            engine_export=export,
            recipe="structured_v1",
            namespace="fixture_release",
            test_only=True,
        )


def test_loader_rejects_a_tampered_dataset_id(tmp_path: Path) -> None:
    _, _, out, _ = _build(tmp_path)
    manifest = load_json(out / "manifest.json")
    manifest["dataset_id"] = "0" * 64
    (out / "manifest.json").write_bytes(canonical_json_bytes(manifest) + b"\n")
    with pytest.raises(ArtifactMismatch, match="does not match manifest content"):
        open_cache(out, require_production=False)


def test_production_namespace_rejects_test_only_artifacts(tmp_path: Path) -> None:
    export = load_engine_export(EXPORT)
    inventory = render_engine_inventory(export)
    with pytest.raises(ValidationError, match="production release cannot use test_only"):
        build_release_cache(
            inventory=inventory,
            vectors=_vectors(inventory),
            out_dir=tmp_path / "prod",
            encoder_manifest={"backend": "fixture", "config_hash": "fixture", "test_only": True},
            engine_export=export,
            recipe="structured_v1",
            namespace="production",
            test_only=True,
        )


def test_loader_rejects_wrong_engine_hash_dataset_and_checksum(tmp_path: Path) -> None:
    export, _, out, manifest = _build(tmp_path)
    with pytest.raises(ArtifactMismatch, match="engine export hash"):
        open_cache(out, expected_engine_hash="0" * 64, require_production=False)
    with pytest.raises(ArtifactMismatch, match="dataset ID"):
        open_cache(out, expected_dataset_id="0" * 64, require_production=False)

    (out / "face_vectors.npy").write_bytes(b"tampered")
    with pytest.raises(ArtifactMismatch, match="checksum"):
        open_cache(out, require_production=False)


def test_loader_rejects_fixture_cache_when_production_is_required(tmp_path: Path) -> None:
    _, _, out, _ = _build(tmp_path)
    with pytest.raises(ArtifactMismatch, match="not a production release"):
        open_cache(out)


def test_lookup_raises_typed_error_for_unknown_keys(tmp_path: Path) -> None:
    _, _, out, _ = _build(tmp_path)
    cache = open_cache(out, require_production=False)
    with pytest.raises(UnknownFaceKey, match=r"\(9999, 0\)"):
        cache.lookup_pairs([(1001, 0), (9999, 0)])
    with pytest.raises(ValidationError, match="equal length"):
        cache.lookup_faces([1001], [0, 1])


def test_manifest_binds_engine_recipe_and_serving_contract(tmp_path: Path) -> None:
    export, _, out, manifest = _build(tmp_path)
    on_disk = load_json(out / "manifest.json")
    assert on_disk == manifest
    assert on_disk["engine"]["export_hash"] == export.export_hash
    assert on_disk["engine"]["rules_cutoff"] == "2026-01-01"
    assert on_disk["recipe"] == "structured_v1"
    assert on_disk["serving"]["dtype"] == "float16"
    assert on_disk["serving"]["normalization"] == "l2"
    assert on_disk["engine"]["split_exclusions"]["rl_ood_card_def_ids"] == [1007]


def test_verify_release_requires_production_namespace(tmp_path: Path) -> None:
    _, _, out, _ = _build(tmp_path)
    with pytest.raises(ArtifactMismatch, match="not a production release"):
        verify_release(out)


def test_optional_engine_face_may_omit_renderable_text(tmp_path: Path) -> None:
    raw = json.loads(EXPORT.read_text())
    optional = raw["cards"][-1]["faces"][0]
    optional.pop("canonical_rules")
    optional.pop("type_line")
    raw["export_hash"] = hashlib.sha256(
        canonical_json_bytes({k: v for k, v in raw.items() if k != "export_hash"})
    ).hexdigest()
    path = tmp_path / "export.json"
    path.write_bytes(canonical_json_bytes(raw) + b"\n")
    export = load_engine_export(path)
    assert any(face.key == (1008, 0) and not face.required for face in export.faces)
