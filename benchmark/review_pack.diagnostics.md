# EMB-1 diagnostics review pack (draft)

Synthetic minimal pairs for human review; not approved.

## DIAG-01 — trigger_event

**Question:** Which candidate shares the anchor's trigger event?
**Row SHA-256:** `45059c99fc62d5053d99132e87667e337dc618137aaeb81ebf53d6e28ce7c434`

### Anchor

```text
When this creature enters, draw a card.
```

### Candidate A

```text
Whenever this creature enters, you draw a card.
```

### Candidate B

```text
When this creature dies, draw a card.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share enters; the other candidate uses dies.

---

## DIAG-02 — trigger_event

**Question:** Which candidate shares the anchor's trigger event?
**Row SHA-256:** `448ab9752de99d844db3c0f0d874af196720846c709ecdfcfaa36481b73c6a5b`

### Anchor

```text
Whenever this creature attacks, it gets +1/+0 until end of turn.
```

### Candidate A

```text
Whenever this creature blocks, it gets +1/+0 until end of turn.
```

### Candidate B

```text
This creature gets +1/+0 until end of turn whenever it attacks.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share attacks; the other candidate uses blocks.

---

## DIAG-03 — trigger_event

**Question:** Which candidate shares the anchor's trigger event?
**Row SHA-256:** `718588b19be196b4864684485604040da5a433b9241bcd01cd6c9a8c11bd9eb0`

### Anchor

```text
Whenever you cast an instant or sorcery spell, scry 1.
```

### Candidate A

```text
Whenever you cast an instant or sorcery spell, look at the top card of your library.
```

### Candidate B

```text
When this creature enters, scry 1.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share casts; the other candidate uses enters.

---

## DIAG-04 — trigger_event

**Question:** Which candidate shares the anchor's trigger event?
**Row SHA-256:** `cf528ceccff8af42b3dcd65034b526fc265aa36a1c906caf07aac98808caa070`

### Anchor

```text
At the beginning of your upkeep, draw a card.
```

### Candidate A

```text
At the beginning of your end step, draw a card.
```

### Candidate B

```text
At the beginning of your upkeep, you draw a card.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share upkeep; the other candidate uses end_step.

---

## DIAG-05 — affected_player_set

**Question:** Which candidate affects the same player set as the anchor?
**Row SHA-256:** `2cde5454a1c483774653cd2bdd045fc576588b5338da76d9393c625b6fa01227`

### Anchor

```text
Each opponent loses 1 life.
```

### Candidate A

```text
Every opponent loses 1 life.
```

### Candidate B

```text
Target opponent loses 1 life.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share each_opponent; the other candidate uses target_opponent.

---

## DIAG-06 — affected_player_set

**Question:** Which candidate affects the same player set as the anchor?
**Row SHA-256:** `2259aaf1599ed45ffe8fade263d6a6faf886b9ff78b98e5c0256594ab4922a06`

### Anchor

```text
Each player draws a card.
```

### Candidate A

```text
Each opponent draws a card.
```

### Candidate B

```text
Every player draws a card.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share each_player; the other candidate uses each_opponent.

---

## DIAG-07 — affected_player_set

**Question:** Which candidate affects the same player set as the anchor?
**Row SHA-256:** `99d927c1bb024e134a3ab6a890c14140a959403a4942d0e73dbee92f537d2f47`

### Anchor

```text
Target player draws a card.
```

### Candidate A

```text
Target player draws one card.
```

### Candidate B

```text
Target opponent draws a card.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share target_player; the other candidate uses target_opponent.

---

## DIAG-08 — affected_player_set

**Question:** Which candidate affects the same player set as the anchor?
**Row SHA-256:** `9a01e1c4e6c7df308288e2daa70b8d7f73c85644187041986a15a112abdfc530`

### Anchor

```text
Each opponent discards a card.
```

### Candidate A

```text
Each player discards a card.
```

### Candidate B

```text
Every opponent discards a card.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share each_opponent; the other candidate uses each_player.

---

## DIAG-09 — zone

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Row SHA-256:** `f4140344340960f948f90abb703291bef7d0eec1d6182fac2a761dd7f96e39ce`

### Anchor

```text
Return target creature card from your graveyard to your hand.
```

### Candidate A

```text
Put target creature card from your graveyard into your hand.
```

### Candidate B

```text
Return target creature card from your graveyard to the battlefield.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share from_graveyard_to_hand; the other candidate uses from_graveyard_to_battlefield.

---

## DIAG-10 — zone

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Row SHA-256:** `f0c56efc9b45a3ae7da5c2f20a87b93dfea691598061caceed2b3edbdff73c56`

### Anchor

```text
Return target creature card from your graveyard to the battlefield.
```

### Candidate A

```text
Return target creature card from your graveyard to your hand.
```

### Candidate B

```text
Put target creature card from your graveyard onto the battlefield.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share from_graveyard_to_battlefield; the other candidate uses from_graveyard_to_hand.

---

## DIAG-11 — zone

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Row SHA-256:** `6cd259aa02268e43a54d4b5ffa245205f987bd67a9bd2b598352bf706de970c8`

### Anchor

```text
Put target card from exile into its owner's graveyard.
```

### Candidate A

```text
Move target exiled card to its owner's graveyard.
```

### Candidate B

```text
Put target card from exile into its owner's hand.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share from_exile_to_graveyard; the other candidate uses from_exile_to_hand.

---

## DIAG-12 — zone

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Row SHA-256:** `02484463db07bb47bb582c6589457ab337854b943e6642c99e93c80e2a62b703`

### Anchor

```text
Search your library for a card, reveal it, and put it into your hand.
```

### Candidate A

```text
Return target creature card from your graveyard to your hand.
```

### Candidate B

```text
Search your library for a card and put it into your hand.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share from_library_to_hand; the other candidate uses from_graveyard_to_hand.

