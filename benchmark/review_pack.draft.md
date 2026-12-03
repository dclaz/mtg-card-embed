# EMB-1 calibration review pack (draft)

This is a score-blind review pack generated from the draft bank. It is not an approval record.
Reviewers must resolve IDs, verify evidence spans and independently decide each case before
consulting the proposed answer. Do not use embedding outputs for this review.

## CAL-01 — trigger_event / enters_vs_dies

**Question:** Does it trigger when this creature enters?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_01`  
**Row SHA-256:** `a808be8996b628ab6ab1f1c4ee4d13ad99c840cc4d5a681ee961b6e967752629`

### Anchor
- Key: `authored_fixture:CAL-01/anchor:0` from `authored_calibration_v1`
- Normalised value: `enters`
- Evidence: `authored_excerpt` `CAL-01/anchor/rules_text` [0, 39)

```text
When this creature enters, draw a card.
```

### Candidate A
- Key: `authored_fixture:CAL-01/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `enters`
- Evidence: `authored_excerpt` `CAL-01/candidate_a/rules_text` [0, 43)

```text
When this creature enters, you gain 3 life.
```

### Candidate B
- Key: `authored_fixture:CAL-01/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `dies`
- Evidence: `authored_excerpt` `CAL-01/candidate_b/rules_text` [0, 41)

```text
When this creature dies, you gain 3 life.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A trigger when the creature enters; candidate B triggers when it dies.

**Independent reviewer verdict:** pending

---

## CAL-02 — trigger_event / cast_vs_enters

**Question:** Does it trigger on casting an instant or sorcery?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_02`  
**Row SHA-256:** `cbd348da24f832d100b5d03124fb6c3d06b73109b45abd1c766d7440b18ca258`

### Anchor
- Key: `authored_fixture:CAL-02/anchor:0` from `authored_calibration_v1`
- Normalised value: `cast_instant_or_sorcery`
- Evidence: `authored_excerpt` `CAL-02/anchor/rules_text` [0, 89)

```text
Whenever you cast an instant or sorcery spell, create a 1/1 red Elemental creature token.
```

### Candidate A
- Key: `authored_fixture:CAL-02/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `permanent_enters`
- Evidence: `authored_excerpt` `CAL-02/candidate_a/rules_text` [0, 34)

```text
When this creature enters, scry 2.
```

### Candidate B
- Key: `authored_fixture:CAL-02/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `cast_instant_or_sorcery`
- Evidence: `authored_excerpt` `CAL-02/candidate_b/rules_text` [0, 54)

```text
Whenever you cast an instant or sorcery spell, scry 2.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B trigger on casting an instant or sorcery spell; candidate A triggers when the creature enters.

**Independent reviewer verdict:** pending

---

## CAL-03 — affected_player_set / each_opponent_vs_target_opponent

**Question:** Does it affect each opponent, with no target?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_03`  
**Row SHA-256:** `160e3ff196aea8d60d1bef38190688f9d3f4bfc633a0d8671a8538a577c9cdf9`

### Anchor
- Key: `authored_fixture:CAL-03/anchor:0` from `authored_calibration_v1`
- Normalised value: `each_opponent`
- Evidence: `authored_excerpt` `CAL-03/anchor/rules_text` [0, 54)

```text
Whenever you cast a spell, each opponent loses 1 life.
```

### Candidate A
- Key: `authored_fixture:CAL-03/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `each_opponent`
- Evidence: `authored_excerpt` `CAL-03/candidate_a/rules_text` [0, 57)

```text
When this creature enters, each opponent discards a card.
```

### Candidate B
- Key: `authored_fixture:CAL-03/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `target_opponent`
- Evidence: `authored_excerpt` `CAL-03/candidate_b/rules_text` [0, 59)

```text
When this creature enters, target opponent discards a card.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A affect each opponent; candidate B affects one targeted opponent.

**Independent reviewer verdict:** pending

---

## CAL-04 — affected_player_set / each_player_vs_each_opponent

**Question:** Does it affect each player, including you?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_04`  
**Row SHA-256:** `b2b420bb4319d4bc38c990d71d17c0faa23fdc66f8af8a53a0f96c62586d8f8b`

### Anchor
- Key: `authored_fixture:CAL-04/anchor:0` from `authored_calibration_v1`
- Normalised value: `each_player`
- Evidence: `authored_excerpt` `CAL-04/anchor/rules_text` [0, 28)

```text
Each player discards a card.
```

### Candidate A
- Key: `authored_fixture:CAL-04/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `each_opponent`
- Evidence: `authored_excerpt` `CAL-04/candidate_a/rules_text` [0, 54)

```text
When this creature enters, each opponent loses 2 life.
```

### Candidate B
- Key: `authored_fixture:CAL-04/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `each_player`
- Evidence: `authored_excerpt` `CAL-04/candidate_b/rules_text` [0, 52)

```text
When this creature enters, each player loses 2 life.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B affect each player; candidate A affects each opponent only.

**Independent reviewer verdict:** pending

---

## CAL-05 — source_zone / graveyard_vs_battlefield_source

**Question:** Does it return a card from your graveyard to your hand?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_05`  
**Row SHA-256:** `582dda98706f0bffaaa421b5887f159c96e7d64ff1467d54707d461d83ee021c`

### Anchor
- Key: `authored_fixture:CAL-05/anchor:0` from `authored_calibration_v1`
- Normalised value: `graveyard_to_hand`
- Evidence: `authored_excerpt` `CAL-05/anchor/rules_text` [0, 61)

```text
Return target artifact card from your graveyard to your hand.
```

### Candidate A
- Key: `authored_fixture:CAL-05/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `graveyard_to_hand`
- Evidence: `authored_excerpt` `CAL-05/candidate_a/rules_text` [0, 71)

