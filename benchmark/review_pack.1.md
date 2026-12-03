# EMB-1 calibration review pack

Choose which candidate matches the anchor on the property in the question. Record your answer before opening the answer key at the end. Use the text shown, not embedding scores. This pack is review material, not a sign-off record.

Each case shows its current row SHA-256 so an approval can be bound to the exact revision.

## Calibration cases: CAL-01–CAL-36

### CAL-01

**Facet:** `trigger_event`  
**Row SHA-256:** `a808be8996b628ab6ab1f1c4ee4d13ad99c840cc4d5a681ee961b6e967752629`

**Question:** Does it trigger when this creature enters?

**Anchor**

```text
When this creature enters, draw a card.
```

**Candidate A**

```text
When this creature enters, you gain 3 life.
```

**Candidate B**

```text
When this creature dies, you gain 3 life.
```

**Your answer:** ____

---

### CAL-02

**Facet:** `trigger_event`  
**Row SHA-256:** `cbd348da24f832d100b5d03124fb6c3d06b73109b45abd1c766d7440b18ca258`

**Question:** Does it trigger on casting an instant or sorcery?

**Anchor**

```text
Whenever you cast an instant or sorcery spell, create a 1/1 red Elemental creature token.
```

**Candidate A**

```text
When this creature enters, scry 2.
```

**Candidate B**

```text
Whenever you cast an instant or sorcery spell, scry 2.
```

**Your answer:** ____

---

### CAL-03

**Facet:** `affected_player_set`  
**Row SHA-256:** `160e3ff196aea8d60d1bef38190688f9d3f4bfc633a0d8671a8538a577c9cdf9`

**Question:** Does it affect each opponent, with no target?

**Anchor**

```text
Whenever you cast a spell, each opponent loses 1 life.
```

**Candidate A**

```text
When this creature enters, each opponent discards a card.
```

**Candidate B**

```text
When this creature enters, target opponent discards a card.
```

**Your answer:** ____

---

### CAL-04

**Facet:** `affected_player_set`  
**Row SHA-256:** `b2b420bb4319d4bc38c990d71d17c0faa23fdc66f8af8a53a0f96c62586d8f8b`

**Question:** Does it affect each player, including you?

**Anchor**

```text
Each player discards a card.
```

**Candidate A**

```text
When this creature enters, each opponent loses 2 life.
```

**Candidate B**

```text
When this creature enters, each player loses 2 life.
```

**Your answer:** ____

---

### CAL-05

**Facet:** `source_zone`  
**Row SHA-256:** `582dda98706f0bffaaa421b5887f159c96e7d64ff1467d54707d461d83ee021c`

**Question:** Does it return a card from your graveyard to your hand?

**Anchor**

```text
Return target artifact card from your graveyard to your hand.
```

**Candidate A**

```text
{2}, {T}: Return target creature card from your graveyard to your hand.
```

**Candidate B**

```text
{2}, {T}: Return target creature to its owner's hand.
```

**Your answer:** ____

---

### CAL-06

**Facet:** `destination_zone`  
**Row SHA-256:** `a8052a02a672dce700e5eadc46551337ad02e36d02d62bc6d6b00f300ed9bba7`

**Question:** Does the card go from the graveyard onto the battlefield?

**Anchor**

```text
When this creature enters, return target creature card from your graveyard to the battlefield.
```

**Candidate A**

```text
Return target artifact card from your graveyard to your hand.
```

**Candidate B**

```text
Return target artifact card from your graveyard to the battlefield.
```

**Your answer:** ____

---

### CAL-07

**Facet:** `target_eligibility`  
**Row SHA-256:** `62c37ff7e90ecb6042cfe842b8aa69d5cc997f188656a269c06a115bcc048f80`

**Question:** Is the target limited to what an opponent controls?

**Anchor**

```text
Whenever equipped creature attacks, destroy target creature an opponent controls.
```

**Candidate A**

```text
Exile target artifact an opponent controls.
```