---

## DIAG-13 — target_eligibility

**Question:** Which candidate has the same targeting restriction as the anchor?
**Row SHA-256:** `7c52a6233738ba2594c78fe51826350f9276eb98707b39c2089fdfd787582777`

### Anchor

```text
Destroy target nonland permanent.
```

### Candidate A

```text
Destroy target permanent that isn't a land.
```

### Candidate B

```text
Destroy target permanent.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share nonland_permanent; the other candidate uses any_permanent.

---

## DIAG-14 — target_eligibility

**Question:** Which candidate has the same targeting restriction as the anchor?
**Row SHA-256:** `b4a0ecf549f88500908d3d67c20003f0c635a5db570d33c0eefb3d5396a7b0ff`

### Anchor

```text
Destroy target creature an opponent controls.
```

### Candidate A

```text
Destroy target creature you control.
```

### Candidate B

```text
Destroy target creature you don't control.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share opponent_controls; the other candidate uses you_control.

---

## DIAG-15 — target_eligibility

**Question:** Which candidate has the same targeting restriction as the anchor?
**Row SHA-256:** `392dd201476be880ee00721dfc8289b7ccfa0bdb08c1937038061e5726950808`

### Anchor

```text
Exile target creature.
```

### Candidate A

```text
Exile a target creature.
```

### Candidate B

```text
Exile target artifact or enchantment.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share creature; the other candidate uses artifact_or_enchantment.

---

## DIAG-16 — target_eligibility

**Question:** Which candidate has the same targeting restriction as the anchor?
**Row SHA-256:** `113a2b3a793ac038f0f2fe5f9e84e871ce8c48676262425fb86decb4b1910a78`

### Anchor

```text
Tap target creature.
```

### Candidate A

```text
Tap target permanent.
```

### Candidate B

```text
Tap a target creature.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share creature; the other candidate uses any_permanent.

---

## DIAG-17 — operation

**Question:** Which candidate performs the same operation as the anchor?
**Row SHA-256:** `2e929b0fbdbfe358e4da0722bd9e624629d48d612e7c0b2b0ea3a5b78d29cffe`

### Anchor

```text
Exile target creature.
```

### Candidate A

```text
Exile target creature.
```

### Candidate B

```text
Destroy target creature.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share exile; the other candidate uses destroy.

---

## DIAG-18 — operation

**Question:** Which candidate performs the same operation as the anchor?
**Row SHA-256:** `e07991f8492ae57b882fd5e1babed6f4ef2ede821809716cd74e50de23f60a6f`

### Anchor

```text
Draw two cards.
```

### Candidate A

```text
Mill two cards.
```

### Candidate B

```text
Draw two cards.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share draw; the other candidate uses mill.

---

## DIAG-19 — operation

**Question:** Which candidate performs the same operation as the anchor?
**Row SHA-256:** `7da9402dcd5491bcc4f75b92182dbd762406730e39e8a98574c499a19f437d40`

### Anchor

```text
This spell deals 2 damage to target player.
```

### Candidate A

```text
This spell deals 2 damage to target player.
```

### Candidate B

```text
Target player loses 2 life.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share damage; the other candidate uses lose_life.

---

## DIAG-20 — operation

**Question:** Which candidate performs the same operation as the anchor?
**Row SHA-256:** `0c58f42677c8ff26968fc0ab61ccbf526bc3961dc6e416422902cf5c1089218d`

### Anchor

```text
Destroy target artifact.
```

### Candidate A

```text
Return target artifact to its owner's hand.
```

### Candidate B

```text
Destroy target artifact.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share destroy; the other candidate uses return.

---

## DIAG-21 — duration

**Question:** Which candidate has the same duration as the anchor?
**Row SHA-256:** `1722a7b628db116bb2c885d6caefe6ae3337c62246214d24aed4025d87291b70`

### Anchor

```text
Target creature gets +2/+2 until end of turn.
```

### Candidate A

```text
Target creature gets +2/+2 until the end of this turn.
```

### Candidate B

```text
Target creature gets +2/+2 until your next turn.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share end_of_turn; the other candidate uses next_turn.

---

## DIAG-22 — duration

**Question:** Which candidate has the same duration as the anchor?
**Row SHA-256:** `ffed2ace062c54a875e7f83a5718ac5c33de9ba050e71b9cf437e6b367798d1b`

### Anchor

```text
Target creature gets +2/+2 for as long as you control an artifact.
```

### Candidate A

```text
Target creature gets +2/+2 until end of turn.
```

### Candidate B

```text
Target creature gets +2/+2 while you control an artifact.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share while_condition; the other candidate uses end_of_turn.

---

## DIAG-23 — duration

**Question:** Which candidate has the same duration as the anchor?
**Row SHA-256:** `c99352c9d4819ed84eb3fa52d8968d249b680a46859a765104f877ede1a3e2fd`

### Anchor

```text
You may play the exiled card until the end of your next turn.
```

### Candidate A

```text
You may play the exiled card until your next turn ends.
```

### Candidate B

```text
You may play the exiled card this turn.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and the matching candidate share end_of_next_turn; the other candidate uses end_of_turn.

---

## DIAG-24 — duration

**Question:** Which candidate has the same duration as the anchor?
**Row SHA-256:** `7dca824d9f7e1dc3d982eb465bc94183edd24f11c8e5b5348891616e8ebae1d2`

### Anchor

```text
Target creature gets +2/+2 until end of combat.
```

### Candidate A

```text
Target creature gets +2/+2 until end of turn.
```

### Candidate B

```text
Target creature gets +2/+2 until combat ends.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and the matching candidate share end_of_combat; the other candidate uses end_of_turn.

---