```text
{2}, {T}: Return target creature card from your graveyard to your hand.
```

### Candidate B
- Key: `authored_fixture:CAL-05/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `battlefield_to_hand`
- Evidence: `authored_excerpt` `CAL-05/candidate_b/rules_text` [0, 53)

```text
{2}, {T}: Return target creature to its owner's hand.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A return a card from the graveyard to a hand; candidate B returns a battlefield creature to its owner's hand.

**Independent reviewer verdict:** pending

---

## CAL-06 — destination_zone / graveyard_to_battlefield_vs_hand

**Question:** Does the card go from the graveyard onto the battlefield?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_06`  
**Row SHA-256:** `a8052a02a672dce700e5eadc46551337ad02e36d02d62bc6d6b00f300ed9bba7`

### Anchor
- Key: `authored_fixture:CAL-06/anchor:0` from `authored_calibration_v1`
- Normalised value: `graveyard_to_battlefield`
- Evidence: `authored_excerpt` `CAL-06/anchor/rules_text` [0, 94)

```text
When this creature enters, return target creature card from your graveyard to the battlefield.
```

### Candidate A
- Key: `authored_fixture:CAL-06/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `graveyard_to_hand`
- Evidence: `authored_excerpt` `CAL-06/candidate_a/rules_text` [0, 61)

```text
Return target artifact card from your graveyard to your hand.
```

### Candidate B
- Key: `authored_fixture:CAL-06/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `graveyard_to_battlefield`
- Evidence: `authored_excerpt` `CAL-06/candidate_b/rules_text` [0, 67)

```text
Return target artifact card from your graveyard to the battlefield.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B move a graveyard card to the battlefield; candidate A moves it to a hand.

**Independent reviewer verdict:** pending

---

## CAL-07 — target_eligibility / opponent_controlled_vs_controller_controlled

**Question:** Is the target limited to what an opponent controls?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_07`  
**Row SHA-256:** `62c37ff7e90ecb6042cfe842b8aa69d5cc997f188656a269c06a115bcc048f80`

### Anchor
- Key: `authored_fixture:CAL-07/anchor:0` from `authored_calibration_v1`
- Normalised value: `opponent_controls`
- Evidence: `authored_excerpt` `CAL-07/anchor/rules_text` [0, 81)

```text
Whenever equipped creature attacks, destroy target creature an opponent controls.
```

### Candidate A
- Key: `authored_fixture:CAL-07/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `opponent_controls`
- Evidence: `authored_excerpt` `CAL-07/candidate_a/rules_text` [0, 43)

```text
Exile target artifact an opponent controls.
```

### Candidate B
- Key: `authored_fixture:CAL-07/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `controller_controls`
- Evidence: `authored_excerpt` `CAL-07/candidate_b/rules_text` [0, 34)

```text
Exile target artifact you control.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A target an object an opponent controls; candidate B targets an artifact you control.

**Independent reviewer verdict:** pending

---

## CAL-08 — target_eligibility / nonland_vs_any_permanent

**Question:** Is the target limited to nonland permanents?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_08`  
**Row SHA-256:** `279cbcceb82c41b27eae05d37dbec9f83c7977c824cd6dfe7e17fa7b5986808f`

### Anchor
- Key: `authored_fixture:CAL-08/anchor:0` from `authored_calibration_v1`
- Normalised value: `nonland_permanent`
- Evidence: `authored_excerpt` `CAL-08/anchor/rules_text` [0, 33)

```text
Destroy target nonland permanent.
```

### Candidate A
- Key: `authored_fixture:CAL-08/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `any_permanent`
- Evidence: `authored_excerpt` `CAL-08/candidate_a/rules_text` [0, 50)

```text
When this creature enters, exile target permanent.
```

### Candidate B
- Key: `authored_fixture:CAL-08/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `nonland_permanent`
- Evidence: `authored_excerpt` `CAL-08/candidate_b/rules_text` [0, 58)

```text
When this creature enters, exile target nonland permanent.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B require a nonland permanent; candidate A can exile any permanent, including a land.

**Independent reviewer verdict:** pending

---

## CAL-09 — operation / exile_vs_destroy

**Question:** Is the removal exile?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_09`  
**Row SHA-256:** `b623525b1f42963ce33793e6912ad7489a25f067209134652ee138762bfdd886`

### Anchor
- Key: `authored_fixture:CAL-09/anchor:0` from `authored_calibration_v1`
- Normalised value: `exile`
- Evidence: `authored_excerpt` `CAL-09/anchor/rules_text` [0, 22)

```text
Exile target creature.
```

### Candidate A
- Key: `authored_fixture:CAL-09/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `exile`
- Evidence: `authored_excerpt` `CAL-09/candidate_a/rules_text` [0, 37)

```text
Exile target artifact or enchantment.
```

### Candidate B
- Key: `authored_fixture:CAL-09/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `destroy`
- Evidence: `authored_excerpt` `CAL-09/candidate_b/rules_text` [0, 39)

```text
Destroy target artifact or enchantment.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A exile the target; candidate B destroys it.

**Independent reviewer verdict:** pending

---

## CAL-10 — operation / draw_vs_mill