**Candidate B**

```text
Exile target artifact you control.
```

**Your answer:** ____

---

### CAL-08

**Facet:** `target_eligibility`  
**Row SHA-256:** `279cbcceb82c41b27eae05d37dbec9f83c7977c824cd6dfe7e17fa7b5986808f`

**Question:** Is the target limited to nonland permanents?

**Anchor**

```text
Destroy target nonland permanent.
```

**Candidate A**

```text
When this creature enters, exile target permanent.
```

**Candidate B**

```text
When this creature enters, exile target nonland permanent.
```

**Your answer:** ____

---

### CAL-09

**Facet:** `operation`  
**Row SHA-256:** `b623525b1f42963ce33793e6912ad7489a25f067209134652ee138762bfdd886`

**Question:** Is the removal exile?

**Anchor**

```text
Exile target creature.
```

**Candidate A**

```text
Exile target artifact or enchantment.
```

**Candidate B**

```text
Destroy target artifact or enchantment.
```

**Your answer:** ____

---

### CAL-10

**Facet:** `operation`  
**Row SHA-256:** `6387eb9cc76f74ecb408ded774ba24dade93966bafe66646954858e1eced2e99`

**Question:** Is the action drawing?

**Anchor**

```text
Draw two cards.
```

**Candidate A**

```text
When this creature enters, mill three cards.
```

**Candidate B**

```text
When this creature enters, draw three cards.
```

**Your answer:** ____

---

### CAL-11

**Facet:** `duration`  
**Row SHA-256:** `3e983868092cea9fa3eb07c859527c9bc38146d263e3bec5a4b33e7f132d1744`

**Question:** Does it expire at end of this turn?

**Anchor**

```text
Target creature gets -3/-0 until end of turn.
```

**Candidate A**

```text
Creatures your opponents control get -1/-0 until end of turn.
```

**Candidate B**

```text
Creatures your opponents control get -1/-0 until your next turn.
```

**Your answer:** ____

---

### CAL-12

**Facet:** `duration`  
**Row SHA-256:** `e3a7b50760d33b81cfb4744c53499e093f82a099bbb3e893da733b3b72ff4691`

**Question:** Does it last while the source stays tapped?

**Anchor**

```text
You may choose not to untap this artifact during your untap step.
{3}, {T}: Target creature gets +1/-1 for as long as this artifact remains tapped.
```

**Candidate A**

```text
{T}: Target creature can't block until end of turn.
```

**Candidate B**

```text
{T}: Target creature can't block for as long as this creature remains tapped.
```

**Your answer:** ____

---

### CAL-13

**Facet:** `choice_actor`  
**Row SHA-256:** `5895b16f58fcef2d6b584ec06ec935f378a801b6ac1471caa744bd19448f9833`

**Question:** Does the sacrificing player choose what's sacrificed?

**Anchor**

```text
Target opponent sacrifices a creature of their choice.
```

**Candidate A**

```text
Each opponent sacrifices an enchantment of their choice.
```

**Candidate B**

```text
For each opponent, choose an enchantment that player controls. That player sacrifices it.
```

**Your answer:** ____

---

### CAL-14

**Facet:** `selection_mechanism`  
**Row SHA-256:** `dd233cc3217407b25e7d88fd36801f584653d79068805c29eae09dc48f5a1617`

**Question:** Is the creature chosen without targeting?

**Anchor**

```text
Choose a creature. It gets −2/−2 until end of turn.
```

**Candidate A**

```text
Target creature can't block this turn.
```

**Candidate B**

```text
Choose a creature. It can't block this turn.
```

**Your answer:** ____

---

### CAL-15

**Facet:** `optionality`  
**Row SHA-256:** `abe00b6977f547052c423dfe5fb8e3f70671432ea6b23f1d9f212348d97c520e`

**Question:** Is the draw optional?

**Anchor**

```text
Whenever this creature attacks, you may draw a card.
```

**Candidate A**

```text
When this creature enters, you may draw two cards.
```

