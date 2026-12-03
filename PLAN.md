# EMB-1 agent handoff: frozen MTG Commander card embeddings

Select and publish a frozen rules-text cache before serious RL training. This work implements the Channel A portion of the training plan (§20.8, §24.1–24.3, §24.8–24.12). It does not implement a policy, learn a contrastive encoder, or claim to select the best gameplay representation. The eventual gameplay test remains CARD-D (primitives + structured features) vs CARD-E (same plus frozen text).

**Starting recommendation:** Qwen3-Embedding-0.6B at 512D is the reference configuration, not the winner. Compare it with Qwen3-Embedding-4B, text-only EmbeddingGemma 2 and Voyage `voyage-4-large`. For initial development on the small CPU machine, use CPU-only fixtures first and follow Phase 2 for the first optional real embedding smoke test. Screen on benchmark faces before paying to encode the catalogue. Preserve the winner’s highest evaluated source width as fp16 and expose one chosen serving width, ordinarily 512D. Encode the full release scope once. Retain the challenger’s configuration, benchmark outputs and reproducibility instructions; do not generate its full catalogue by default.

## Execution plan

**Start with Phase 0 only.** Phases 1 and 2 can proceed in parallel once Phase 0 passes. Phase 2 needs an approved live backend; Phase 3 needs both Phase 1 and a passing smoke test for each backend it uses. You can screen public data before the Rust export is ready, but do not lock a production candidate on provisional inputs. No full-catalogue encoding before confirmation.

| Phase | Checkpoint | Evidence to hand over |
|---|---|---|
| 0. Offline CPU pipeline | C0: reproducible end-to-end fixture run | Offline test results, clean/resumed outputs, rejection tests |
| 1. Corpus and question bank | C1: answers frozen and approved | Source manifest, hashed banks, human review log, render coverage audit |
| 2. First real encoder | C2: one backend passes smoke tests | Canary report, encoder manifest, budget and attempt ledger |
| 3. Development selection | C3: finalists and decision rule locked | Paired scores, shortlisting rationale, `decision-lock.json` |
| 4. Held-out confirmation | C4: one eligible configuration selected, or no winner | Confirmation report and selected configuration, if any |
| 5. Production cache | C5: Rust-keyed release passes verification | Immutable vectors, numeric index, manifest, loader verification |

At each checkpoint record `passed`, `blocked`, or `failed`, with the command and input/configuration hashes where applicable, the resulting evidence, and the next allowed action. A missing input is a blocker for the dependent phase, not permission to assume values or bypass the gate. The numbered technical specifications below define how to implement and test the phases; they are not a second roadmap.

### Phase 0: Prove the offline pipeline

**Build.** Implement the `card_embeddings` stage boundaries (§0). Use a tiny checked-in corpus, synthetic face keys and a deterministic `test_only` encoder. Exercise rendering, answer-key validation, encoding, scoring in test mode, publication to a test namespace, and ID-based lookup. Implement safe shard staging and resume now; keep it single-process and bounded on the small CPU machine. No CUDA, Rust export, model weights, secrets or network are needed.

**C0 passes when** an interrupted run resumes to the same effective inputs, indexed vector bytes and scores as a clean run, ignoring volatile timestamps. The real scorer and production publisher must reject `test_only` artefacts. A fixture approval must not satisfy the real benchmark gate. Hand over the commands and test results. Do not start a hosted adapter or bulk work until C0 passes.

### Phase 1: Prepare the corpus and freeze the answer key

**Build.** Pin the source snapshot (§1), implement the recipe renderer and golden tests (§2), and assemble the question bank (§3). Prepare a score-blind review pack for all 36 authored calibration cases and have a human review them independently. The validator checks evidence bytes, row hashes, split isolation and coverage without changing answers when a recipe omits evidence. Use the companion answer-key JSON Schema. Keep public face IDs separate from engine IDs.

**C1 passes when** all **36 current calibration rows** have human approval and the scored rows meet their own review and split requirements. Freeze the bank manifests and review logs. All calibration cases remain unscored. Until C1 passes, block live benchmark encoding and benchmark scoring from already cached vectors; public canaries in Phase 2 are allowed because they are not benchmark inputs.

### Phase 2: Integrate one real encoder

**Build.** Choose direct Voyage first if approved and available; otherwise choose OpenRouter if approved. Explicitly select one backend, not both. Make the first call only after budget and data approval. Use **8–16 approved, non-benchmark public-text inputs**. Check output width, response indexing, repeatability, supported settings and budget handling (§4.1). Never automatically switch provider or route.

**C2 passes when** the canaries produce correctly indexed, finite, nonzero vectors of the declared width, repeat within the predeclared tolerance, and retries and resume respect the spend limit. An unverified route or incompatible width cannot enter the matched screen as if it were eligible. If no backend is approved, leave live inference blocked and complete independent corpus/review work. No confirmation, second adapter or catalogue-wide encoding for this checkpoint.

### Phase 3: Screen on development data and lock the decision

**Build.** After C1 and C2, begin with a predeclared reviewed development subset on the same backend. Expand to the full development comparison under §5. Screen configurations on `structured_v1` at 512D, compare recipes on finalists at fixed width, then tune width. Optional semantics runs need trusted engine summaries but never gate the base path. Use the fixed question denominator and paired common-supported subset (§6); do not read confirmation during development. Treat hosted and local encoders as distinct configurations and leave unrun arms untested.

**C3 passes when** the comparison supports a justified primary and a releasable-in-principle fallback under the existing rules. Reconcile the engine-backed release rendering and inventory first: reuse only matching effective inputs; rerun affected finalist comparisons when they differ. Pin configs, wrappers, recipes, widths, bank hashes, thresholds, baselines, tie priority, serving-parity criteria and bootstrap seed in `decision-lock.json`. If the engine export is missing, show provisional development results but do not lock a production selection.

### Phase 4: Confirm exactly what was locked

**Run.** Explicitly invoke confirmation against `decision-lock.json`; verify bank and config hashes before reading rows. Apply the locked decision and serving-parity rules to the held-out results. No recipe, answer-key, width or threshold changes based on confirmation. The fallback can win only under the locked rules and the same gates.

**C4 passes when** the report shows which eligible option passed and why, with fixed-denominator and common-supported results plus critical-slice checks. If neither passes, report no preferred winner and do not bulk encode for release. A defect requiring material changes invalidates the run and calls for fresh confirmation rather than reopening the same set for tuning.

### Phase 5: Publish and verify the RL-ready cache

**Build.** Encode the selected configuration for the required engine inventory, reusing verified rows under the resume contract. Publish the immutable manifest, numeric index and fp16 serving artefacts (§7). Use the pinned Rust identity/canonical export and RL split manifests. Do not publish a public-catalogue prototype as RL-ready. The loader remains offline and does not embed at runtime.

**C5 passes when** every required engine key maps to the correct valid vector, split exclusions and hashes pass, the exact serialized serving path meets parity checks, and the normal/linked/generated golden lookup cases pass. Hand over the verification command and release report (§8). CARD-D vs CARD-E remains a downstream gameplay experiment, not part of EMB-1 release acceptance.

## 0. Repository boundary and execution order

Implement a small offline Python package, `card_embeddings`, with `fetch`, `prepare`, `benchmark-draft`, `benchmark-validate`, `encode`, `score`, `publish`, and `verify` subcommands (`python -m card_embeddings …`). Adapt paths to repo conventions but preserve stage boundaries. Each stage consumes explicit immutable inputs and emits a manifest; no implicit `latest` in build commands. Scoring, publishing from completed shards, verification and the runtime loader must work without the internet, model weights, a GPU or a hosted API key. Real `encode` runs must explicitly select a backend/configuration. No automatic GPU-to-hosted switch is allowed; hosted calls additionally require an explicit enable flag and spend/token ceiling.

**Resume contract.** Key work by SHA-256 of the effective provider input and a canonical encoder-configuration hash. Pin execution backend, model revision or hosted route, wrapper, requested and effective output width, inference precision where controllable, and vector-affecting transforms. The cache manifest also binds the ordered input inventory and face mapping separately. A completed shard is reusable only when its input/config hashes, row indices, expected width and content checksum match. Stage each shard, validate it and commit atomically; ignore or quarantine incomplete or mismatched shards rather than marking them complete. Persist the provider-attempt ledger before requests, enforce the budget across process restarts, and conservatively reserve the estimated charge/token allowance for any timed-out request with unknown outcome. A retry is a new budgeted attempt. Reconcile only from verified usage data; do not assume a timeout was free or claim exactly-once billing.

Represent fixture and production artefacts in disjoint namespaces and make their provenance explicit. Test gate behaviour without marking any real review or confirmation complete. Continue independent work where possible, but do not edit the engine or training harness to conceal missing upstream inputs. Do not invent IDs, approvals, labels, scores or an API budget.

## 1. Pin the corpus and resolve engine identity