**Question:** Is the action drawing?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_10`  
**Row SHA-256:** `6387eb9cc76f74ecb408ded774ba24dade93966bafe66646954858e1eced2e99`

### Anchor
- Key: `authored_fixture:CAL-10/anchor:0` from `authored_calibration_v1`
- Normalised value: `draw`
- Evidence: `authored_excerpt` `CAL-10/anchor/rules_text` [0, 15)

```text
Draw two cards.
```

### Candidate A
- Key: `authored_fixture:CAL-10/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `mill`
- Evidence: `authored_excerpt` `CAL-10/candidate_a/rules_text` [0, 44)

```text
When this creature enters, mill three cards.
```

### Candidate B
- Key: `authored_fixture:CAL-10/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `draw`
- Evidence: `authored_excerpt` `CAL-10/candidate_b/rules_text` [0, 44)

```text
When this creature enters, draw three cards.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B draw cards; candidate A mills cards.

**Independent reviewer verdict:** pending

---

## CAL-11 — duration / current_turn_vs_next_turn

**Question:** Does it expire at end of this turn?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_11`  
**Row SHA-256:** `3e983868092cea9fa3eb07c859527c9bc38146d263e3bec5a4b33e7f132d1744`

### Anchor
- Key: `authored_fixture:CAL-11/anchor:0` from `authored_calibration_v1`
- Normalised value: `end_of_turn`
- Evidence: `authored_excerpt` `CAL-11/anchor/rules_text` [0, 45)

```text
Target creature gets -3/-0 until end of turn.
```

### Candidate A
- Key: `authored_fixture:CAL-11/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `end_of_turn`
- Evidence: `authored_excerpt` `CAL-11/candidate_a/rules_text` [0, 61)

```text
Creatures your opponents control get -1/-0 until end of turn.
```

### Candidate B
- Key: `authored_fixture:CAL-11/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `end_of_next_turn`
- Evidence: `authored_excerpt` `CAL-11/candidate_b/rules_text` [0, 64)

```text
Creatures your opponents control get -1/-0 until your next turn.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A expire at end of turn; candidate B lasts until your next turn begins.

**Independent reviewer verdict:** pending

---

## CAL-12 — duration / while_condition_vs_fixed_expiry

**Question:** Does it last while the source stays tapped?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_12`  
**Row SHA-256:** `e3a7b50760d33b81cfb4744c53499e093f82a099bbb3e893da733b3b72ff4691`

### Anchor
- Key: `authored_fixture:CAL-12/anchor:0` from `authored_calibration_v1`
- Normalised value: `while_condition_holds`
- Evidence: `authored_excerpt` `CAL-12/anchor/rules_text` [0, 147)

```text
You may choose not to untap this artifact during your untap step.
{3}, {T}: Target creature gets +1/-1 for as long as this artifact remains tapped.
```

### Candidate A
- Key: `authored_fixture:CAL-12/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `end_of_turn`
- Evidence: `authored_excerpt` `CAL-12/candidate_a/rules_text` [0, 51)

```text
{T}: Target creature can't block until end of turn.
```

### Candidate B
- Key: `authored_fixture:CAL-12/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `while_condition_holds`
- Evidence: `authored_excerpt` `CAL-12/candidate_b/rules_text` [0, 77)

```text
{T}: Target creature can't block for as long as this creature remains tapped.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B last while a stated source-based condition holds; candidate A ends at a fixed point (end of turn).

**Independent reviewer verdict:** pending

---

## CAL-13 — choice_actor / sacrifice_chooser

**Question:** Does the sacrificing player choose what's sacrificed?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_13`  
**Row SHA-256:** `5895b16f58fcef2d6b584ec06ec935f378a801b6ac1471caa744bd19448f9833`

### Anchor
- Key: `authored_fixture:CAL-13/anchor:0` from `authored_calibration_v1`
- Normalised value: `sacrificing_player_chooses`
- Evidence: `authored_excerpt` `CAL-13/anchor/rules_text` [0, 54)

```text
Target opponent sacrifices a creature of their choice.
```

### Candidate A
- Key: `authored_fixture:CAL-13/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `sacrificing_player_chooses`
- Evidence: `authored_excerpt` `CAL-13/candidate_a/rules_text` [0, 56)

```text
Each opponent sacrifices an enchantment of their choice.
```

### Candidate B
- Key: `authored_fixture:CAL-13/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `effect_controller_chooses`
- Evidence: `authored_excerpt` `CAL-13/candidate_b/rules_text` [0, 89)

```text
For each opponent, choose an enchantment that player controls. That player sacrifices it.
```

**Proposed answer:** `A`

**Proposed rationale:** The sacrificing player chooses in the anchor and candidate A; the effect's controller chooses in candidate B.

**Independent reviewer verdict:** pending

---

## CAL-14 — selection_mechanism / affected_creature

**Question:** Is the creature chosen without targeting?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_14`  
**Row SHA-256:** `dd233cc3217407b25e7d88fd36801f584653d79068805c29eae09dc48f5a1617`

### Anchor
- Key: `authored_fixture:CAL-14/anchor:0` from `authored_calibration_v1`
- Normalised value: `choose_without_target`
- Evidence: `authored_excerpt` `CAL-14/anchor/rules_text` [0, 55)

```text
Choose a creature. It gets −2/−2 until end of turn.
```

### Candidate A
- Key: `authored_fixture:CAL-14/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `target`
- Evidence: `authored_excerpt` `CAL-14/candidate_a/rules_text` [0, 38)