**Candidate B**

```text
When this creature enters, draw two cards.
```

**Your answer:** ____

---

### CAL-16

**Facet:** `condition_timing`  
**Row SHA-256:** `35992fbbb887c996e68b443dfaf1e5610ffcbd4af2cbcea3c163cf0a9d7a9176`

**Question:** Is it an intervening-if (checked on trigger and on resolution)?

**Anchor**

```text
At the beginning of your upkeep, if you control three or more creatures, draw a card.
```

**Candidate A**

```text
At the beginning of your end step, you gain 2 life if you control an artifact.
```

**Candidate B**

```text
At the beginning of your end step, if you control an artifact, you gain 2 life.
```

**Your answer:** ____

---

### CAL-17

**Facet:** `event_model`  
**Row SHA-256:** `e2826f846530a790aba5819523ab9048b80f70f702448395135c5e6a927efaf5`

**Question:** Is it a replacement effect?

**Anchor**

```text
If you would draw a card, create a Treasure token instead.
```

**Candidate A**

```text
If a creature you control would die, exile it instead.
```

**Candidate B**

```text
Whenever a creature you control dies, exile it.
```

**Your answer:** ____

---

### CAL-18

**Facet:** `functioning_zone`  
**Row SHA-256:** `4b3362de0c25fce7d06bc4022516ed0d0afdc86fc4f3ee107d318a9f52a8d815`

**Question:** Does the ability work from the graveyard?

**Anchor**

```text
{2}{B}: Return this card from your graveyard to your hand.
```

**Candidate A**

```text
{1}, Sacrifice this creature: Create a 1/1 black Rat creature token.
```

**Candidate B**

```text
{1}, Exile this card from your graveyard: Create a 1/1 black Rat creature token.
```

**Your answer:** ____

---

### CAL-19

**Facet:** `cost_or_effect`  
**Row SHA-256:** `80d02bbc0f930c441d90145d5a4cddf7ee18f6c4ecd68c743033346aa75ad896`

**Question:** Is sacrifice part of the cost, before the colon?

**Anchor**

```text
Sacrifice a creature: Draw a card.
```

**Candidate A**

```text
{1}, Sacrifice an artifact: You gain 2 life.
```

**Candidate B**

```text
{1}: Sacrifice an artifact. If you do, you gain 2 life.
```

**Your answer:** ____

---

### CAL-20

**Facet:** `variable_source`  
**Row SHA-256:** `23799ed193a6c0aef1a998c89a482bb7e2a47dfa8ef7718c4d7543db94e0835c`

**Question:** Is X chosen while casting?

**Anchor**

```text
Mana cost: {X}{R}. This spell deals X damage to any target.
```

**Candidate A**

```text
Mana cost: {2}{G}. You gain X life, where X is the number of Forests you control.
```

**Candidate B**

```text
Mana cost: {X}{G}. You gain X life.
```

**Your answer:** ____

---

### CAL-21

**Facet:** `referenced_object_function`  
**Row SHA-256:** `c2607df8f210ce740d907b69c0ce6f25283a19df1b1ee86642f5b4b90ebf03ea`

**Question:** Does the created token sacrifice to draw?

**Anchor**

```text
Create a Clue token.
```

**Token definition:**

```text
{2}, Sacrifice this token: Draw a card.
```

**Candidate A**

```text
When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Draw a card."
```

**Candidate B**

```text
When this creature enters, create a colorless artifact token named Lore with "{1}, Sacrifice this token: Add one mana of any color."
```

**Your answer:** ____

---

### CAL-22

**Facet:** `linked_face_trigger`  
**Row SHA-256:** `33da3fd4931956e2b00a4fd828c0429941e735d03d738da158d1a708c82f42e4`

**Question:** Does the back face trigger when you attack?

**Anchor**

```text
{T}: Add {G}.
```

**Linked face:**

```text
Whenever you attack, create a Food token.
```

**Candidate A**

```text
{T}: Add {U}.
```

