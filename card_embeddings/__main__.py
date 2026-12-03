"""Command-line interface for the Phase 0 offline pipeline."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from .answer_key import (
    DEFAULT_SCHEMA_PATH,
    validate_bank_file,
    validate_benchmark_rows,
)
from .cache import encode_fixture_cache, publish_cache, verify_test_cache
from .canary import dry_run_canary, load_canary_pack, run_canary
from .catalogue import build_catalogue_from_manifest
from .corpus import build_commander_corpus
from .embedding_store import (
    dry_run_embedding_job,
    run_embedding_job,
    verify_public_embeddings,
)
from .canonical import canonical_json_text
from .encoder import DEFAULT_WIDTH, EncoderConfig
from .evaluation import (
    DEFAULT_BOOTSTRAP_RESAMPLES,
    DEFAULT_BOOTSTRAP_SEED,
    build_decision_lock,
    load_decision_lock,
    score_rows,
    summarize_scores,
    write_decision_lock,
    write_evaluation,
)
from .errors import CardEmbeddingsError, GateClosed, Phase0Unavailable, SimulatedInterruption
from .fixtures import load_corpus, load_question_bank, render_inventory
from .gates import approval_from_review_log
from .phase1 import audit_phase1, write_phase1_report
from .provider import (
    AttemptLedger,
    OpenRouterClient,
    OpenRouterConfig,
    SpendCeiling,
    VoyageClient,
    VoyageConfig,
)
from .release import open_cache, verify_release
from .pipeline import prepare_fixture_corpus, run_fixture_pipeline
from .scoring import score_benchmark, score_test_bank
from .sources import (
    fetch_source,
    load_authored_sources,
    load_scryfall_sources,
    load_source_manifest,
    pin_local_file,
    write_source_manifest,
)


def _encoder_config(args: argparse.Namespace) -> EncoderConfig:
    return EncoderConfig(width=int(args.width))


def _emit(value: object) -> None:
    print(canonical_json_text(value))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m card_embeddings")
    subparsers = parser.add_subparsers(dest="command", required=True)

    fetch = subparsers.add_parser("fetch", help="pin an explicit source file or URL")
    fetch.add_argument("--path", help="pin an already-downloaded source file")
    fetch.add_argument("--url", help="explicit source URL to download")
    fetch.add_argument("--out", help="download destination")
    fetch.add_argument("--source-id", required=True)
    fetch.add_argument("--source-kind", required=True)
    fetch.add_argument("--manifest", help="append a pinned record to this manifest")
    fetch.add_argument("--provider-timestamp")
    fetch.add_argument("--retrieved-at")

    prepare = subparsers.add_parser("prepare", help="render a checked-in fixture corpus")
    prepare.add_argument("--corpus", required=True)
    prepare.add_argument("--out", required=True)

    draft = subparsers.add_parser(
        "benchmark-draft", help="Phase 1+ answer drafting (disabled offline)"
    )
    draft.add_argument("--out", required=False)

    validate = subparsers.add_parser(
        "benchmark-validate", help="validate a fixture or benchmark answer key"
    )
    validate.add_argument("--bank", required=True)
    validate.add_argument("--corpus")
    validate.add_argument("--source-manifest")
    validate.add_argument("--authored-source")
    validate.add_argument("--schema", default=str(DEFAULT_SCHEMA_PATH))
    validate.add_argument("--out")

    audit = subparsers.add_parser(
        "benchmark-audit", help="audit the frozen calibration bank and C1 gate"
    )
    audit.add_argument("--benchmark-dir", default="benchmark")
    audit.add_argument("--schema", default=str(DEFAULT_SCHEMA_PATH))
    audit.add_argument("--out")
    audit.add_argument("--render-evidence")
    audit.add_argument("--require-passed", action="store_true")

    canary = subparsers.add_parser(
        "canary", help="dry-run or run the Phase 2 public-text provider canary"
    )
    canary.add_argument("--pack", default="benchmark/public_canaries.json")
    canary.add_argument("--out")
    canary.add_argument("--ledger", default="artifacts/provider/attempts.jsonl")
    canary.add_argument("--backend", choices=["voyage", "openrouter"], default="voyage")
    canary.add_argument("--model", default=None)
    canary.add_argument("--width", type=int, default=1024)
    canary.add_argument("--batch-size", type=int, default=8)
    canary.add_argument("--request-dimensions", dest="request_dimensions", action="store_true", default=True)
    canary.add_argument("--no-request-dimensions", dest="request_dimensions", action="store_false")
    canary.add_argument("--provider-only", help="comma-separated OpenRouter provider slugs")
    canary.add_argument("--allow-fallbacks", dest="allow_fallbacks", action="store_true", default=True)
    canary.add_argument("--no-allow-fallbacks", dest="allow_fallbacks", action="store_false")
    canary.add_argument("--tranches", type=int, default=2)
    canary.add_argument("--repeat-cosine-min", type=float)
    canary.add_argument("--max-tokens", type=int)
    canary.add_argument("--max-cost-usd", type=float)
    canary.add_argument("--usd-per-million-tokens", type=float)
    canary.add_argument("--enable-live", action="store_true")

    approval = subparsers.add_parser(
        "approval-build", help="convert final human reviews into a gate approval record"
    )
    approval.add_argument("--bank", required=True)
    approval.add_argument("--review-log", required=True)
    approval.add_argument("--out", required=True)
    approval.add_argument("--namespace", default="production")

    embed = subparsers.add_parser(
        "embed-run", help="encode the commander-legal corpus into a resumable embedding store"
    )
    embed.add_argument("--corpus-dir", default="artifacts/corpus/commander_legal_v1")
    embed.add_argument("--out")
    embed.add_argument("--backend", choices=["voyage", "openrouter"], required=True)
    embed.add_argument("--model", required=True)
    embed.add_argument("--width", type=int, default=1024)
    embed.add_argument("--batch-size", type=int, default=32)
    embed.add_argument("--shard-size", type=int, default=256)
    embed.add_argument("--provider-only")
    embed.add_argument("--allow-fallbacks", dest="allow_fallbacks", action="store_true", default=True)
    embed.add_argument("--no-allow-fallbacks", dest="allow_fallbacks", action="store_false")
    embed.add_argument("--usd-per-million-tokens", type=float, required=True)
    embed.add_argument("--ledger", default="artifacts/embeddings/attempts.jsonl")
    embed.add_argument("--max-tokens", type=int, default=50_000_000)
    embed.add_argument("--max-cost-usd", type=float, default=20.0)
    embed.add_argument("--max-retries", type=int, default=5)
    embed.add_argument("--canary-report")
    embed.add_argument("--enable-live", action="store_true")

    verify_embed = subparsers.add_parser(
        "verify-embeddings", help="verify a published public embedding store"
    )
    verify_embed.add_argument("--path", required=True)
    verify_embed.add_argument("--strict-canary-parity", action="store_true")

    corpus = subparsers.add_parser(
        "corpus-build", help="filter commander-legal card faces from the public catalogue"
    )
    corpus.add_argument("--catalogue-dir", default="artifacts/catalogue/scryfall_20261202_structured_v1")
    corpus.add_argument("--out", required=True)
    corpus.add_argument("--paper-only", action="store_true")

    catalogue = subparsers.add_parser(
        "catalogue-build", help="build the deterministic public Scryfall catalogue"
    )
    catalogue.add_argument("--source-manifest", default="benchmark/source_manifest.json")
    catalogue.add_argument("--out", required=True)
    catalogue.add_argument("--repo-root", default=".")
    catalogue.add_argument("--max-bytes", type=int)

    evaluate = subparsers.add_parser(
        "evaluate", help="score a frozen bank against a release cache"
    )
    evaluate.add_argument("--bank", required=True)
    evaluate.add_argument("--cache", required=True)
    evaluate.add_argument("--out", required=True)
    evaluate.add_argument("--split", default="dev")
    evaluate.add_argument("--expected-bank-sha256")
    evaluate.add_argument("--expected-engine-hash")
    evaluate.add_argument("--expected-dataset-id")
    evaluate.add_argument("--decision-lock")
    evaluate.add_argument("--approvals")
    evaluate.add_argument("--fixture-cache", action="store_true")
    evaluate.add_argument("--bootstrap-seed", type=int, default=DEFAULT_BOOTSTRAP_SEED)
    evaluate.add_argument("--bootstrap-resamples", type=int, default=DEFAULT_BOOTSTRAP_RESAMPLES)
    evaluate.add_argument("--required-facets")

    lock = subparsers.add_parser(
        "decision-lock", help="build and validate decision-lock.json"
    )
    lock.add_argument("--input", required=True)
    lock.add_argument("--out", required=True)

    verify_release_cmd = subparsers.add_parser(
        "verify-release", help="verify an immutable release cache"
    )
    verify_release_cmd.add_argument("--cache", required=True)
    verify_release_cmd.add_argument("--expected-engine-hash")
    verify_release_cmd.add_argument("--expected-dataset-id")

    encode = subparsers.add_parser("encode", help="encode fixture inventory with resume")
    encode.add_argument("--corpus", required=True)
    encode.add_argument("--cache-dir", required=True)
    encode.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    encode.add_argument("--shard-size", type=int, default=4)
    encode.add_argument("--batch-size", type=int, default=4)
    encode.add_argument("--interrupt-after-commit", type=int, default=None)

    score = subparsers.add_parser("score", help="score fixtures or invoke the real guard")
    score.add_argument("--bank", required=True)
    score.add_argument("--cache-dir", required=True)
    score.add_argument("--out", required=True)
    score.add_argument("--corpus")
    score.add_argument("--test-only", action="store_true")

    publish = subparsers.add_parser("publish", help="publish a test namespace cache")
    publish.add_argument("--cache-dir", required=True)
    publish.add_argument("--out", required=True)
    publish.add_argument("--namespace", choices=["test", "production"], default="production")
    publish.add_argument("--corpus")
    publish.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    publish.add_argument("--shard-size", type=int, default=4)

    verify = subparsers.add_parser("verify", help="verify the test cache")
    verify.add_argument("--cache-dir", required=True)

    fixture_run = subparsers.add_parser(
        "fixture-run", help="run validate/render/encode/publish/score end to end"
    )
    fixture_run.add_argument("--corpus", required=True)
    fixture_run.add_argument("--bank", required=True)
    fixture_run.add_argument("--work-dir", required=True)
    fixture_run.add_argument("--schema", default=str(DEFAULT_SCHEMA_PATH))
    fixture_run.add_argument("--width", type=int, default=DEFAULT_WIDTH)
    fixture_run.add_argument("--shard-size", type=int, default=4)
    fixture_run.add_argument("--batch-size", type=int, default=4)
    fixture_run.add_argument("--interrupt-after-commit", type=int, default=None)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "fetch":
            if args.path:
                record = pin_local_file(
                    args.path,
                    source_id=args.source_id,
                    kind=args.source_kind,
                    url=args.url or Path(args.path).resolve().as_uri(),
                    retrieved_at_utc=args.retrieved_at,
                    provider_timestamp=args.provider_timestamp,
                )
            elif args.url and args.out:
                record = fetch_source(
                    args.url,
                    args.out,
                    source_id=args.source_id,
                    kind=args.source_kind,
                    provider_timestamp=args.provider_timestamp,
                    retrieved_at_utc=args.retrieved_at,
                )
            else:
                raise Phase0Unavailable(
                    "fetch requires --path or both --url and --out"
                )
            if args.manifest:
                manifest_path = Path(args.manifest)
                sources = (
                    load_source_manifest(manifest_path)["sources"]
                    if manifest_path.exists()
                    else []
                )
                sources.append(record)
                write_source_manifest(manifest_path, sources)
            _emit({"ok": True, **record})
            return 0
        if args.command == "benchmark-draft":
            raise Phase0Unavailable("question drafting is disabled in Phase 0")
        if args.command == "prepare":
            corpus = load_corpus(args.corpus)
            inventory = prepare_fixture_corpus(corpus_path=args.corpus, out_dir=args.out)
            _emit(
                {
                    "ok": True,
                    "source_id": corpus.source_id,
                    "row_count": len(inventory),
                    "out": str(Path(args.out)),
                }
            )
            return 0
        if args.command == "benchmark-validate":
            if args.corpus:
                corpus = load_corpus(args.corpus)
                report = validate_bank_file(args.bank, corpus, args.schema)
            elif args.source_manifest:
                rows = load_question_bank(args.bank)
                source_manifest = load_source_manifest(args.source_manifest)
                oracle_ids = {
                    str(row[role]["key"]["id"])
                    for row in rows
                    for role in ("anchor", "candidate_a", "candidate_b")
                    if row[role]["key"].get("kind") in {"oracle_face", "engine_face"}
                }
                sources: dict[str, dict[str, dict[str, str]]] = {}
                scryfall = next(
                    (
                        source
                        for source in source_manifest["sources"]
                        if source.get("kind") == "scryfall_oracle_cards"
                    ),
                    None,
                )
                if scryfall is None:
                    raise Phase0Unavailable(
                        "benchmark validation requires a pinned scryfall_oracle_cards source"
                    )
                sources.update(
                    load_scryfall_sources(
                        scryfall["path"],
                        source_id=scryfall["source_id"],
                        oracle_ids=oracle_ids or None,
                    )
                )
                if args.authored_source:
                    sources.update(load_authored_sources(args.authored_source))
                report = validate_benchmark_rows(rows, sources, args.schema)
            else:
                raise Phase0Unavailable(
                    "benchmark-validate requires --corpus or --source-manifest"
                )
            if args.out:
                from .canonical import atomic_write_json

                atomic_write_json(args.out, report)
            _emit({"ok": True, **report})
            return 0
        if args.command == "benchmark-audit":
            report = audit_phase1(
                benchmark_dir=args.benchmark_dir,
                schema_path=args.schema,
                require_passed=args.require_passed,
            )
            if args.out or args.render_evidence:
                write_phase1_report(
                    report=report,
                    out_path=args.out or Path(args.benchmark_dir) / "phase1_audit.json",
                    render_evidence_path=args.render_evidence,
                )
            _emit({"ok": report["status"] == "passed", **{k: v for k, v in report.items() if not k.startswith("_")}})
            return 0 if report["status"] == "passed" else 3
        if args.command == "canary":
            pack = load_canary_pack(args.pack)
            model = args.model or ("voyage-4-large" if args.backend == "voyage" else None)
            if not model:
                raise Phase0Unavailable("--model is required for OpenRouter")
            price = args.usd_per_million_tokens or 0.0
            if args.backend == "voyage":
                config = VoyageConfig(
                    model=model,
                    width=args.width,
                    batch_size=args.batch_size,
                    price_per_million_tokens=price,
                )
            else:
                config = OpenRouterConfig(
                    model=model,
                    width=args.width,
                    batch_size=args.batch_size,
                    price_per_million_tokens=price,
                    request_dimensions=args.request_dimensions,
                    provider_only=(
                        tuple(value.strip() for value in args.provider_only.split(",") if value.strip())
                        if args.provider_only
                        else None
                    ),
                    allow_fallbacks=args.allow_fallbacks,
                )
            if not args.enable_live:
                if not (args.max_tokens and args.max_cost_usd is not None and args.usd_per_million_tokens is not None):
                    ceiling = SpendCeiling(
                        max_tokens=1_000_000,
                        max_cost_usd=1.0,
                        usd_per_million_tokens=0.0,
                    )
                else:
                    ceiling = SpendCeiling(
                        max_tokens=args.max_tokens,
                        max_cost_usd=args.max_cost_usd,
                        usd_per_million_tokens=args.usd_per_million_tokens,
                    )
                _emit(dry_run_canary(pack=pack, config=config, ceiling=ceiling, tranches=args.tranches))
                return 0
            if not (args.max_tokens and args.max_cost_usd is not None and args.usd_per_million_tokens is not None):
                raise Phase0Unavailable(
                    "--enable-live requires --max-tokens, --max-cost-usd and "
                    "--usd-per-million-tokens"
                )
            if not args.out:
                raise Phase0Unavailable("--out is required for a live embedding run")
            ceiling = SpendCeiling(
                max_tokens=args.max_tokens,
                max_cost_usd=args.max_cost_usd,
                usd_per_million_tokens=args.usd_per_million_tokens,
            )
            ledger = AttemptLedger(args.ledger, ceiling)
            if args.backend == "voyage":
                client = VoyageClient(config=config, ledger=ledger)
            else:
                client = OpenRouterClient(config=config, ledger=ledger)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            safe_model = str(model).replace("/", "_")
            out_dir = args.out or f"artifacts/canaries/{args.backend}_{safe_model}_{args.width}d_{stamp}"
            report = run_canary(
                pack=pack,
                config=config,
                client=client,
                out_dir=out_dir,
                tranches=args.tranches,
                repeat_cosine_min=args.repeat_cosine_min,
            )
            _emit({"ok": report["status"] == "passed", **report})
            return 0 if report["status"] == "passed" else 1
        if args.command == "approval-build":
            from .canonical import load_jsonl

            record = approval_from_review_log(
                rows=load_jsonl(args.bank),
                reviews=load_jsonl(args.review_log),
                namespace=args.namespace,
            )
            from .canonical import atomic_write_json

            atomic_write_json(args.out, record)
            _emit({"ok": True, **record})
            return 0
        if args.command == "embed-run":
            if args.backend == "voyage":
                config = VoyageConfig(
                    model=args.model,
                    width=args.width,
                    batch_size=args.batch_size,
                    price_per_million_tokens=args.usd_per_million_tokens,
                )
            else:
                config = OpenRouterConfig(
                    model=args.model,
                    width=args.width,
                    batch_size=args.batch_size,
                    price_per_million_tokens=args.usd_per_million_tokens,
                    provider_only=(
                        tuple(value.strip() for value in args.provider_only.split(",") if value.strip())
                        if args.provider_only
                        else None
                    ),
                    allow_fallbacks=args.allow_fallbacks,
                )
            if not args.enable_live:
                _emit(
                    dry_run_embedding_job(
                        corpus_dir=args.corpus_dir,
                        config=config,
                        batch_size=args.batch_size,
                        shard_size=args.shard_size,
                    )
                )
                return 0
            if not args.out:
                raise Phase0Unavailable("--out is required for a live embedding run")
            ceiling = SpendCeiling(
                max_tokens=args.max_tokens,
                max_cost_usd=args.max_cost_usd,
                usd_per_million_tokens=args.usd_per_million_tokens,
            )
            ledger = AttemptLedger(args.ledger, ceiling)
            if args.backend == "voyage":
                client = VoyageClient(config=config, ledger=ledger)
            else:
                client = OpenRouterClient(config=config, ledger=ledger)
            manifest = run_embedding_job(
                corpus_dir=args.corpus_dir,
                out_dir=args.out,
                config=config,
                client=client,
                ledger=ledger,
                batch_size=args.batch_size,
                shard_size=args.shard_size,
                max_retries=args.max_retries,
                canary_report=args.canary_report,
            )
            _emit(
                {
                    "ok": True,
                    "embedding_id": manifest["embedding_id"],
                    "provider": manifest["provider"],
                    "model": manifest["model"],
                    "width": manifest["width"],
                    "shape": manifest["shape"],
                    "counts": manifest["counts"],
                    "canary_parity": manifest.get("canary_parity"),
                    "ledger": {
                        key: manifest["ledger"].get(key)
                        for key in ("attempt_count", "charged_tokens", "charged_cost_usd")
                    },
                }
            )
            return 0
        if args.command == "verify-embeddings":
            _emit(
                {
                    "ok": True,
                    **verify_public_embeddings(
                        args.path, strict_canary_parity=args.strict_canary_parity
                    ),
                }
            )
            return 0
        if args.command == "corpus-build":
            manifest = build_commander_corpus(
                catalogue_dir=args.catalogue_dir,
                out_dir=args.out,
                include_paper_only=args.paper_only,
            )
            _emit({"ok": True, **manifest})
            return 0
        if args.command == "catalogue-build":
            manifest = build_catalogue_from_manifest(
                source_manifest_path=args.source_manifest,
                out_dir=args.out,
                repo_root=args.repo_root,
                max_bytes=args.max_bytes,
            )
            _emit({"ok": True, **manifest})
            return 0
        if args.command == "evaluate":
            from .canonical import load_jsonl, sha256_file

            bank_hash = sha256_file(args.bank)
            if args.expected_bank_sha256 and args.expected_bank_sha256 != bank_hash:
                raise GateClosed("bank hash does not match the expected hash")
            if args.split == "confirm":
                if not args.decision_lock:
                    raise GateClosed("confirmation scoring requires decision-lock.json")
                lock = load_decision_lock(
                    args.decision_lock,
                    expected_bank_hashes={"confirm": bank_hash},
                )
                if not args.approvals:
                    raise GateClosed("confirmation scoring requires a human approval record")
                from .canonical import load_json

                approvals = load_json(args.approvals)
                from .gates import open_confirmation_gate

                required_ids = [str(row["item_id"]) for row in load_jsonl(args.bank)]
                open_confirmation_gate(
                    approvals=approvals,
                    required_item_ids=required_ids,
                    decision_lock=lock,
                )
            rows = [row for row in load_jsonl(args.bank) if row.get("split") == args.split]
            if not rows:
                raise ValidationError(f"bank has no rows for split {args.split!r}")
            cache = open_cache(
                args.cache,
                expected_engine_hash=args.expected_engine_hash,
                expected_dataset_id=args.expected_dataset_id,
                require_production=not args.fixture_cache,
            )
            scores = score_rows(rows, cache)
            required_facets = (
                tuple(value for value in args.required_facets.split(",") if value)
                if args.required_facets
                else None
            )
            summary = summarize_scores(
                scores,
                required_facets=required_facets,
                bootstrap_seed=args.bootstrap_seed,
                bootstrap_resamples=args.bootstrap_resamples,
            )
            write_evaluation(
                out_dir=args.out,
                scores=scores,
                summary=summary,
                bank_path=args.bank,
                cache_manifest=cache.manifest,
            )
            _emit({"ok": True, **summary})
            return 0
        if args.command == "decision-lock":
            from .canonical import load_json

            raw = load_json(args.input)
            lock = build_decision_lock(
                primary=raw["primary"],
                fallback=raw["fallback"],
                banks=raw["banks"],
                configs=raw["configs"],
                recipe=raw["recipe"],
                width=int(raw["width"]),
                thresholds=raw["thresholds"],
                baselines=raw["baselines"],
                tie_priority=raw["tie_priority"],
                serving_parity=raw["serving_parity"],
                bootstrap_seed=int(raw["bootstrap_seed"]),
                locked_at_utc=raw.get("locked_at_utc"),
            )
            write_decision_lock(args.out, lock)
            _emit({"ok": True, "lock_hash": lock["lock_hash"], "out": args.out})
            return 0
        if args.command == "verify-release":
            report = verify_release(
                args.cache,
                expected_engine_hash=args.expected_engine_hash,
                expected_dataset_id=args.expected_dataset_id,
            )
            _emit({"ok": True, **report})
            return 0
        if args.command == "encode":
            corp = load_corpus(args.corpus)
            inventory = render_inventory(corp)
            report = encode_fixture_cache(
                cache_dir=args.cache_dir,
                inventory=inventory,
                config=_encoder_config(args),
                shard_size=args.shard_size,
                batch_size=args.batch_size,
                interrupt_after_commit=args.interrupt_after_commit,
            )
            _emit({"ok": True, **report})
            return 0
        if args.command == "score":
            if args.test_only:
                rows = load_question_bank(args.bank)
                summary = score_test_bank(
                    rows=rows, cache_dir=args.cache_dir, out_dir=args.out
                )
                _emit({"ok": True, **summary})
                return 0
            score_benchmark(
                bank_path=args.bank, cache_dir=args.cache_dir, out_dir=args.out
            )
            return 0
        if args.command == "publish":
            inventory = None
            config = None
            if args.namespace == "test":
                if not args.corpus:
                    raise Phase0Unavailable("test publication requires --corpus")
                corpus = load_corpus(args.corpus)
                inventory = render_inventory(corpus)
                config = _encoder_config(args)
            manifest = publish_cache(
                cache_dir=args.cache_dir,
                out_dir=args.out,
                namespace=args.namespace,
                inventory=inventory,
                config=config,
                shard_size=args.shard_size,
            )
            _emit({"ok": True, **manifest})
            return 0
        if args.command == "verify":
            _emit({"ok": True, **verify_test_cache(args.cache_dir)})
            return 0
        if args.command == "fixture-run":
            result = run_fixture_pipeline(
                corpus_path=args.corpus,
                bank_path=args.bank,
                work_dir=args.work_dir,
                schema_path=args.schema,
                width=args.width,
                shard_size=args.shard_size,
                batch_size=args.batch_size,
                interrupt_after_commit=args.interrupt_after_commit,
            )
            _emit(
                {
                    "ok": True,
                    "work_dir": str(result["work_dir"]),
                    "validation": result["validation"],
                    "encode_report": result["encode_report"],
                    "publish_manifest": result["publish_manifest"],
                    "score_summary": result["score_summary"],
                }
            )
            return 0
        raise Phase0Unavailable(f"unhandled command: {args.command}")
    except SimulatedInterruption as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "interrupted": True,
                    "reason": str(exc),
                },
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 75
    except CardEmbeddingsError as exc:
        print(
            json.dumps(
                {"ok": False, "error": type(exc).__name__, "message": str(exc)},
                sort_keys=True,
            ),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