```text
Target creature can't block this turn.
```

### Candidate B
- Key: `authored_fixture:CAL-14/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `choose_without_target`
- Evidence: `authored_excerpt` `CAL-14/candidate_b/rules_text` [0, 44)

```text
Choose a creature. It can't block this turn.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B choose a creature without targeting it; candidate A explicitly targets it.

**Independent reviewer verdict:** pending

---

## CAL-15 — optionality / optional_draw

**Question:** Is the draw optional?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_15`  
**Row SHA-256:** `abe00b6977f547052c423dfe5fb8e3f70671432ea6b23f1d9f212348d97c520e`

### Anchor
- Key: `authored_fixture:CAL-15/anchor:0` from `authored_calibration_v1`
- Normalised value: `optional`
- Evidence: `authored_excerpt` `CAL-15/anchor/rules_text` [0, 52)

```text
Whenever this creature attacks, you may draw a card.
```

### Candidate A
- Key: `authored_fixture:CAL-15/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `optional`
- Evidence: `authored_excerpt` `CAL-15/candidate_a/rules_text` [0, 50)

```text
When this creature enters, you may draw two cards.
```

### Candidate B
- Key: `authored_fixture:CAL-15/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `mandatory`
- Evidence: `authored_excerpt` `CAL-15/candidate_b/rules_text` [0, 42)

```text
When this creature enters, draw two cards.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A make the draw optional; candidate B makes it mandatory.

**Independent reviewer verdict:** pending

---

## CAL-16 — condition_timing / intervening_condition

**Question:** Is it an intervening-if (checked on trigger and on resolution)?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_16`  
**Row SHA-256:** `35992fbbb887c996e68b443dfaf1e5610ffcbd4af2cbcea3c163cf0a9d7a9176`

### Anchor
- Key: `authored_fixture:CAL-16/anchor:0` from `authored_calibration_v1`
- Normalised value: `intervening_condition`
- Evidence: `authored_excerpt` `CAL-16/anchor/rules_text` [0, 85)

```text
At the beginning of your upkeep, if you control three or more creatures, draw a card.
```

### Candidate A
- Key: `authored_fixture:CAL-16/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `resolution_condition`
- Evidence: `authored_excerpt` `CAL-16/candidate_a/rules_text` [0, 78)

```text
At the beginning of your end step, you gain 2 life if you control an artifact.
```

### Candidate B
- Key: `authored_fixture:CAL-16/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `intervening_condition`
- Evidence: `authored_excerpt` `CAL-16/candidate_b/rules_text` [0, 79)

```text
At the beginning of your end step, if you control an artifact, you gain 2 life.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B place the condition on the triggered ability; candidate A checks it only on resolution.

**Independent reviewer verdict:** pending

---

## CAL-17 — event_model / replacement_vs_trigger

**Question:** Is it a replacement effect?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_17`  
**Row SHA-256:** `e2826f846530a790aba5819523ab9048b80f70f702448395135c5e6a927efaf5`

### Anchor
- Key: `authored_fixture:CAL-17/anchor:0` from `authored_calibration_v1`
- Normalised value: `replacement`
- Evidence: `authored_excerpt` `CAL-17/anchor/rules_text` [0, 58)

```text
If you would draw a card, create a Treasure token instead.
```

### Candidate A
- Key: `authored_fixture:CAL-17/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `replacement`
- Evidence: `authored_excerpt` `CAL-17/candidate_a/rules_text` [0, 54)

```text
If a creature you control would die, exile it instead.
```

### Candidate B
- Key: `authored_fixture:CAL-17/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `triggered`
- Evidence: `authored_excerpt` `CAL-17/candidate_b/rules_text` [0, 47)

```text
Whenever a creature you control dies, exile it.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A replace an event; candidate B triggers after the event.

**Independent reviewer verdict:** pending

---

## CAL-18 — functioning_zone / graveyard_activation

**Question:** Does the ability work from the graveyard?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_18`  
**Row SHA-256:** `4b3362de0c25fce7d06bc4022516ed0d0afdc86fc4f3ee107d318a9f52a8d815`

### Anchor
- Key: `authored_fixture:CAL-18/anchor:0` from `authored_calibration_v1`
- Normalised value: `graveyard_activation`
- Evidence: `authored_excerpt` `CAL-18/anchor/rules_text` [0, 58)

```text
{2}{B}: Return this card from your graveyard to your hand.
```

### Candidate A
- Key: `authored_fixture:CAL-18/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `battlefield_activation`
- Evidence: `authored_excerpt` `CAL-18/candidate_a/rules_text` [0, 68)

```text
{1}, Sacrifice this creature: Create a 1/1 black Rat creature token.
```

### Candidate B
- Key: `authored_fixture:CAL-18/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `graveyard_activation`
- Evidence: `authored_excerpt` `CAL-18/candidate_b/rules_text` [0, 80)

```text
{1}, Exile this card from your graveyard: Create a 1/1 black Rat creature token.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B work from the graveyard; candidate A works on the battlefield.

**Independent reviewer verdict:** pending

---

## CAL-19 — cost_or_effect / sacrifice_cost