**Linked face:**

```text
Whenever you cast a noncreature spell, draw a card.
```

**Candidate B**

```text
{T}: Add {U}.
```

**Linked face:**

```text
Whenever you attack, draw a card.
```

**Your answer:** ____

---

### CAL-23

**Facet:** `trigger_origin`  
**Row SHA-256:** `ecdacbdd8219f3f1539b2d17ab80759616dcab4e31d0eb0b01b9c63c19d71f40`

**Question:** Is it limited to casting from the command zone?

**Anchor**

```text
Whenever you cast your commander from the command zone, draw a card.
```

**Candidate A**

```text
Whenever you cast your commander from the command zone, you gain 2 life.
```

**Candidate B**

```text
Whenever you cast your commander, you gain 2 life.
```

**Your answer:** ____

---

### CAL-24

**Facet:** `duration`  
**Row SHA-256:** `ff2104b03ce3bd0885a31debd78be92d6e99b6456ee6675265d8eaf9d4364887`

**Question:** Can you play it until the end of your next turn?

**Anchor**

```text
Exile the top card of your library. You may play it until the end of your next turn.
```

**Candidate A**

```text
When this creature enters, exile the top two cards of your library. You may play them this turn.
```

**Candidate B**

```text
When this creature enters, exile the top two cards of your library. You may play them until the end of your next turn.
```

**Your answer:** ____

---

### CAL-25

**Facet:** `harm_type`  
**Row SHA-256:** `37ce38539f3d331677e2574c05e761242ba31940b119debf0eb4445e3028b914`

**Question:** Is the harm damage rather than life loss?

**Anchor**

```text
This creature deals 2 damage to target player.
```

**Candidate A**

```text
Draw a card. This spell deals 1 damage to each opponent.
```

**Candidate B**

```text
Draw a card. Each opponent loses 1 life.
```

**Your answer:** ____

---

### CAL-26

**Facet:** `entry_method`  
**Row SHA-256:** `0527422ced57f2f73e68fbf0d5a37dec2a60c8b59684b66d977d018ad063a40f`

**Question:** Is the creature cast rather than put onto the battlefield?

**Anchor**

```text
You may cast creature spells from your graveyard.
```

**Candidate A**

```text
When this creature dies, you may put a creature card with mana value 3 or less from your hand onto the battlefield.
```

**Candidate B**

```text
When this creature dies, you may cast a creature spell with mana value 3 or less from your hand without paying its mana cost.
```

**Your answer:** ____

---

### CAL-27

**Facet:** `effect_permanence`  
**Row SHA-256:** `115b0b8ac6bf25ebd2913b18d7c756375b64892f308268d6d3c6d7f641554574`

**Question:** Is the boost a permanent counter?

**Anchor**

```text
When this creature enters, put a +1/+1 counter on target creature.
```

**Candidate A**

```text
Whenever you gain life, put two +1/+1 counters on target creature.
```

**Candidate B**

```text
Whenever you gain life, target creature gets +2/+2 until end of turn.
```

**Your answer:** ____

---

### CAL-28

**Facet:** `trigger_subject`  
**Row SHA-256:** `b7acd6afb45a01c95ba1fa909615e0e0d7ac09eda2b76217cbe3dbd0530ce6b9`

**Question:** Does it trigger only when this creature attacks?

**Anchor**

```text
Whenever this creature attacks, create a 1/1 white Soldier creature token.
```

**Candidate A**

```text
Whenever a creature you control attacks, scry 1.
```

**Candidate B**

```text
Whenever this creature attacks, scry 1.
```

**Your answer:** ____

---

### CAL-29

**Facet:** `ability_class`  
**Row SHA-256:** `6436743e305af473adc607563e080fb44382c5e17d102197f40da99944ced4b8`

**Question:** Is it a mana ability?

**Anchor**

```text
{T}: Add {G}.
```

**Candidate A**

```text
{T}, Pay 1 life: Add one mana of any color.
```