1. Fetch the [Scryfall bulk index](https://scryfall.com/docs/api/bulk-data/all). Stream the **Oracle Cards** snapshot, detecting compression and parsing the actual payload format; do not assume JSON Lines; use **Default Cards** only to resolve missing printing IDs, component references or records. Do not crawl individual card endpoints. Store each archive, exact resolved URL, provider timestamp, retrieval time, byte count and SHA-256. Use [MTGJSON Keywords](https://mtgjson.com/downloads/all-files/) for glossary coverage and AllPrintings only if needed for candidate reminder snippets. Pin the [Wizards Comprehensive Rules](https://magic.wizards.com/en/rules) text snapshot for glossary review. Check applicable source/provider terms before redistributing source text or caches.
2. Produce an English public **catalogue** keyed by Oracle identity and ordered face index. Retain names/printing IDs in offline metadata only. Record paper availability and public Commander legality separately; keep nondeck components such as tokens/emblems separate from cards. Current bulk legality or Oracle wording is not a historical snapshot. Do not pretend that filtering release dates reconstructs an older rules cutoff.
3. Produce the **RL release inventory** from the pinned engine export, not from Scryfall legality. Engine export is authoritative for `(card_def_id, face_idx)`, support/certification, rules cutoff, face/ability semantics, and generated definitions. Include all faces required by the engine's declared RL scope, including tokens, both sides of split/transform/modal/adventure layouts, reference-only components needed for rendering, and OOD faces needed at evaluation. Report unsupported, ref-only and excluded definitions separately. Keep catalogue-only vectors optional and separate from the RL artifact.
4. Join explicit Oracle/face IDs first. Use printing/face mappings only as documented fallbacks; no fuzzy name joins. Store and review ambiguous joins, layout disagreements and raw Oracle drift. Render gameplay text from the engine’s pinned canonical text; fail on missing mandatory export data rather than importing conflicting contemporary rules. Until an engine export exists, a Scryfall-only experiment can use public IDs and reduced templates, but is **not** release-ready and does not qualify engine-aware strategies. If its data/templates differ, rerun relevant dev comparisons before locking a candidate.
5. Load the training plan’s Card/Primitive/Commander/Deck-OOD manifests before scoring configurations. Exclude RL-held-out cards and their close variants, held-out primitive-bearing cards and held-out commanders/held-out-deck-only material as required by the split contract from model-selection benchmarks and fitted statistics. Record explicit exclusion reasons and intersect IDs defensively after mapping. Computing frozen lookup vectors for held-out faces is permitted; using those faces to select an embedder, estimate scaling, or fit PCA is not. Benchmark confirmation is a separate **embedding** holdout, never the RL OOD split.

### 1.1 Rust dependencies

Start the renderer, question drafting and public-data screen with a pinned Scryfall snapshot; no Rust spec or inference is needed to construct text. The RL-ready cache does require a pinned engine identity and canonical card export: schema ID, export hash, rules cutoff, required face/generated-object keys, face mappings and the exact records used to render. Do not infer `face_idx` from public ordering. Validate a normal face, linked pair and token end to end. Reuse exploratory vectors only if effective input bytes and encoder configuration match; otherwise rerun affected finalist comparisons before lock.

An optional static ability summary is a separate export linked by identity-export hash. Require summary schema version, rules cutoff, payload hash, face/ability keys, canonical source hash and half-open byte spans, a complete inventory of source abilities, and per-ability `verified`, `partial` or `unsupported` coverage with gap reasons. Export functioning zones, triggers and conditions, chooser/target and player/object scope, explicit costs, ordered effects and qualifications (optionality, exceptions, timing). Never default a missing fact. No AST dump, engine opcodes, current legal targets, castability, hidden state or deck data goes into text. Missing semantics only blocks the optional challenger.

## 2. Deterministic face documents

EMB-1 owns the executable recipe. The modelling plan is motivation; the cache manifest pins the actual renderer and template.

| Recipe | Composition |
|---|---|
| `oracle_only_v1` | Normalised rules text alone. |
| `structured_v1` | Game line, blank line, face metadata, blank line, rules text block; reference for model screen. |
| `rules_type_v1` | Type plus the same rules block, no other metadata. |
| `enriched_v1` | Structured plus optional verified zone annotations, keyword and referenced-object blocks. |
| `structured_engine_semantics_v1` | Exact structured base plus the optional verified summary block below. |

### Compact example (`structured_v1`)

```text
GAME: Magic: The Gathering

MANA COST: {1}{B}
TYPE: Creature - Vampire
POWER/TOUGHNESS: 0/1
COMMANDER: colour identity B; cannot be your commander

RULES TEXT:
Whenever CARDNAME or another creature dies, target player loses 1 life and you gain 1 life.
```

### Enriched example (`enriched_v1`, authored fixture only)

```text
GAME: Magic: The Gathering

MANA COST: {2}{G}
TYPE: Creature - Elf Druid
POWER/TOUGHNESS: 2/2
COMMANDER: colour identity G; cannot be your commander

RULES TEXT:
ON THE BATTLEFIELD:
When CARDNAME enters, create a Treasure token.
FROM THE GRAVEYARD:
Flashback {4}{G}

KEYWORDS:
Flashback {4}{G}: You may cast this card from your graveyard by paying its flashback cost rather than its mana cost. If you paid that cost, exile the card instead of putting it anywhere else when it leaves the stack.

REFERENCED OBJECTS:
Treasure token: Artifact - Treasure. {T}, Sacrifice this: Add one mana of any color.
```

1. Render per engine face (or per pinned public face in exploratory mode). Mana cost, type and stats are face-level; colour identity and generic Commander eligibility are card-level, not a legality decision for a deck. Use WUBRG order or `colourless`. Required unknown metadata fails the affected recipe. Inapplicable object fields are omitted. Use `MANA COST: none` for known absent cost, not `{0}`. Applicable stats are `POWER/TOUGHNESS`, `LOYALTY`, then `DEFENSE`. Retain variables.
2. UTF-8 without BOM, NFC, LF only, no trailing spaces, exactly one final LF for non-empty text. Separate blocks by two LFs; omit empty blocks. Keep internal rules ordering, qualifiers, punctuation, mana symbols and numbers. Normalise type/subtype separator to ` - ` only on the type line. Replace self-references using verified source spans or reviewed hash-bound overrides only. Maintain approved semantic aliases such as `PARTNER`; do not blanket-replace names. Keep reminder text in base recipes and strip only verified equivalent spans in a separate ablation. Omit flavour, set, rarity, price, strategy and internal keys.
3. For enrichment, annotate verified functioning zones without reordering or repeating abilities. Unverified zones remain unheaded and logged. Single-zone labels are `ON THE BATTLEFIELD`, `FROM HAND`, `FROM THE GRAVEYARD`, `FROM EXILE`, `ON THE STACK`, `FROM THE COMMAND ZONE`; multi-zone uses `ZONES:` with manifest-pinned order. Include pinned, reviewed keyword glosses once per keyword/parameter and up to three directly referenced non-face objects, one definition per resolved key, first mention then ID. No recursion, guessed definitions, ability-word expansion or LLM paraphrase. Log cap hits and missing context; an unresolved required reference in an enabled production block must be fixed. Test linked-face context separately with a verified link, type, and first complete rules paragraph that fits.
4. Do not embed empty strings. Rules-less faces are valid with structural metadata but unsupported in Oracle-only; any structural fallback is its own named recipe, scored and confirmed as used. Unknown/face-down objects are not rules-less faces. Check provider input including wrappers. Over limit, remove `REFERENCED OBJECTS`, then `KEYWORDS`, then zone headings; never silently truncate rules. Log effective recipe and unsupported bases. Any unsupported required row blocks release of that recipe.
5. Hash rendered bytes, raw source, provider wrapper/settings, renderer and enrichment inputs. Reuse vectors only for byte-identical effective input in the same pinned encoder configuration and provider session identity; mappings stay independent. Persist per-role evidence mapping separately. Golden-test whitespace, no cost vs `{0}`, variable stats, no rules text, linked faces, tokens, missing enrichment, self and external references, and length fallback. Check hash repeatability under input shuffling.

### Optional engine-semantics recipe

Append `ENGINE SEMANTICS` after the complete structured text. Emit verified abilities only, sorted by source span and stable key. Fixed label order: `Ability`, `Zones`, `Trigger`, `Conditions`, `Choice`, `Target`, `Scope`, `Costs`, `Effects`; omit inapplicable labels. Use fixed phrase mappings from the typed summary; preserve role, effect order and qualifiers. If a necessary qualifier is missing or not faithfully renderable, omit that ability and record why. For no verified abilities, use the exact base bytes. If the combined text exceeds the provider limit, drop the entire summary, validate the base limit and record fallback. Keep export identity mismatches and unsupported schemas distinct: reject the semantics arm rather than falling back for every face. Record summary hash, coverage and effective recipe out of band. Do not expose engine facts as pure rules-text evidence.

### Golden semantics fixtures (CPU-only)

Start with two hand-checked cases: a verified Vampire ability that must be rendered faithfully, and the same face without verified semantics that must fall back **byte for byte** to `structured_v1`. Run both in CPU CI without Rust, network, GPU or embedding inference. The inputs below are authored test data, not a claim about the actual Rust export schema. Use the test adapter to construct the production renderer's canonical input; do not mock the renderer or reuse the renderer to create the expected output. Fixture keys are local to the test suite and must not enter the benchmark, calibration bank, or cache inventory.

### SEM-01: Verified Vampire summary

Pass the `face` through both recipes. Attach the `summary` to its face key, using the supplied source hash and UTF-8 byte span. The `expected` strings are literal byte oracles after JSON decoding and UTF-8 encoding, including every blank line and final LF. They may instead be stored verbatim as checked-in `.txt` snapshots. `Target` pins both the single-player domain and who chooses; `Effects` pins the affected player, the controller as beneficiary, and operation order. A renderer that changes life loss to damage, targets each opponent, or credits life gain to the target must fail the exact-byte assertion.

```json
{
  "face": {
    "card_def_id": 900001,
    "face_idx": 0,
    "mana_cost": "{1}{B}",
    "type_line": "Creature - Vampire",
    "power": "0",
    "toughness": "1",
    "colour_identity": "B",
    "commander_eligible": false,
    "canonical_rules": "Whenever Fixture Vampire or another creature dies, target player loses 1 life and you gain 1 life.",
    "self_reference_utf8_spans": [
      [
        9,
        24
      ]
    ]
  },
  "canonical_rules_sha256": "41449b71aa3ada9cd9e4bc7d9f4c690028d44702a9eb06dcebf51425f6385ce6",
  "summary": {
    "ability_key": "a0",
    "source_utf8_span": [
      0,
      98
    ],
    "coverage": "verified",
    "facts": {
      "kind": "triggered",
      "trigger": {
        "event": "dies",
        "subject": "self_or_another_creature"
      },
      "targets": [
        {
          "domain": "player",
          "count": 1,
          "chooser": "ability_controller"
        }
      ],
      "effects": [
        {
          "operation": "lose_life",
          "recipient": "target_0",
          "amount": 1
        },
        {
          "operation": "gain_life",
          "recipient": "ability_controller",
          "amount": 1
        }
      ]
    }
  },
  "expected": {
    "structured_v1": "GAME: Magic: The Gathering\n\nMANA COST: {1}{B}\nTYPE: Creature - Vampire\nPOWER/TOUGHNESS: 0/1\nCOMMANDER: colour identity B; cannot be your commander\n\nRULES TEXT:\nWhenever CARDNAME or another creature dies, target player loses 1 life and you gain 1 life.\n",
    "structured_engine_semantics_v1": "GAME: Magic: The Gathering\n\nMANA COST: {1}{B}\nTYPE: Creature - Vampire\nPOWER/TOUGHNESS: 0/1\nCOMMANDER: colour identity B; cannot be your commander\n\nRULES TEXT:\nWhenever CARDNAME or another creature dies, target player loses 1 life and you gain 1 life.\n\nENGINE SEMANTICS:\nAbility: triggered.\nTrigger: this creature or another creature dies.\nTarget: one player, chosen by the ability's controller.\nEffects: the target loses 1 life; then the ability's controller gains 1 life.\n",
    "without_verified_summary": "GAME: Magic: The Gathering\n\nMANA COST: {1}{B}\nTYPE: Creature - Vampire\nPOWER/TOUGHNESS: 0/1\nCOMMANDER: colour identity B; cannot be your commander\n\nRULES TEXT:\nWhenever CARDNAME or another creature dies, target player loses 1 life and you gain 1 life.\n"
  }
}
```

### SEM-02: No verified summary means no change

Reuse the face and the same `expected.without_verified_summary` oracle for each input below. Compare to the checked-in expected bytes **and** to the actual `structured_v1` render from SEM-01. Require the same SHA-256 for both effective inputs and no `ENGINE SEMANTICS:` header, no extra LF and no change in canonical rules.

| Variant | Change to SEM-01 input | Required provenance outcome |
|---|---|---|
| `absent` | Do not provide a summary for this face in an otherwise valid export. | No verified summary; base effective recipe. |
| `partial` | Change the summary coverage to `partial`; retain its known facts as a trap. | Partial summary omitted, with omission reason; base effective recipe. |
| `unsupported` | Change coverage to `unsupported` and provide an explicit unsupported reason, with no facts. | Unsupported summary omitted, with omission reason; base effective recipe. |

Check omission provenance separately from the input string. These per-face fallback tests do **not** make a mismatched identity-export hash or unrecognised summary schema eligible; those still reject the engine-enriched arm at input validation.

### Extend after the first two pass

- **SEM-03, mixed coverage:** two abilities, one verified and one partial. Preserve both in canonical rules, append only the verified one. Shuffle summary records and require the same output bytes in source order.
- **SEM-04, meaning contrasts:** paired fixtures for target versus non-targeting choice, `each opponent` versus one target player, sacrifice as cost versus sacrifice as effect, graveyard activation, and optional/conditional versus unconditional effects. Store expected bytes for each, not just forbidden-word checks.
- **SEM-05, length fallback:** use a deterministic fake provider length check where the full enriched input exceeds the limit, but the base fits. Assert exact base bytes and an over-limit reason; if even the base exceeds the limit, assert unsupported instead of truncation.
- **SEM-06, invalid linkage:** mismatched export identity or unrecognised schema must reject the semantics arm, not silently produce a base-only run. Confirm the independent base recipe still runs without the semantics export.

## 3. Question bank: what constitutes truth

Deliver `benchmark/{rubric.md,calibration.jsonl,dev.jsonl,confirm.jsonl,diagnostics.jsonl,review_log.jsonl,manifest.json}`. Calibration v2 is entirely authored fixtures; real-card rows elsewhere in development, confirmation and diagnostics contain pinned snapshot keys and verbatim evidence, not just the blueprint below. Authored fixtures use separate fixture IDs and exact authored evidence, never fabricated Oracle IDs. There are **36 authored calibration rows** (12 core minimal pairs, two per facet, plus 24 additional authored diversity rows, all unscored), **60 development rows** (8 clean + 2 trade-off per facet) and **36 confirmation rows** (5 clean + 1 trade-off per facet). Mine backup candidates before scoring. If a valid quota cannot be met, replace from a different family before freeze or document the shortfall and mark the comparison exploratory; do not invent cards or paper over missing slices.

For each item, ask “Which candidate matches this face’s [facet], for the cited ability?” The winner has the same normalized facet value; the loser demonstrably does not. A *clean* item keeps other salient factors reasonably comparable (operation, object, face type, wording overlap and extra abilities as applicable). Prefer positives with different wording and negatives with a deceptively similar surface form, but not where another semantic facet makes the negative an equally strong match: that is a *trade-off*. Do not demand identical cards or label overall play style. Be explicit whether the facet is the affected set, selection mechanism, origin or destination. `UNKNOWN`, multiple possible labels or an equivalent relevant clause elsewhere on the negative face are grounds to reject. Gold scope is the cited face plus authoritative linked context named in the question, independently of recipe. Record rendered evidence separately; an omission never changes the label. If two faces become identical under an ablation, record a representation collision/tie, never drop the row for that arm.

### Core calibration: 12 authored minimal-pair specifications (CAL-01 through CAL-12)

CAL-01–12 are authored minimal pairs. Use the exact anchor, candidate A and candidate B texts in the case-by-case reviewer checklist; do not source substitute real cards. The answer letters below fix the positive side. Keep other salient properties comparable except where the tested property requires a necessary wording difference.

| ID | Ask which candidate matches the anchor on… | Anchor and positive must share… | Hard negative must instead have… |
|---|---|---|---|
| CAL-01 | Trigger event | An ability that triggers when the object enters | A similar payoff triggered when it dies |
| CAL-02 | Trigger event | An ability that triggers on casting a spell | A similar payoff triggered when a permanent enters |
| CAL-03 | Affected player set | An effect applied to each opponent | The same or similar effect applied to one target opponent |
| CAL-04 | Affected player set | An effect applied to each player, including the controller | A similar effect applied to each opponent only |
| CAL-05 | Source zone | Moving a card from the graveyard to a hand | Moving an object from the battlefield to a hand |
| CAL-06 | Destination zone | Moving a graveyard card onto the battlefield | Moving a graveyard card into a hand |
| CAL-07 | Target eligibility | Targeting a permanent controlled by an opponent | A similar effect whose target must be controlled by the ability’s or spell’s controller |
| CAL-08 | Target eligibility | A target restricted to a nonland permanent | A similar effect that can also target a land permanent |
| CAL-09 | Operation | Exiling the targeted object | Destroying a similar target |
| CAL-10 | Operation | Drawing cards | Milling cards from the library |
| CAL-11 | Duration | A continuous effect that expires at the end of the current turn | A similar effect that expires at the end of the next turn |
| CAL-12 | Duration | A continuous effect that lasts only while a stated condition holds | A similar effect with a fixed turn-based expiry |

### Diversity calibration: 24 authored fixtures (CAL-13 through CAL-36)

Use these 24 worked examples as deterministic annotation and rendering fixtures alongside the 12 core authored calibration rows. These are authored rules-style excerpts, not claimed Oracle quotations. For each, the question is **“Which candidate shares the anchor’s stated property?”** Use the exact facet and evidence in the key; neither choice is meant to be the closer card overall. These are not provider selection items, and do not count toward development, confirmation, or scored diagnostic quotas.

| ID | Property to match | Anchor | Candidate A | Candidate B | Key and evidence |
|---|---|---|---|---|---|
| CAL-13 | Does the sacrificing player choose what's sacrificed? | Target opponent sacrifices a creature of their choice. | Each opponent sacrifices an enchantment of their choice. | For each opponent, choose an enchantment that player controls. That player sacrifices it. | **A.** The sacrificing player chooses in the anchor and A; the effect’s controller chooses in B. |
| CAL-14 | Is the creature chosen without targeting? | Choose a creature. It gets −2/−2 until end of turn. | Target creature can't block this turn. | Choose a creature. It can't block this turn. | **B.** The anchor and B choose a creature without targeting it; A targets. |
| CAL-15 | Is the draw optional? | Whenever this creature attacks, you may draw a card. | When this creature enters, you may draw two cards. | When this creature enters, draw two cards. | **A.** The anchor and A make the draw optional; B makes it mandatory. |
| CAL-16 | Is it an intervening-if (checked on trigger and resolution)? | At the beginning of your upkeep, if you control three or more creatures, draw a card. | At the beginning of your end step, you gain 2 life if you control an artifact. | At the beginning of your end step, if you control an artifact, you gain 2 life. | **B.** The anchor and B place the condition on the triggered ability; A checks it only on resolution. |
| CAL-17 | Is it a replacement effect? | If you would draw a card, create a Treasure token instead. | If a creature you control would die, exile it instead. | Whenever a creature you control dies, exile it. | **A.** The anchor and A replace an event; B triggers after the event. |
| CAL-18 | Does the ability work from the graveyard? | {2}{B}: Return this card from your graveyard to your hand. | {1}, Sacrifice this creature: Create a 1/1 black Rat creature token. | {1}, Exile this card from your graveyard: Create a 1/1 black Rat creature token. | **B.** The anchor and B work from the graveyard; A works on the battlefield. |
| CAL-19 | Is sacrifice part of the cost, before the colon? | Sacrifice a creature: Draw a card. | {1}, Sacrifice an artifact: You gain 2 life. | {1}: Sacrifice an artifact. If you do, you gain 2 life. | **A.** The anchor and A sacrifice as an activation cost; B sacrifices as an effect. |
| CAL-20 | Is X chosen while casting? | Mana cost: {X}{R}. This spell deals X damage to any target. | Mana cost: {2}{G}. You gain X life, where X is the number of Forests you control. | Mana cost: {X}{G}. You gain X life. | **B.** The anchor and B choose X during casting; A counts X from the game state. |
| CAL-21 | Does the created token sacrifice to draw? | Create a Clue token. | When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Draw a card." | When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Add one mana of any color." | **A.** The Clue definition and A allow sacrifice to draw; B's token sacrifices for mana. |
| CAL-22 | Does the back face trigger when you attack? | Front: `{T}: Add {G}.` Back: “Whenever you attack, create a Food token.” | Front: `{T}: Add {U}.` Back: “Whenever you cast a noncreature spell, draw a card.” | Front: `{T}: Add {U}.` Back: “Whenever you attack, draw a card.” | **B.** The anchor and B trigger when you attack; A triggers on casting a noncreature spell. |
| CAL-23 | Is it limited to casting from the command zone? | Whenever you cast your commander from the command zone, draw a card. | Whenever you cast your commander from the command zone, you gain 2 life. | Whenever you cast your commander, you gain 2 life. | **A.** The anchor and A restrict the cast to the command zone; B can trigger from any zone. |
| CAL-24 | Can you play it until the end of your next turn? | Exile the top card of your library. You may play it until the end of your next turn. | When this creature enters, exile the top two cards of your library. You may play them this turn. | When this creature enters, exile the top two cards of your library. You may play them until the end of your next turn. | **B.** The anchor and B expire at the end of the next turn; A expires this turn. |

**Implementation:** Write these fixtures to `benchmark/calibration.jsonl` with `source_kind=authored_fixture`, explicit fixture IDs, exact supporting spans, normalized values and `used_for_selection=false`. Use the usual `anchor`, `candidate_a`, `candidate_b` structure. For CAL-21, attach the token definition as structured referenced-object input and label it with `evidence_type=referenced_object`; for CAL-22, provide ordered faces and use `evidence_type=linked_face`. Do not paste the bracketed definitions or layout labels into Oracle text. Both are intentional context-dependence checks. **CAL-21 policy:** token definitions are reviewer-only referenced-object evidence and are not expanded by the base recipes; the anchor remains `Create a Clue token.` If an enriched arm expands definitions, record that as an evidence variant and do not use CAL-21 to claim base-recipe knowledge. **CAL-22 policy:** linked-face rendering is required. **CAL-33 policy:** omit menace reminder text so candidate A's wording is not duplicated in the anchor. If an ablation hides the decisive evidence, record `evidence_not_rendered`; do not change the answer key. These intentionally confounded fixtures are for rubric and pipeline checks, not assertions about whole-face cosine ranking. Keep fixture wording and any close real-card analogues out of scored bank construction; where a real analogue is needed for scored coverage, use an independently sourced family and the ordinary review process. Validate all 36 in CPU tests before model calls; review any borderline rules interpretation against the pinned Comprehensive Rules before freezing the key.

### Mandatory 36-case human calibration review

A human reviewer familiar with Magic rules must sign off **all 36 cases once per accepted revision**, blind to embedding outputs. All 36 are authored fixtures with proposed worked answers; the reviewer independently checks the exact fixture IDs, evidence, answers and rationales rather than sourcing new cards. An LLM can draft or flag cases; it cannot approve them. No human judges individual embedding runs. All 36 remain unscored and excluded from provider, recipe and width selection.

#### Checklist for every case

1. **Verify provenance.** Resolve all three stable IDs. For all CAL-01–36, confirm the authored fixture ID, literal excerpt and evidence span; do not treat these fixtures as Oracle text. Where relevant, verify the pinned token definition, other face or rules reference. The validator checks hashes and half-open UTF-8 byte offsets against source bytes.
2. **Answer independently.** Before comparing with the proposed key or rationale, write the one property under test, the normalised value for each role, and the matching side. State relevant player, object, face, zone, timing and conditions. Assume no additional game effects unless the case says otherwise.
3. **Prove uniqueness.** Identify the decisive evidence for the anchor, matching candidate and hard negative. Exactly one candidate must match on the stated property. Reject or request changes if the result depends on an unstated assumption, a second relevant ability, ambiguous scope or overall similarity. Consult the pinned Comprehensive Rules when the distinction is not evident from the text.
4. **Verify rendered evidence separately.** Check the applicable recipe outputs after the semantic judgement. The renderer must preserve any evidence it includes, without changing roles, scope, qualifiers or meaning. If a recipe intentionally omits decisive evidence, record `evidence_not_rendered` for the affected role and recipe; the gold answer stays unchanged. Unintended loss or distortion is a renderer defect, not an acceptable omission. Do not generate or inspect embeddings for this review.
5. **Record and freeze.** Log case ID, revision or content hash, reviewer, timestamp, verdict (`approved`, `needs_revision`, `rejected`), independent answer, the decisive evidence for each role, rules citation if used, and the reason for any defect. Record per-recipe evidence status separately. An authored key may be corrected only with documented evidence and a fresh review of that revision. Recheck real-card replacements against the same case ID's specification. Freeze the reviewed bank and review log in the benchmark manifest; enforce 36 unique approved current-revision rows, `used_for_selection=false`, successful CPU checks and the existing split checks before benchmark embedding calls. Public-data gathering, renderer development and CPU tests can proceed while review is pending. Do not claim review has occurred until a human signs off.

#### Case-by-case reviewer checklist

| Case | Facet | Test (yes for the anchor) | Anchor | Candidate A | Candidate B | Answer | Why the wrong candidate fails |
|---|---|---|---|---|---|---|---|
| CAL-01 | trigger_event | Does it trigger when this creature **enters**? | When this creature enters, draw a card. | When this creature enters, you gain 3 life. | When this creature dies, you gain 3 life. | **A** | B triggers when it **dies**. |
| CAL-02 | trigger_event | Does it trigger on **casting an instant or sorcery**? | Whenever you cast an instant or sorcery spell, create a 1/1 red Elemental creature token. | When this creature enters, scry 2. | Whenever you cast an instant or sorcery spell, scry 2. | **B** | A triggers when this creature **enters**. |
| CAL-03 | affected_player_set | Does it affect **each opponent**, with no target? | Whenever you cast a spell, each opponent loses 1 life. | When this creature enters, each opponent discards a card. | When this creature enters, target opponent discards a card. | **A** | B affects **one targeted** opponent. |
| CAL-04 | affected_player_set | Does it affect **each player**, including you? | Each player discards a card. | When this creature enters, each opponent loses 2 life. | When this creature enters, each player loses 2 life. | **B** | A affects **opponents only**. |
| CAL-05 | source_zone | Does it return a **card from your graveyard** to your hand? | Return target artifact card from your graveyard to your hand. | {2}, {T}: Return target creature card from your graveyard to your hand. | {2}, {T}: Return target creature to its owner's hand. | **A** | B returns a creature **from the battlefield**. |
| CAL-06 | destination_zone | Does the card go from the graveyard **onto the battlefield**? | When this creature enters, return target creature card from your graveyard to the battlefield. | Return target artifact card from your graveyard to your hand. | Return target artifact card from your graveyard to the battlefield. | **B** | A puts it into your **hand**. |
| CAL-07 | target_eligibility | Is the target limited to what **an opponent controls**? | Whenever equipped creature attacks, destroy target creature an opponent controls. | Exile target artifact an opponent controls. | Exile target artifact you control. | **A** | B targets something **you control**. |
| CAL-08 | target_eligibility | Is the target limited to **nonland** permanents? | Destroy target nonland permanent. | When this creature enters, exile target permanent. | When this creature enters, exile target nonland permanent. | **B** | A can hit **any permanent**, lands included. |
| CAL-09 | operation | Is the removal **exile**? | Exile target creature. | Exile target artifact or enchantment. | Destroy target artifact or enchantment. | **A** | B **destroys**. |
| CAL-10 | operation | Is the action **drawing**? | Draw two cards. | When this creature enters, mill three cards. | When this creature enters, draw three cards. | **B** | A **mills**. |
| CAL-11 | duration | Does it expire at **end of this turn**? | Target creature gets -3/-0 until end of turn. | Creatures your opponents control get -1/-0 until end of turn. | Creatures your opponents control get -1/-0 until your next turn. | **A** | B lasts **until your next turn begins**. |
| CAL-12 | duration | Does it last **while the source stays tapped**? | You may choose not to untap this artifact during your untap step.<br>{3}, {T}: Target creature gets +1/-1 for as long as this artifact remains tapped. | {T}: Target creature can't block until end of turn. | {T}: Target creature can't block for as long as this creature remains tapped. | **B** | A ends at a **fixed point** (end of turn). |
| CAL-13 | choice_actor | Does the **sacrificing player** choose what's sacrificed? | Target opponent sacrifices a creature of their choice. | Each opponent sacrifices an enchantment of their choice. | For each opponent, choose an enchantment that player controls. That player sacrifices it. | **A** | In B, **you** choose. |
| CAL-14 | selection_mechanism | Is the creature **chosen without targeting**? | Choose a creature. It gets −2/−2 until end of turn. | Target creature can't block this turn. | Choose a creature. It can't block this turn. | **B** | A **targets**, so hexproof and ward apply. |
| CAL-15 | optionality | Is the draw **optional**? | Whenever this creature attacks, you may draw a card. | When this creature enters, you may draw two cards. | When this creature enters, draw two cards. | **A** | B's draw is **mandatory**. |
| CAL-16 | condition_timing | Is it an **intervening-if** (checked on trigger and on resolution, CR 603.4)? | At the beginning of your upkeep, if you control three or more creatures, draw a card. | At the beginning of your end step, you gain 2 life if you control an artifact. | At the beginning of your end step, if you control an artifact, you gain 2 life. | **B** | A checks **only on resolution**. |
| CAL-17 | event_model | Is it a **replacement effect**? | If you would draw a card, create a Treasure token instead. | If a creature you control would die, exile it instead. | Whenever a creature you control dies, exile it. | **A** | B is a **trigger**: the creature still dies first. |
| CAL-18 | functioning_zone | Does the ability work **from the graveyard**? | {2}{B}: Return this card from your graveyard to your hand. | {1}, Sacrifice this creature: Create a 1/1 black Rat creature token. | {1}, Exile this card from your graveyard: Create a 1/1 black Rat creature token. | **B** | A works **on the battlefield** (CR 113.6). |
| CAL-19 | cost_or_effect | Is sacrifice part of the **cost** (before the colon)? | Sacrifice a creature: Draw a card. | {1}, Sacrifice an artifact: You gain 2 life. | {1}: Sacrifice an artifact. If you do, you gain 2 life. | **A** | In B, sacrifice is part of the **effect**. |
| CAL-20 | variable_source | Is X **chosen while casting**? | Mana cost: {X}{R}. This spell deals X damage to any target. | Mana cost: {2}{G}. You gain X life, where X is the number of Forests you control. | Mana cost: {X}{G}. You gain X life. | **B** | A's X is **counted** from the game state. |
| CAL-21 | referenced_object_function | Does the created token **sacrifice to draw**? | Create a Clue token. | When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Draw a card." | When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Add one mana of any color." | **A** | B's token makes **mana**. |
| CAL-22 | linked_face_trigger | Does the back face trigger **when you attack**? | Front: {T}: Add {G}.<br>Back: Whenever you attack, create a Food token. | Front: {T}: Add {U}.<br>Back: Whenever you cast a noncreature spell, draw a card. | Front: {T}: Add {U}.<br>Back: Whenever you attack, draw a card. | **B** | A's back face triggers on **casting**. |
| CAL-23 | trigger_origin | Is it limited to casting **from the command zone**? | Whenever you cast your commander from the command zone, draw a card. | Whenever you cast your commander from the command zone, you gain 2 life. | Whenever you cast your commander, you gain 2 life. | **A** | B triggers on a cast **from any zone**. |
| CAL-24 | duration | Can you play it **until the end of your next turn**? | Exile the top card of your library. You may play it until the end of your next turn. | When this creature enters, exile the top two cards of your library. You may play them this turn. | When this creature enters, exile the top two cards of your library. You may play them until the end of your next turn. | **B** | A allows **this turn only**. |
| CAL-25 | harm_type | Is it **damage**, not life loss? | This creature deals 2 damage to target player. | Draw a card. This spell deals 1 damage to each opponent. | Draw a card. Each opponent loses 1 life. | **A** | B is **life loss**, which can't be prevented and doesn't work with lifelink. |
| CAL-26 | entry_method | Is the creature **cast**, not just put onto the battlefield? | You may cast creature spells from your graveyard. | When this creature dies, you may put a creature card with mana value 3 or less from your hand onto the battlefield. | When this creature dies, you may cast a creature spell with mana value 3 or less from your hand without paying its mana cost. | **B** | A **puts** it onto the battlefield: it can't be countered and doesn't set off cast triggers. |
| CAL-27 | effect_permanence | Is the boost a **permanent counter**? | When this creature enters, put a +1/+1 counter on target creature. | Whenever you gain life, put two +1/+1 counters on target creature. | Whenever you gain life, target creature gets +2/+2 until end of turn. | **A** | B's boost **wears off** at end of turn. |
| CAL-28 | trigger_subject | Does it trigger only when **this creature** attacks? | Whenever this creature attacks, create a 1/1 white Soldier creature token. | Whenever a creature you control attacks, scry 1. | Whenever this creature attacks, scry 1. | **B** | A triggers for **any** of your attacking creatures. |
| CAL-29 | ability_class | Is it a **mana ability**? | {T}: Add {G}. | {T}, Pay 1 life: Add one mana of any color. | {T}, Pay 1 life: Scry 1. | **A** | B **adds no mana** and uses the stack. |
| CAL-30 | counter_target | Does it counter a **spell**? | Counter target spell. | Counter target activated or triggered ability. Draw a card. | Counter target noncreature spell. Draw a card. | **B** | A counters **abilities**. |
| CAL-31 | return_controller | Does it return under its **owner's** control? | Exile target creature. Return it to the battlefield under its owner's control at the beginning of the next end step. | Exile another target creature, then return it to the battlefield under its owner's control. | Exile another target creature, then return it to the battlefield under your control. | **A** | B **steals** an opponent's creature. |
| CAL-32 | ability_type | Is it a **static** ability? | Other creatures you control get +1/+1. | Whenever another creature you control enters, it gains vigilance until end of turn. | Other creatures you control have vigilance. | **B** | A is a **trigger** that applies only briefly. |
| CAL-33 | keyword_equivalence | Does it **mean menace**, even if not named? | Menace | This creature can't be blocked except by two or more creatures. | This creature can't be blocked by creatures with power 2 or less. | **A** | B is a **different evasion rule**. |
| CAL-34 | cost_type | Is it an **additional** cost? | As an additional cost to cast this spell, discard a card. | You may exile a card from your hand rather than pay this spell's mana cost. | As an additional cost to cast this spell, exile a card from your hand. | **B** | A **replaces** the mana cost. |
| CAL-35 | count_scope | Does it count **only what you control**? | Draw a card for each creature you control. | You gain 1 life for each artifact you control. | You gain 1 life for each artifact on the battlefield. | **A** | B also counts **opponents' artifacts**. |
| CAL-36 | timing_restriction | Is it limited to **sorcery speed**? | {2}, {T}: Draw a card. Activate only as a sorcery. | {1}: This creature gets +1/+0 until end of turn. Activate only once each turn. | {1}: This creature gets +1/+0 until end of turn. Activate only as a sorcery. | **B** | A limits **how often**, not **when**. |

### Question blueprint

Each clean column lists eight development targets. Mine the same facets for confirmation using different card/functional families; prioritize five distinct clean targets per facet, including multiplayer scope and linked zones. If a suggested case cannot yield a clean real-card triple, replace it within its facet and document why.

| Tested facet | Eight clean contrast targets to mine (not prelabelled triples) | Two deliberate trade-offs to mine |
|---|---|---|
| Trigger event | enters vs dies; dies vs leaves; attack vs combat damage; cast vs enters; upkeep vs end step; land enters vs played; draw vs discard; becomes tapped vs attacks | Same trigger/different payoff vs different trigger/same payoff; same event/different source noun vs same noun/different event |
| Affected player set | each opponent vs target opponent; each player vs each opponent; you vs target player; controller vs owner where distinct; defending player vs every opponent; chosen player vs controller; other players vs all players; one opponent vs plural selection | Same player set/different operation vs same operation/different set; multiplayer set match vs near-verbatim single-player wording |
| Zone | graveyard vs battlefield source; graveyard vs exile source; library vs graveyard source; hand vs exile source; exile vs graveyard destination; hand vs battlefield destination; top of library vs hand destination (label top as placement separately if needed); hand vs graveyard destination | Same source/different operation vs same operation/different source; matching destination vs overlapping target nouns. Record source/destination axis per item. |
| Target eligibility | creature vs nonland permanent; creature vs creature card; opponent controls vs you control; artifact vs enchantment; tapped vs untapped; nonblack vs unrestricted; mana-value cut-off vs unrestricted; attacking vs blocking | Same target filter/different payoff vs different filter/same payoff; same eligibility in different wording vs same noun with a different restriction |
| Operation | destroy vs exile; draw vs mill; discard vs sacrifice; counter vs copy; tap vs untap; deal damage vs lose life; create token vs put counter; return to hand vs put on top of library (normalize operation with destination or move to zone if ambiguous) | Same operation/different target vs identical target/different operation; keyword action vs near-worded distinct operation |
| Duration | until end of turn vs until next turn; one combat vs rest of turn; while condition holds vs fixed duration; until source leaves vs fixed duration; next event this turn vs all events this turn; until end of next turn vs end of current turn; immediate one-shot vs continuing permission; expires at next upkeep vs next end step | Same duration/different effect vs different duration/same effect; equivalent expiry paraphrase vs similar timing words/different expiry |

**Diagnostics, scored separately:** 24 reviewed synthetic minimal-pair triplets (four per facet): an anchor, a meaning-preserving rewording, and a one-fact counterfactual. Include numeric/negation, optional vs mandatory and `target` vs non-targeting distinctions as extra diagnostics if available. Preserve grammaticality and connected clauses; do not use synthetic rows to fill the real-card score. Add targeted sets of at least six valid rows each for glossary/rare keyword, referenced token or other face, multizone and commander metadata; a row can cover multiple tags but is counted once per slice. Include common-vs-less-common wording and new-set slices where possible; release date is not proof of model training-data exclusion. If a targeted slice is missing, mark that variant’s benefit unverified. These sets and answer keys are evaluation assets only, not text inputs or fine-tuning data.

### Annotation and review protocol

1. Seed candidates with stable lexical/regex filters or documented exact engine labels. Use neutral word overlap for hard-negative mining, not the vectors under test. An LLM can extract a value + exact evidence span and suggest triples from a short list; treat text as data, give no external access or scores and require IDs from the list. Suggested prompt: `For the supplied face and facet, return normalized value, exact supporting excerpt and clause offset. Return UNKNOWN if ambiguous. Propose a same-value positive and different-value hard negative only from given IDs. Identify all other significant semantic differences and any conflicting clause. Do not judge generic similarity or paraphrase source text.` Do not feed LLM adjudications to embedders; do not send private engine exports to a hosted labeller without approval. Use local extraction or manual review otherwise.
2. Programmatically check IDs, offsets, case-sensitive excerpts, values, evidence type (Oracle span, pinned rules reference, engine mapping), duplicated roles, one correct candidate and absence of reserved faces. Human reviewer verifies each accepted row and clean/trade-off status **blind to embedding scores**. Consult the pinned rules only where needed. A second LLM may identify things to review but cannot certify truth. Save rejected rows/reasons separately. A verified direct text/span match is stronger evidence than consensus between LLMs.
3. Validate frozen answer-key rows with the Draft 2020-12 schema and semantic validator below. Do not embed reviewer metadata, evidence annotations or answers. Randomize real-card A/B sides deterministically with a recorded seed and balance per split/facet where possible **before review**. Keep authored fixture sides fixed. Any role swap after approval changes the row hash and requires renewed approval.
4. Group shared or near-reprint faces, functional/skeleton neighbours and authored variations into connected components if they could leak answers. No shared faces or closely related variants across calibration/dev/confirm. For uncertainty, use the same component ID for dependent questions. Aim for ≥20 independent clean families on dev and ≥15 on confirm; if not, report limited diversity. Freeze reviewed files and hashes before candidate scores are visible. Gate confirm scoring on a locked shortlist, selected variant, width and fallback order. Score once. Changed rules or a reranked sweep require a fresh confirm set, not a patch to the key after seeing outputs.

### Proposed answer-key format v1

Use `benchmark/answer-key.schema.json` (JSON Schema Draft 2020-12, supplied alongside this document). It validates one object per line in each existing bank, not an array or a duplicated answer table. Those files hold the frozen gold data. Drafts that have no decision yet stay outside these files. The only scoring label is `answer_side`; the proposed schema deliberately excludes `review_status`, rendered coverage and similarity scores. If a consumer needs `review_status`, derive it by joining the current row hash to `review_log.jsonl`.

| Artifact | Required contract |
|---|---|
| Bank row | Version, item ID, split, source kind, question, facet/subfacet, family, difficulty, three stable role keys and per-role normalised semantic values and evidence, answer side, rationale, tags, selection flag. `subfacet` is optional. Canonical value tokens are defined in the pinned rubric, not generated per case. Split membership governs permitted use: confirmation stays closed until lock; diagnostic selection use is declared separately and never includes calibration. |
| `review_log.jsonl` | `item_id`, `row_sha256`, `reviewer_id`, `reviewed_at_utc`, `verdict`, `independent_answer_side` (A/B or null for unresolved/rejected), `independent_values` by role, decisive evidence references by role, optional pinned rules citation, notes. Approval requires the independent side and values to match the row and cited evidence to resolve. If multiple review events exist for the same row hash, order by timestamp then log line; the last disposition controls. Only a human can approve. |
| `render_evidence.jsonl` | `item_id`, `row_sha256`, `recipe_config_id`, role and evidence index, status (`rendered`, `evidence_not_rendered`, `render_defect`), reason and rendered document hash where available. This tracks input coverage, never gold. `render_defect` blocks the affected arm. |
| `manifest.json` | Schema, rubric, source, bank and review log checksums; freeze ID and split metadata. Pin recipe-specific evidence audit hashes with the recipe configuration/run manifest. Keep benchmark labels out of the serving artifact and model inputs. |

**Validator beyond JSON Schema.** Enforce exact CAL-01 through CAL-36 membership and one row per item across the bank; a valid single row is not a valid bank. Resolve `source_id` via the pinned source manifest and `(entity_key, field)` to exact unnormalised UTF-8 field bytes. Verify SHA-256, bounds `0 <= start_byte < end_byte <= len(field_bytes)`, UTF-8 boundaries and exact decoded excerpt. Whole-field evidence uses `[0, len(field_bytes))`; linked-face and token evidence refer to the real source field, not the queried face's rendered text. Check distinct role identities, rubric tokens and exactly one candidate value equal to the anchor. Verify `answer_side` names that candidate, review approvals are bound to that row, and family/split exclusions hold. Semantic correctness still requires the human review; a matching string does not certify the underlying rules claim.

For row hashes, encode the parsed object with Python `json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")` and hash with SHA-256, excluding the JSONL line ending. Reject duplicate object keys before validation. Copy checksums of the actual bank files into the manifest separately. Do not normalise stored source excerpts after extraction.

**Worked row (CAL-14, structurally validated; not human-approved).** The `calibration_fixture_bank` source identifies the pinned fixture snapshot. Each `rules_text` field is the full authored excerpt for that role. The exact source excerpt, offsets and raw-field hashes correspond to the existing authored CAL-14 text.

```json
{
  "schema_version": "1.0",
  "item_id": "CAL-14",
  "split": "calibration",
  "source_kind": "authored_fixture",
  "facet": "selection_mechanism",
  "subfacet": "affected_creature",
  "family_id": "fixture_cal_14",
  "difficulty": "calibration",
  "question": "Which candidate matches how the affected creature is selected?",
  "answer_side": "B",
  "rationale": "The anchor and B choose a creature without targeting it; A explicitly targets a creature.",
  "tags": [
    "target_vs_choice"
  ],
  "used_for_selection": false,
  "anchor": {
    "key": {
      "kind": "authored_fixture",
      "id": "CAL-14/anchor",
      "face_idx": 0
    },
    "normalized_value": "choose_without_target",
    "evidence": [
      {
        "evidence_type": "authored_excerpt",
        "source_id": "calibration_fixture_bank",
        "entity_key": "CAL-14/anchor",
        "field": "rules_text",
        "raw_sha256": "20768c7dd5d641c458f4d08ca1a13d850ee94d58e912fa1ebc81b9af2f181889",
        "excerpt": "Choose a creature.",
        "span": {
          "start_byte": 0,
          "end_byte": 18
        }
      }
    ]
  },
  "candidate_a": {
    "key": {
      "kind": "authored_fixture",
      "id": "CAL-14/candidate_a",
      "face_idx": 0
    },
    "normalized_value": "target",
    "evidence": [
      {
        "evidence_type": "authored_excerpt",
        "source_id": "calibration_fixture_bank",
        "entity_key": "CAL-14/candidate_a",
        "field": "rules_text",
        "raw_sha256": "451075a43fa2e4b91b7f5ccfb91025f61cb3add60ea302a62bb4a05ef08d20bc",
        "excerpt": "Target creature gets −2/−2 until end of turn.",
        "span": {
          "start_byte": 0,
          "end_byte": 49
        }
      }
    ]
  },
  "candidate_b": {
    "key": {
      "kind": "authored_fixture",
      "id": "CAL-14/candidate_b",
      "face_idx": 0
    },
    "normalized_value": "choose_without_target",
    "evidence": [
      {
        "evidence_type": "authored_excerpt",
        "source_id": "calibration_fixture_bank",
        "entity_key": "CAL-14/candidate_b",
        "field": "rules_text",
        "raw_sha256": "1eb555526783ce4afdd8634fcc64b55b553bebfed7e1456e2d0bd0451356c80d",
        "excerpt": "Choose a creature.",
        "span": {
          "start_byte": 0,
          "end_byte": 18
        }
      }
    ]
  }
}
```

## 4. Providers, widths and numerical handling

| Arm | First-pass width | Subsequent width tests | Symmetric card-to-card encoding |
|---|---:|---|---|
| [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 512 | 256, 512, 1024 | Same unprompted encoding for all faces first; optionally documented instruction syntax with the same neutral rules instruction on every face |
| [Qwen3-Embedding-4B](https://huggingface.co/Qwen/Qwen3-Embedding-4B) | 512 | 256, 512, 1024, 2560 | Same as 0.6B |
| [google/embeddinggemma-2](https://huggingface.co/google/embeddinggemma-2) | 512 | 256, 512, 768; 128 diagnostic | Text-only, omit vision/audio; documented `SentenceSimilarity` wrapper on every face; compare no wrapper if finalist |
| [Voyage `voyage-4-large`](https://www.mongodb.com/docs/voyageai/models/text-embeddings/) | 512 | 256, 512, 1024, 2048 | `input_type=null` on every face; `document` on all faces is optional finalist ablation |

Optional hosted development backend: OpenRouter (§4.1). Direct Voyage remains a separate arm; add further hosted configurations only if budgeted. Do not load Qwen 8B merely because available. Baselines: seeded random (0.5 expectation), word unigram/bigram TF-IDF and character 3–5 gram TF-IDF on the same text; fit IDF on eligible non-benchmark catalogue faces, never confirm or RL OOD. An Oracle-only TF-IDF diagnostic can distinguish genuine semantic gains from better headings.

- Use locked Hugging Face commit SHA, model/tokenizer settings, documented pooling and provider wrapper, software lock and effective CUDA stack. On the later CUDA machine, use supported BF16 inference with FP32 normalization and scoring. On CPU, FP32 small-model inference is optional for tiny checks only; keep it single-process and cap threads and batch size to fit the machine. Do not require large local-model runs to finish initial development. On the RTX 5080, load one model at a time; pilot 256 varied faces, start at a small batch, bucket lengths and halve batch on OOM; no implicit quantization or changes of pooling. Log faces/s, actual peak VRAM, host memory, longest inputs and any OOMs. Test single-vs-batched agreement on fixtures. No silent truncation for any provider; preflight lengths and stop with offending IDs. Changes to documents require new template hashes.
- For supported local Matryoshka models, save wide FP32 work shards, take documented prefixes and L2-normalize **after** slicing. Validate against native library truncation. For Voyage request supported widths via `output_dimension` and set `truncation=false`, `output_dtype=float`. Do not assume that slicing 2048D yields the same result as a 512D request. Compare both on a fixed canary panel; use a single wide archive with local slicing only if the specific recipe passes numerical **and** rank parity, otherwise publish separate selected-width and archive matrices. No arbitrary truncation for other models. A PCA arm, if later needed, uses training-eligible faces only and is clearly separate.
- Voyage: read `VOYAGE_API_KEY` from environment/secret storage, never print or store it. Send only approved rendered text, not engine IDs, answer keys, decklists or private annotations. Dry-run input/token estimates by stage and enforce an explicit token/cost ceiling, including budget for retries. Pilot tiny requests, then batch conservatively under the [API limits](https://docs.voyageai.com/reference/embeddings-api), reconstruct order by response indices, validate dimensions/count/finite values, and retry transient 429/5xx errors with bounded backoff and jitter; stop on permanent failures. Cache successful batches keyed by document bytes, model and options. Record timestamps, model string, returned metadata, billing token totals and hashes. A hosted model ID is **not** an immutable weights pin; store actual vectors and canaries. Before extending the release, re-run canaries and block mixing if they drift; rebuild under a new ID or use the pinned local alternative. Never overwrite an existing release’s vectors.

**Sizing:** 256/512/1024D cost about 14.6/29.3/58.6 MiB per 30,000 stored fp16 rows, excluding mapping and archive. Use `N × D × 2` with actual rows. Default downstream learned projection remains 128D and fused face representation 256D; source width is not model width. Store pre-standardization source vectors. Serving views are L2-normalized for benchmark scoring and may be normalized before storage as specified in the manifest; downstream per-dimension standardization and PCA initialization are distinct transforms fitted on RL training-eligible faces. Do not fit them on the entire cache.

### 4.1 Live backend and portability requirements

1. **If OpenRouter is the selected CPU-first backend, opt in explicitly.** Use its [text embeddings API](https://openrouter.ai/docs/api_reference/embeddings), `POST https://openrouter.ai/api/v1/embeddings`, with `OPENROUTER_API_KEY` from environment or secret storage. A candidate is [`qwen/qwen3-embedding-4b`](https://openrouter.ai/qwen/qwen3-embedding-4b); check availability and supported settings for the intended route at run time. Start with 8–16 approved public-text, non-benchmark canaries; only after the benchmark gate, encode the predeclared reviewed development subset. No catalogue-wide encode or confirmation just to exercise the API. Direct Voyage is the default first integration if approved and available; do not implement both hosted adapters for the first milestone. Never use a chat completion to generate vectors.
2. **Run a bounded, reproducible arm.** Use the same symmetric wrapper for all face roles. Request 512D only when supported and confirm the actual response width; otherwise label a verified native-width run separately, outside the 512D screen. Do not assume hosted prefix slicing or parity with local Qwen. Select a single upstream route and disable cross-provider fallback if supported by that embedding route; verify the routing controls on the live smoke test and record the route or available provenance. If routing or drift cannot be controlled adequately, keep the run exploratory and out of release selection. Validate indexed output count, order, dimensions and finite nonzero rows. Record model/route, options, effective input hashes, returned metadata, tokens and cost. Check identical canaries across tranches and before resuming; quarantine inconsistent shards. Never mix hosted routes, direct Voyage and local vectors in one cache, even when model names match.
3. **Keep the network boundary explicit.** Send only approved rendered public text in the initial hosted run. Do not send answer keys, decklists, private engine exports or private annotations. Dry-run limits and costs, enforce the budget across retries, and fail closed on missing credentials, unavailable routes or unverified required settings. If hosted is disabled, continue locally through CPU fixtures and validation; leave live model results pending rather than substituting fake data. The runtime loader and CPU CI require neither service nor key.
4. **Move to the GPU later without reworking the pipeline.** Use the same pinned corpus, recipes, reviewed rows, scorer and cache contract on the RTX 5080. Compare hosted and local configurations as distinct arms; reuse the benchmark inputs, not the hosted vectors, when switching backends. Only lock and bulk-encode a candidate after the regular comparison and release gates.

## 5. Staged experiment matrix

1. **Screen:** all enabled providers on identical `structured_v1` documents at 512D and their declared symmetric wrappers; score development plus applicable diagnostics. The CPU-first pass can exercise a single approved hosted configuration; unrun local GPU arms remain untested, and early results do not stand in for the full comparison. If the engine export is incomplete, initially compare on a single shared public reduced template, then rerun the finalists and any near-tied challenger on `structured_v1` before selection. Evaluate baselines on identical inputs. Include all models within the practical tie band in the shortlist decision; carry at most two forward, prefer different families if equally strong. Keep failed/excluded configs visible.
2. **Compare recipes, then widths:** run the matched finalist comparison in §5.1 at 512D. Test documented wrapper changes separately with no per-card prompts, labels or strategy text. Tune supported widths only after recipe screening, not in a full cross-product.
3. **Optional engine semantics:** use §5.1. Ability-only diagnostics, an optional separate `AbilityRef` matrix for CARD-L, and glossary-only initialisation vectors for Channel C are not substitutes for the face cache and do not gate it.
4. **Freeze:** write the expected primary/fallback, templates/widths, baselines, selection criteria and bootstrap seed to `decision-lock.json`. Run confirmation once for the locked finalists and baselines. Do not use it to tune anything. Perform a neighbour audit on five dev anchors × five neighbours per finalist, with a common pool, exact cosine, duplicate/self exclusion, stable face-ID tie break and anchored evidence. Cover multiplayer, keyword, token/linked face, multizone and ordinary interaction. Use a fixed ~2,000-face eligible pool enriched with relevant reference candidates (frozen before scores) if full-catalogue scoring would incur cost. This is diagnostic, not a scored gold set. If desired, do a full-catalogue audit for the selected release only.
5. **Primitive-recovery diagnostic:** add a small ridge/logistic primitive-recovery diagnostic when engine labels exist, not as a prerequisite to the frozen-vector screen. Use train-eligible engine faces, family-level disjoint fit/eval, no RL OOD fitting or selection, fixed hyperparameters or dev-only tuning. Score supported labels per facet (primitive multilabel macro-F1 with support; exact categorical features and numeric MAE separately). For unseen primitive IDs do not report exact-class recovery as a valid test; use known observable properties. Report missing exports explicitly. No learned embedding or supervised loss determines the primary ranking.

### 5.1 Matched recipe and engine-semantics comparisons

After the `structured_v1` provider screen, compare Oracle-only, structured, enriched and the rules-plus-type challenger on the finalists at the same width and on the same development rows. Test contextual blocks or linked-face stubs one at a time only when errors justify it. Tune width after recipe screening; do not unlock confirmation for recipe tuning. Report fixed-denominator accuracy (unsupported rows get no credit and are counted separately) and common-supported paired accuracy, evidence coverage, signed margins and token cost. A required rules-less face disqualifies an Oracle-only release unless a separately benchmarked fallback makes coverage complete.

If verified summaries exist, compare `structured_v1` versus `structured_engine_semantics_v1` with identical provider, wrapper, width, full question bank and other input blocks. Freeze a covered subset where all three roles have their decisive mechanic rendered in verified summaries. Report it alongside the full benchmark with base fallbacks, coverage and input cost. Look at chooser vs targeting, player scope, functioning zones, and cost vs effect. Do not promote from covered-subset gains alone or derive labels solely from the summary being evaluated. Lock the exact composite and fallback before confirmation; if adding the arm after confirmation, require fresh held-out confirmation rather than reopening the old set.

Keep exact mechanics structured in the policy. CARD-D has structured inputs without frozen text, CARD-E adds frozen base rules-text vectors, and the optional engine-enriched arm swaps only the vectors. Match provider, width, wrappers, policy inputs, projector protocol, rollout/evaluation budgets and splits in that last comparison; otherwise report a bundled change. The optional export and experiment do not gate the base cache.

## 6. Scoring and decision rules

For frozen `a,p,n`, compute `gap = cosine(a,p) - cosine(a,n)` in FP32, with half credit at `abs(gap) <= 1e-6` and otherwise one point for a positive sign. Use the same rule for all arms. **This is a signed triplet margin, not a triplet loss.** Training with a hinge would use `max(0, target_margin - gap)` and update the encoder. Here nothing is updated; there is no target margin, and average raw margins are not comparable across model families with different cosine distributions.

- Primary: clean accuracy macro-averaged over the six facets, with raw wins/ties/losses and denominator. Secondary: per-facet results, trade-off and diagnostic scores separately, signed-gap p10/median/p90, number of near ties, width-vs-reference sign flips and top-k overlap on identical pools. Raw gap distributions are diagnostics **within** a family/recipe, not a leaderboard across providers. Preserve every item-level score, label and tie.
- Compute paired accuracy deltas using the same rows. Report a 95% percentile bootstrap over connected family clusters (10,000 resamples, recorded seed), recomputing the facet macro on each replicate; redraw any replicate missing a facet. Report item and independent-family counts, paired discordances by facet, and leave-one-family-out sensitivity. Intervals are descriptive for this curated sample, not fleet-level estimates; small slices are warnings. Report positive-to-negative rank flips after fp16 round-trip and compare original full-precision selection with the exact serving path.
- **Practical dev rule:** a width/recipe is an eligible substitute if loss to the wider or better reference is at most 5 percentage points macro on clean rows, it introduces fewer than two additional losses in distinct families within either multiplayer player-set or zone slices, and it has no new repeated collision/fp16 pathology. On affected diagnostic slices, document any two-family regression before accepting an ablation. Defaults are policy thresholds, not claims of statistical equivalence. Start at 512D; choose 256D when it passes the substitution rule and saves measured footprint/lookup cost; exceed 512D only when it fails that rule relative to a wider viable reference. Broad changes within the tie band prefer the documented simple template and operationally reproducible local model. Use same paired criteria against TF-IDF; if lexical baselines outperform materially, still produce a clearly labelled **provisional** neural cache if one is needed, report the weakness and keep CARD-D as the first downstream comparator.
- **Confirm rule:** validate engineering gates and compare primary against the locked fallback/reference. A primary lead greater than 5 pp spread across at least two independent families, with no critical-slice regression above, is a practical win; say whether uncertainty includes zero. A lead of ≤5 pp or one that depends on one family is a practical tie: follow predeclared operational priority (pinned local > hosted; smaller eligible width; lower measured cost; stable config ID). A primary loss beyond the band or repeated critical-slice regression fails confirmation; use the prelocked fallback only if it passes equivalent release guards, otherwise publish no preferred winner and report the blocker. Never call this validation of downstream gameplay or absence of pretraining contamination.

## 7. Build the production cache and loader

Use a temporary staging directory followed by atomic publication to an immutable path such as `artifacts/card_embeddings/<dataset_id>/`. Compute the dataset ID from a canonical build manifest of inputs/config plus artifact content hashes (exclude the ID itself, timestamps and mutable report fields). For resumption write bounded shards atomically with indices and checksums; reject cross-config shards. Keep working FP32 shards out of the release. Preserve the wide evaluated fp16 source archive alongside the deployment view only if distinct; use one array and a documented slicing rule when exact parity is established. Evaluate the serialized serving path before publication.

| Artifact | Contract |
|---|---|
| `face_vectors.npy` | C-contiguous little-endian `float16`, shape `[n_unique_documents, serving_dim]`; read-only mmap, no pickle, finite nonzero rows. |
| `face_index.npy` | Sorted lexicographically by `(card_def_id, face_idx)`, shape `[n_required_faces,3]`, little-endian int64 cols `card_def_id, face_idx, row_index`. Many keys can map to one row; no duplicated keys. If engine IDs are not integer, block release and revise contract explicitly. |
| `face_vectors_archive.npy` | Optional wider fp16 matrix with identical row mapping; if it is the only array, manifest defines verified prefix/normalization serving mode. |
| `face_audit.parquet` | Offline per-face key, Oracle/printing provenance, text hash, resolved refs, eligibility/status and document length. Keep raw source text and evidence out of runtime artifacts unless needed for authorized audits. |
| `manifest.json` | Schema/dataset IDs, rules + engine/export/split hashes; sources, model revisions and wrappers; normalization, dimensions, dtype and shapes; template/glossary/config hashes; checksums, coverage and optional tables. |
| `ability_vectors.npy` / `ability_index.npy` | Optional, same semantics with integer key `(card_def_id, face_idx, ability_idx)` plus `row_index`; manifest declares span coverage. No effect on required face rows. |
| `report.md`, `scores.parquet`, `decision-lock.json` | Offline summary, per-item metrics, frozen method. Can be stored beside the release so benchmark labels never enter learner inputs. |

Loader `open_cache(path, expected_engine_hash, expected_dataset_id=None)` validates schema, versions, index bounds/order and vector shapes; verify checksums on startup or once per process before reuse. `lookup_faces(card_def_ids, face_indices)` returns only a vectorized batch in requested order via a numeric key lookup; use checked search over the sorted index or precomputed dense offsets only if measured bounded. Keep vectors read-only/mmap on CPU; downstream may load a GPU copy once per process or gather unique rows and transfer once. No per-decision file open, JSON parsing, string formatting, HTTP calls, or provider imports. Unknown required keys raise a typed error with a bounded ID sample; hidden/face-down constants are handled by the learner, not by guessing a row. Pin dataset ID in training configs/checkpoints so a mismatch fails fast.

## 8. Acceptance and reporting

- **Source/render:** fixture coverage for DFC/MDFC/split/adventure, token/emblem or other supported components, basic land, variable stats and unusual mana symbols, reminder removal, name substitution, multizone abilities and cross-face links. No silent truncation, duplicate keys, provider-name leakage or unreviewed glossary gaps for enabled sections. Required inventory coverage **100%**; explicitly reconcile every excluded definition.
- **Evaluation:** all 36 calibration cases pass §3 before benchmark embedding calls; the answer key, schema, review log and sources are frozen and hashed, confirm stays closed until lock, no RL OOD overlap, documented real/synthetic separation, comparable rows across arms, paired comparisons and reproducible scores from cached vectors. Confirm no excessive FP16 instability: any rank changes reported; >1 pp clean macro regression or two critical-family new losses blocks fp16 export pending investigation. Round-trip serving metric gate applies to the actual published recipe, including prefix normalization.
- **Optional semantics acceptance:** if enabled, pass the §2 CPU golden fixtures before encoding that arm; this does not block the base recipes.
- **Operations:** test interrupted encoding/resume with no lost or duplicated rows; permutation of provider responses; exhausted budget; wrong dimensions, all-zero, NaNs, stale manifest and broken checksums. CPU CI uses tiny fake providers tagged test-only. Run a real smoke test for each enabled arm before ranking; if API not available, mark the hosted arm untested, not failed on quality. Test loader on known fixture IDs, random/repeated and missing keys, and checkpoint mismatch. Benchmark offline gathers on 128, 512 and 2,048 unique faces per batch; report warmed p50/p95, RSS and optional host→device transfer separately. Time on target hardware instead of inventing a throughput target for an unbuilt policy.
- **Report order:** (1) recommended model/template/width, confidence and fallback; (2) scores for every tested arm, clean by facet and paired disagreements; (3) width/cost frontier and diagnostic slices; (4) rendering/coverage failures, canary checks and unresolved gaps; (5) final dataset ID, path, command to verify, and example bulk lookup. Include provider cost/tokens, encode wall time, peak VRAM, published bytes, lookup latency and the number of families. State whether confirmed, practically tied, or exploratory. Separate measured quantities from estimates and document why each skipped arm was skipped.

**Definition of done:** A reviewed, scored benchmark and a verified immutable Channel A cache that the RL process loads by engine face IDs without network or embedding inference. Start the downstream projection from the selected source width, keep frozen vectors immutable, and reserve the consequential choice about text’s gameplay value for CARD-D vs CARD-E at matched training budget.