**Question:** Is sacrifice part of the cost, before the colon?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_19`  
**Row SHA-256:** `80d02bbc0f930c441d90145d5a4cddf7ee18f6c4ecd68c743033346aa75ad896`

### Anchor
- Key: `authored_fixture:CAL-19/anchor:0` from `authored_calibration_v1`
- Normalised value: `sacrifice_cost`
- Evidence: `authored_excerpt` `CAL-19/anchor/rules_text` [0, 34)

```text
Sacrifice a creature: Draw a card.
```

### Candidate A
- Key: `authored_fixture:CAL-19/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `sacrifice_cost`
- Evidence: `authored_excerpt` `CAL-19/candidate_a/rules_text` [0, 44)

```text
{1}, Sacrifice an artifact: You gain 2 life.
```

### Candidate B
- Key: `authored_fixture:CAL-19/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `sacrifice_effect`
- Evidence: `authored_excerpt` `CAL-19/candidate_b/rules_text` [0, 55)

```text
{1}: Sacrifice an artifact. If you do, you gain 2 life.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A sacrifice as an activation cost; candidate B sacrifices as an effect.

**Independent reviewer verdict:** pending

---

## CAL-20 — variable_source / x_chosen_on_cast

**Question:** Is X chosen while casting?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_20`  
**Row SHA-256:** `23799ed193a6c0aef1a998c89a482bb7e2a47dfa8ef7718c4d7543db94e0835c`

### Anchor
- Key: `authored_fixture:CAL-20/anchor:0` from `authored_calibration_v1`
- Normalised value: `x_chosen_on_cast`
- Evidence: `authored_excerpt` `CAL-20/anchor/rules_text` [0, 59)

```text
Mana cost: {X}{R}. This spell deals X damage to any target.
```

### Candidate A
- Key: `authored_fixture:CAL-20/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `x_from_game_quantity`
- Evidence: `authored_excerpt` `CAL-20/candidate_a/rules_text` [0, 81)

```text
Mana cost: {2}{G}. You gain X life, where X is the number of Forests you control.
```

### Candidate B
- Key: `authored_fixture:CAL-20/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `x_chosen_on_cast`
- Evidence: `authored_excerpt` `CAL-20/candidate_b/rules_text` [0, 35)

```text
Mana cost: {X}{G}. You gain X life.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B choose X during casting; candidate A counts X from the game state.

**Independent reviewer verdict:** pending

---

## CAL-21 — referenced_object_function / token_sacrifice_to_draw

**Question:** Does the created token sacrifice to draw?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_21`  
**Row SHA-256:** `c2607df8f210ce740d907b69c0ce6f25283a19df1b1ee86642f5b4b90ebf03ea`

### Anchor
- Key: `authored_fixture:CAL-21/anchor:0` from `authored_calibration_v1`
- Normalised value: `sacrifice_to_draw`
- Evidence: `authored_excerpt` `CAL-21/anchor/rules_text` [0, 20)

```text
Create a Clue token.
```
- Evidence: `referenced_object` `CAL-21/anchor_token/rules_text` [0, 39)

```text
{2}, Sacrifice this token: Draw a card.
```

### Candidate A
- Key: `authored_fixture:CAL-21/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `sacrifice_to_draw`
- Evidence: `authored_excerpt` `CAL-21/candidate_a/rules_text` [0, 118)

```text
When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Draw a card."
```

### Candidate B
- Key: `authored_fixture:CAL-21/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `sacrifice_for_mana`
- Evidence: `authored_excerpt` `CAL-21/candidate_b/rules_text` [0, 132)

```text
When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Add one mana of any color."
```

**Proposed answer:** `A`

**Proposed rationale:** The Clue definition and candidate A allow sacrifice to draw; candidate B's Lore token sacrifices for mana.

**Independent reviewer verdict:** pending

---

## CAL-22 — linked_face_trigger / attack_trigger

**Question:** Does the back face trigger when you attack?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_22`  
**Row SHA-256:** `33da3fd4931956e2b00a4fd828c0429941e735d03d738da158d1a708c82f42e4`

### Anchor
- Key: `authored_fixture:CAL-22/anchor:0` from `authored_calibration_v1`
- Normalised value: `attack_trigger`
- Evidence: `authored_excerpt` `CAL-22/anchor/rules_text` [0, 13)

```text
{T}: Add {G}.
```
- Evidence: `linked_face` `CAL-22/anchor_linked/rules_text` [0, 41)

```text
Whenever you attack, create a Food token.
```

### Candidate A
- Key: `authored_fixture:CAL-22/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `cast_trigger`
- Evidence: `authored_excerpt` `CAL-22/candidate_a/rules_text` [0, 13)

```text
{T}: Add {U}.
```
- Evidence: `linked_face` `CAL-22/candidate_a_linked/rules_text` [0, 51)

```text
Whenever you cast a noncreature spell, draw a card.
```

### Candidate B
- Key: `authored_fixture:CAL-22/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `attack_trigger`
- Evidence: `authored_excerpt` `CAL-22/candidate_b/rules_text` [0, 13)

```text
{T}: Add {U}.
```
- Evidence: `linked_face` `CAL-22/candidate_b_linked/rules_text` [0, 33)

```text
Whenever you attack, draw a card.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor's and candidate B's back faces trigger when you attack; candidate A's back face triggers on casting a noncreature spell.

**Independent reviewer verdict:** pending

---

## CAL-23 — trigger_origin / command_zone_cast

**Question:** Is it limited to casting from the command zone?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_23`  
**Row SHA-256:** `ecdacbdd8219f3f1539b2d17ab80759616dcab4e31d0eb0b01b9c63c19d71f40`