**Candidate B**

```text
{T}, Pay 1 life: Scry 1.
```

**Your answer:** ____

---

### CAL-30

**Facet:** `counter_target`  
**Row SHA-256:** `0f46364b7162bcd2af0ca064f2304272d39c145ca3d18fa0a32dd284d6125cd3`

**Question:** Does it counter a spell?

**Anchor**

```text
Counter target spell.
```

**Candidate A**

```text
Counter target activated or triggered ability. Draw a card.
```

**Candidate B**

```text
Counter target noncreature spell. Draw a card.
```

**Your answer:** ____

---

### CAL-31

**Facet:** `return_controller`  
**Row SHA-256:** `61a1773321b622bacc876c27c0f0bc249f075d2dee781b437bc4c40a0c8fe37a`

**Question:** Does it return under its owner's control?

**Anchor**

```text
Exile target creature. Return it to the battlefield under its owner's control at the beginning of the next end step.
```

**Candidate A**

```text
Exile another target creature, then return it to the battlefield under its owner's control.
```

**Candidate B**

```text
Exile another target creature, then return it to the battlefield under your control.
```

**Your answer:** ____

---

### CAL-32

**Facet:** `ability_type`  
**Row SHA-256:** `eb15e3d47a6044bd8d5c3770e36c449dca6cb82abad96949460e0952fa5a819c`

**Question:** Is it a static ability?

**Anchor**

```text
Other creatures you control get +1/+1.
```

**Candidate A**

```text
Whenever another creature you control enters, it gains vigilance until end of turn.
```

**Candidate B**

```text
Other creatures you control have vigilance.
```

**Your answer:** ____

---

### CAL-33

**Facet:** `keyword_equivalence`  
**Row SHA-256:** `ad38c9aa4b50e0c48387fbdeca058fd3626c2c53717eda4a1e028b3f14f82e5e`

**Question:** Does it mean menace, even if not named?

**Anchor**

```text
Menace
```

**Candidate A**

```text
This creature can't be blocked except by two or more creatures.
```

**Candidate B**

```text
This creature can't be blocked by creatures with power 2 or less.
```

**Your answer:** ____

---

### CAL-34

**Facet:** `cost_type`  
**Row SHA-256:** `5019cae61aa9952c62ab6ecb8008bb7f6313bce0f04e2e44ba1d67f4853ed1fb`

**Question:** Is it an additional cost?

**Anchor**

```text
As an additional cost to cast this spell, discard a card.
```

**Candidate A**

```text
You may exile a card from your hand rather than pay this spell's mana cost.
```

**Candidate B**

```text
As an additional cost to cast this spell, exile a card from your hand.
```

**Your answer:** ____

---

### CAL-35

**Facet:** `count_scope`  
**Row SHA-256:** `832b5c444355dcec3fffce857aedca649dbc3a562162c9ccb2c63eaa3fb85a0d`

**Question:** Does it count only what you control?

**Anchor**

```text
Draw a card for each creature you control.
```

**Candidate A**

```text
You gain 1 life for each artifact you control.
```

**Candidate B**

```text
You gain 1 life for each artifact on the battlefield.
```

**Your answer:** ____

---

### CAL-36

**Facet:** `timing_restriction`  
**Row SHA-256:** `bcc042e0dcaf49b8a4a046ef6b738be79dc1cc1a35299ade0726ef495837749f`

**Question:** Is it limited to sorcery speed?

**Anchor**

```text
{2}, {T}: Draw a card. Activate only as a sorcery.
```

**Candidate A**

```text
{1}: This creature gets +1/+0 until end of turn. Activate only once each turn.
```

**Candidate B**

```text
{1}: This creature gets +1/+0 until end of turn. Activate only as a sorcery.
```

**Your answer:** ____

---

## Answer key