### Anchor
- Key: `authored_fixture:CAL-23/anchor:0` from `authored_calibration_v1`
- Normalised value: `command_zone_cast`
- Evidence: `authored_excerpt` `CAL-23/anchor/rules_text` [0, 68)

```text
Whenever you cast your commander from the command zone, draw a card.
```

### Candidate A
- Key: `authored_fixture:CAL-23/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `command_zone_cast`
- Evidence: `authored_excerpt` `CAL-23/candidate_a/rules_text` [0, 72)

```text
Whenever you cast your commander from the command zone, you gain 2 life.
```

### Candidate B
- Key: `authored_fixture:CAL-23/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `any_zone_cast`
- Evidence: `authored_excerpt` `CAL-23/candidate_b/rules_text` [0, 50)

```text
Whenever you cast your commander, you gain 2 life.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A restrict the cast to the command zone; candidate B can trigger from any zone.

**Independent reviewer verdict:** pending

---

## CAL-24 — duration / next_turn_permission

**Question:** Can you play it until the end of your next turn?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_24`  
**Row SHA-256:** `ff2104b03ce3bd0885a31debd78be92d6e99b6456ee6675265d8eaf9d4364887`

### Anchor
- Key: `authored_fixture:CAL-24/anchor:0` from `authored_calibration_v1`
- Normalised value: `end_of_next_turn`
- Evidence: `authored_excerpt` `CAL-24/anchor/rules_text` [0, 84)

```text
Exile the top card of your library. You may play it until the end of your next turn.
```

### Candidate A
- Key: `authored_fixture:CAL-24/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `end_of_current_turn`
- Evidence: `authored_excerpt` `CAL-24/candidate_a/rules_text` [0, 96)

```text
When this creature enters, exile the top two cards of your library. You may play them this turn.
```

### Candidate B
- Key: `authored_fixture:CAL-24/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `end_of_next_turn`
- Evidence: `authored_excerpt` `CAL-24/candidate_b/rules_text` [0, 118)

```text
When this creature enters, exile the top two cards of your library. You may play them until the end of your next turn.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B expire at the end of the next turn; candidate A expires this turn.

**Independent reviewer verdict:** pending

---

## CAL-25 — harm_type / damage_vs_life_loss

**Question:** Is the harm damage rather than life loss?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_25`  
**Row SHA-256:** `37ce38539f3d331677e2574c05e761242ba31940b119debf0eb4445e3028b914`

### Anchor
- Key: `authored_fixture:CAL-25/anchor:0` from `authored_calibration_v1`
- Normalised value: `damage`
- Evidence: `authored_excerpt` `CAL-25/anchor/rules_text` [0, 46)

```text
This creature deals 2 damage to target player.
```

### Candidate A
- Key: `authored_fixture:CAL-25/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `damage`
- Evidence: `authored_excerpt` `CAL-25/candidate_a/rules_text` [0, 56)

```text
Draw a card. This spell deals 1 damage to each opponent.
```

### Candidate B
- Key: `authored_fixture:CAL-25/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `life_loss`
- Evidence: `authored_excerpt` `CAL-25/candidate_b/rules_text` [0, 40)

```text
Draw a card. Each opponent loses 1 life.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A deal damage; candidate B causes life loss.

**Independent reviewer verdict:** pending

---

## CAL-26 — entry_method / cast_vs_put

**Question:** Is the creature cast rather than put onto the battlefield?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_26`  
**Row SHA-256:** `0527422ced57f2f73e68fbf0d5a37dec2a60c8b59684b66d977d018ad063a40f`

### Anchor
- Key: `authored_fixture:CAL-26/anchor:0` from `authored_calibration_v1`
- Normalised value: `cast`
- Evidence: `authored_excerpt` `CAL-26/anchor/rules_text` [0, 49)

```text
You may cast creature spells from your graveyard.
```

### Candidate A
- Key: `authored_fixture:CAL-26/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `put_onto_battlefield`
- Evidence: `authored_excerpt` `CAL-26/candidate_a/rules_text` [0, 115)

```text
When this creature dies, you may put a creature card with mana value 3 or less from your hand onto the battlefield.
```

### Candidate B
- Key: `authored_fixture:CAL-26/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `cast`
- Evidence: `authored_excerpt` `CAL-26/candidate_b/rules_text` [0, 125)

```text
When this creature dies, you may cast a creature spell with mana value 3 or less from your hand without paying its mana cost.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B cast the creature; candidate A puts it directly onto the battlefield.

**Independent reviewer verdict:** pending

---

## CAL-27 — effect_permanence / counter_vs_temporary

**Question:** Is the boost a permanent counter?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_27`  
**Row SHA-256:** `115b0b8ac6bf25ebd2913b18d7c756375b64892f308268d6d3c6d7f641554574`

### Anchor
- Key: `authored_fixture:CAL-27/anchor:0` from `authored_calibration_v1`
- Normalised value: `permanent_counter`
- Evidence: `authored_excerpt` `CAL-27/anchor/rules_text` [0, 66)

```text
When this creature enters, put a +1/+1 counter on target creature.
```

### Candidate A
- Key: `authored_fixture:CAL-27/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `permanent_counter`
- Evidence: `authored_excerpt` `CAL-27/candidate_a/rules_text` [0, 66)

```text
Whenever you gain life, put two +1/+1 counters on target creature.
```

### Candidate B
- Key: `authored_fixture:CAL-27/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `until_end_of_turn`
- Evidence: `authored_excerpt` `CAL-27/candidate_b/rules_text` [0, 69)

```text
Whenever you gain life, target creature gets +2/+2 until end of turn.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A use counters; candidate B's boost wears off at end of turn.

**Independent reviewer verdict:** pending

---

## CAL-28 — trigger_subject / this_creature_vs_any

**Question:** Does it trigger only when this creature attacks?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_28`  
**Row SHA-256:** `b7acd6afb45a01c95ba1fa909615e0e0d7ac09eda2b76217cbe3dbd0530ce6b9`

### Anchor
- Key: `authored_fixture:CAL-28/anchor:0` from `authored_calibration_v1`
- Normalised value: `this_creature`
- Evidence: `authored_excerpt` `CAL-28/anchor/rules_text` [0, 74)

```text
Whenever this creature attacks, create a 1/1 white Soldier creature token.
```

### Candidate A
- Key: `authored_fixture:CAL-28/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `any_creature_you_control`
- Evidence: `authored_excerpt` `CAL-28/candidate_a/rules_text` [0, 48)

```text
Whenever a creature you control attacks, scry 1.
```

### Candidate B
- Key: `authored_fixture:CAL-28/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `this_creature`
- Evidence: `authored_excerpt` `CAL-28/candidate_b/rules_text` [0, 39)

```text
Whenever this creature attacks, scry 1.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B trigger on this creature; candidate A triggers for any attacking creature you control.

**Independent reviewer verdict:** pending

---

## CAL-29 — ability_class / mana_vs_nonmana

**Question:** Is it a mana ability?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_29`  
**Row SHA-256:** `6436743e305af473adc607563e080fb44382c5e17d102197f40da99944ced4b8`

### Anchor
- Key: `authored_fixture:CAL-29/anchor:0` from `authored_calibration_v1`
- Normalised value: `mana_ability`
- Evidence: `authored_excerpt` `CAL-29/anchor/rules_text` [0, 13)

```text
{T}: Add {G}.
```

### Candidate A
- Key: `authored_fixture:CAL-29/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `mana_ability`
- Evidence: `authored_excerpt` `CAL-29/candidate_a/rules_text` [0, 43)

```text
{T}, Pay 1 life: Add one mana of any color.
```

### Candidate B
- Key: `authored_fixture:CAL-29/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `nonmana_ability`
- Evidence: `authored_excerpt` `CAL-29/candidate_b/rules_text` [0, 24)

```text
{T}, Pay 1 life: Scry 1.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A add mana; candidate B adds no mana and uses the stack.

**Independent reviewer verdict:** pending

---

## CAL-30 — counter_target / spell_vs_ability

**Question:** Does it counter a spell?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_30`  
**Row SHA-256:** `0f46364b7162bcd2af0ca064f2304272d39c145ca3d18fa0a32dd284d6125cd3`

### Anchor
- Key: `authored_fixture:CAL-30/anchor:0` from `authored_calibration_v1`
- Normalised value: `spell`
- Evidence: `authored_excerpt` `CAL-30/anchor/rules_text` [0, 21)

```text
Counter target spell.
```

### Candidate A
- Key: `authored_fixture:CAL-30/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `ability`
- Evidence: `authored_excerpt` `CAL-30/candidate_a/rules_text` [0, 59)

```text
Counter target activated or triggered ability. Draw a card.
```

### Candidate B
- Key: `authored_fixture:CAL-30/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `spell`
- Evidence: `authored_excerpt` `CAL-30/candidate_b/rules_text` [0, 46)

```text
Counter target noncreature spell. Draw a card.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B counter spells; candidate A counters abilities.

**Independent reviewer verdict:** pending

---

## CAL-31 — return_controller / owner_vs_you

**Question:** Does it return under its owner's control?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_31`  
**Row SHA-256:** `61a1773321b622bacc876c27c0f0bc249f075d2dee781b437bc4c40a0c8fe37a`

### Anchor
- Key: `authored_fixture:CAL-31/anchor:0` from `authored_calibration_v1`
- Normalised value: `owner_control`
- Evidence: `authored_excerpt` `CAL-31/anchor/rules_text` [0, 116)

```text
Exile target creature. Return it to the battlefield under its owner's control at the beginning of the next end step.
```

### Candidate A
- Key: `authored_fixture:CAL-31/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `owner_control`
- Evidence: `authored_excerpt` `CAL-31/candidate_a/rules_text` [0, 91)

```text
Exile another target creature, then return it to the battlefield under its owner's control.
```

### Candidate B
- Key: `authored_fixture:CAL-31/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `your_control`
- Evidence: `authored_excerpt` `CAL-31/candidate_b/rules_text` [0, 84)

```text
Exile another target creature, then return it to the battlefield under your control.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A return under the owner's control; candidate B steals the creature.

**Independent reviewer verdict:** pending

---

## CAL-32 — ability_type / static_vs_triggered

**Question:** Is it a static ability?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_32`  
**Row SHA-256:** `eb15e3d47a6044bd8d5c3770e36c449dca6cb82abad96949460e0952fa5a819c`

### Anchor
- Key: `authored_fixture:CAL-32/anchor:0` from `authored_calibration_v1`
- Normalised value: `static`
- Evidence: `authored_excerpt` `CAL-32/anchor/rules_text` [0, 38)

```text
Other creatures you control get +1/+1.
```