| Case | Answer | Why |
|---|:---:|---|
| CAL-01 | A | The anchor and candidate A trigger when the creature enters; candidate B triggers when it dies. |
| CAL-02 | B | The anchor and candidate B trigger on casting an instant or sorcery spell; candidate A triggers when the creature enters. |
| CAL-03 | A | The anchor and candidate A affect each opponent; candidate B affects one targeted opponent. |
| CAL-04 | B | The anchor and candidate B affect each player; candidate A affects each opponent only. |
| CAL-05 | A | The anchor and candidate A return a card from the graveyard to a hand; candidate B returns a battlefield creature to its owner's hand. |
| CAL-06 | B | The anchor and candidate B move a graveyard card to the battlefield; candidate A moves it to a hand. |
| CAL-07 | A | The anchor and candidate A target an object an opponent controls; candidate B targets an artifact you control. |
| CAL-08 | B | The anchor and candidate B require a nonland permanent; candidate A can exile any permanent, including a land. |
| CAL-09 | A | The anchor and candidate A exile the target; candidate B destroys it. |
| CAL-10 | B | The anchor and candidate B draw cards; candidate A mills cards. |
| CAL-11 | A | The anchor and candidate A expire at end of turn; candidate B lasts until your next turn begins. |
| CAL-12 | B | The anchor and candidate B last while a stated source-based condition holds; candidate A ends at a fixed point (end of turn). |
| CAL-13 | A | The sacrificing player chooses in the anchor and candidate A; the effect's controller chooses in candidate B. |
| CAL-14 | B | The anchor and candidate B choose a creature without targeting it; candidate A explicitly targets it. |
| CAL-15 | A | The anchor and candidate A make the draw optional; candidate B makes it mandatory. |
| CAL-16 | B | The anchor and candidate B place the condition on the triggered ability; candidate A checks it only on resolution. |
| CAL-17 | A | The anchor and candidate A replace an event; candidate B triggers after the event. |
| CAL-18 | B | The anchor and candidate B work from the graveyard; candidate A works on the battlefield. |
| CAL-19 | A | The anchor and candidate A sacrifice as an activation cost; candidate B sacrifices as an effect. |
| CAL-20 | B | The anchor and candidate B choose X during casting; candidate A counts X from the game state. |
| CAL-21 | A | The Clue definition and candidate A allow sacrifice to draw; candidate B's Lore token sacrifices for mana. |
| CAL-22 | B | The anchor's and candidate B's back faces trigger when you attack; candidate A's back face triggers on casting a noncreature spell. |
| CAL-23 | A | The anchor and candidate A restrict the cast to the command zone; candidate B can trigger from any zone. |
| CAL-24 | B | The anchor and candidate B expire at the end of the next turn; candidate A expires this turn. |
| CAL-25 | A | The anchor and candidate A deal damage; candidate B causes life loss. |
| CAL-26 | B | The anchor and candidate B cast the creature; candidate A puts it directly onto the battlefield. |
| CAL-27 | A | The anchor and candidate A use counters; candidate B's boost wears off at end of turn. |
| CAL-28 | B | The anchor and candidate B trigger on this creature; candidate A triggers for any attacking creature you control. |
| CAL-29 | A | The anchor and candidate A add mana; candidate B adds no mana and uses the stack. |
| CAL-30 | B | The anchor and candidate B counter spells; candidate A counters abilities. |
| CAL-31 | A | The anchor and candidate A return under the owner's control; candidate B steals the creature. |
| CAL-32 | B | The anchor and candidate B are static; candidate A is a trigger that applies only briefly. |
| CAL-33 | A | The anchor and candidate A use the same evasion rule; candidate B uses a different power restriction. |
| CAL-34 | B | The anchor and candidate B use additional costs; candidate A replaces the mana cost. |
| CAL-35 | A | The anchor and candidate A count only your permanents; candidate B counts opponents' permanents too. |
| CAL-36 | B | The anchor and candidate B use sorcery-speed timing; candidate A limits only how often. |

## Hash binding

The answer key is valid only for the row hashes shown above. Any answer, evidence or wording change requires regenerating this pack and a fresh review.