### Candidate A
- Key: `authored_fixture:CAL-32/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `triggered`
- Evidence: `authored_excerpt` `CAL-32/candidate_a/rules_text` [0, 83)

```text
Whenever another creature you control enters, it gains vigilance until end of turn.
```

### Candidate B
- Key: `authored_fixture:CAL-32/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `static`
- Evidence: `authored_excerpt` `CAL-32/candidate_b/rules_text` [0, 43)

```text
Other creatures you control have vigilance.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B are static; candidate A is a trigger that applies only briefly.

**Independent reviewer verdict:** pending

---

## CAL-33 — keyword_equivalence / menace_semantics

**Question:** Does it mean menace, even if not named?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_33`  
**Row SHA-256:** `ad38c9aa4b50e0c48387fbdeca058fd3626c2c53717eda4a1e028b3f14f82e5e`

### Anchor
- Key: `authored_fixture:CAL-33/anchor:0` from `authored_calibration_v1`
- Normalised value: `menace`
- Evidence: `authored_excerpt` `CAL-33/anchor/rules_text` [0, 6)

```text
Menace
```

### Candidate A
- Key: `authored_fixture:CAL-33/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `menace`
- Evidence: `authored_excerpt` `CAL-33/candidate_a/rules_text` [0, 63)

```text
This creature can't be blocked except by two or more creatures.
```

### Candidate B
- Key: `authored_fixture:CAL-33/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `power_restriction`
- Evidence: `authored_excerpt` `CAL-33/candidate_b/rules_text` [0, 65)

```text
This creature can't be blocked by creatures with power 2 or less.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A use the same evasion rule; candidate B uses a different power restriction.

**Independent reviewer verdict:** pending

---

## CAL-34 — cost_type / additional_vs_alternative

**Question:** Is it an additional cost?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_34`  
**Row SHA-256:** `5019cae61aa9952c62ab6ecb8008bb7f6313bce0f04e2e44ba1d67f4853ed1fb`

### Anchor
- Key: `authored_fixture:CAL-34/anchor:0` from `authored_calibration_v1`
- Normalised value: `additional_cost`
- Evidence: `authored_excerpt` `CAL-34/anchor/rules_text` [0, 57)

```text
As an additional cost to cast this spell, discard a card.
```

### Candidate A
- Key: `authored_fixture:CAL-34/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `alternative_cost`
- Evidence: `authored_excerpt` `CAL-34/candidate_a/rules_text` [0, 75)

```text
You may exile a card from your hand rather than pay this spell's mana cost.
```

### Candidate B
- Key: `authored_fixture:CAL-34/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `additional_cost`
- Evidence: `authored_excerpt` `CAL-34/candidate_b/rules_text` [0, 70)

```text
As an additional cost to cast this spell, exile a card from your hand.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B use additional costs; candidate A replaces the mana cost.

**Independent reviewer verdict:** pending

---

## CAL-35 — count_scope / your_permanents_vs_all

**Question:** Does it count only what you control?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_35`  
**Row SHA-256:** `832b5c444355dcec3fffce857aedca649dbc3a562162c9ccb2c63eaa3fb85a0d`

### Anchor
- Key: `authored_fixture:CAL-35/anchor:0` from `authored_calibration_v1`
- Normalised value: `you_control`
- Evidence: `authored_excerpt` `CAL-35/anchor/rules_text` [0, 42)

```text
Draw a card for each creature you control.
```

### Candidate A
- Key: `authored_fixture:CAL-35/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `you_control`
- Evidence: `authored_excerpt` `CAL-35/candidate_a/rules_text` [0, 46)

```text
You gain 1 life for each artifact you control.
```

### Candidate B
- Key: `authored_fixture:CAL-35/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `all_players`
- Evidence: `authored_excerpt` `CAL-35/candidate_b/rules_text` [0, 53)

```text
You gain 1 life for each artifact on the battlefield.
```

**Proposed answer:** `A`

**Proposed rationale:** The anchor and candidate A count only your permanents; candidate B counts opponents' permanents too.

**Independent reviewer verdict:** pending

---

## CAL-36 — timing_restriction / sorcery_vs_frequency

**Question:** Is it limited to sorcery speed?

**Source kind:** `authored_fixture`  
**Family:** `authored_cal_36`  
**Row SHA-256:** `bcc042e0dcaf49b8a4a046ef6b738be79dc1cc1a35299ade0726ef495837749f`

### Anchor
- Key: `authored_fixture:CAL-36/anchor:0` from `authored_calibration_v1`
- Normalised value: `sorcery_speed`
- Evidence: `authored_excerpt` `CAL-36/anchor/rules_text` [0, 50)

```text
{2}, {T}: Draw a card. Activate only as a sorcery.
```

### Candidate A
- Key: `authored_fixture:CAL-36/candidate_a:0` from `authored_calibration_v1`
- Normalised value: `once_each_turn`
- Evidence: `authored_excerpt` `CAL-36/candidate_a/rules_text` [0, 78)

```text
{1}: This creature gets +1/+0 until end of turn. Activate only once each turn.
```

### Candidate B
- Key: `authored_fixture:CAL-36/candidate_b:0` from `authored_calibration_v1`
- Normalised value: `sorcery_speed`
- Evidence: `authored_excerpt` `CAL-36/candidate_b/rules_text` [0, 76)

```text
{1}: This creature gets +1/+0 until end of turn. Activate only as a sorcery.
```

**Proposed answer:** `B`

**Proposed rationale:** The anchor and candidate B use sorcery-speed timing; candidate A limits only how often.

**Independent reviewer verdict:** pending

---
