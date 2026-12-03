# EMB-1 scored-bank review pack (draft)

This is a deterministic mining draft, not an approval record. Reviewers must
verify the proposed answer against the full card text and the cited property.
Do not use embedding scores for this review.

## DEV-01-01 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_01`  
**Row SHA-256:** `3cdb8a3c509f053f3df2f364787d611338cddbfb658e6c498df9f4b323e1a544`

### Anchor
- Normalized value: `upkeep`

```text
Flying
At the beginning of each player's upkeep, that player sacrifices a monocolored creature of their choice.
```

### Candidate A
- Normalized value: `upkeep`

```text
Fading 2 (This creature enters with two fade counters on it. At the beginning of your upkeep, remove a fade counter from it. If you can't, sacrifice it.)
This creature enters tapped.
```

### Candidate B
- Normalized value: `enters`

```text
Trample
When this creature enters, if mana from a Treasure was spent to cast it, create a Treasure token for each mana from a Treasure spent to cast it. (It's an artifact with "{T}, Sacrifice this token: Add one mana of any color.")
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match upkeep; the other candidate instead matches enters the battlefield.

---

## DEV-01-02 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_02`  
**Row SHA-256:** `29f03d54a7d53de3a694302e3f2f4809e59c07de18603b1b32746051a2810843`

### Anchor
- Normalized value: `end_step`

```text
This enchantment enters with a growth counter on it.
At the beginning of your end step, double the number of growth counters on this enchantment. Then create a 0/0 green and blue Fractal creature token. Put X +1/+1 counters on it, where X is the number of growth counters on this enchantment.
```

### Candidate A
- Normalized value: `enters`

```text
Landfall — Whenever a land you control enters, create a 2/2 green Elemental creature token.
```

### Candidate B
- Normalized value: `end_step`

```text
As this enchantment enters, choose a creature type.
Creatures you control of the chosen type get +1/+0.
At the beginning of your end step, for each token you control of the chosen type that entered this turn, create a token that's a copy of it.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match end step; the other candidate instead matches enters the battlefield.

---

## DEV-01-03 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_03`  
**Row SHA-256:** `06bb125d58d1943cd9fc747c022cb335a449c0cbcd63627f97f15a46e3f2fdf3`

### Anchor
- Normalized value: `upkeep`

```text
At the beginning of each player's upkeep, you create a 3/3 green Forest Tentacle land creature token. (It has "{T}: Add {G}." It's affected by summoning sickness until your next turn.)
```

### Candidate A
- Normalized value: `enters`

```text
Squad {3} (As an additional cost to cast this spell, you may pay {3} any number of times. When this creature enters, create that many tokens that are copies of it.)
Vigilance
Whenever a creature token you control enters, put a +1/+1 counter on it.
```

### Candidate B
- Normalized value: `upkeep`

```text
At the beginning of your upkeep, if you control six or more lands, create a 5/5 red Dragon creature token with flying.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match upkeep; the other candidate instead matches enters the battlefield.

---

## DEV-01-04 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_04`  
**Row SHA-256:** `bb7bd27d32b77fb5f9cc6ac0865c0e2575597de6c0dd2fd13786235014ca8fc5`

### Anchor
- Normalized value: `casts`

```text
Flying
Whenever you cast a noncreature spell, this creature gets +1/+0 until end of turn.
```

### Candidate A
- Normalized value: `enters`

```text
When this creature enters, you may search your library for an Aura card, reveal it, put it into your hand, then shuffle.
```

### Candidate B
- Normalized value: `casts`

```text
Prowess (Whenever you cast a noncreature spell, this creature gets +1/+1 until end of turn.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match casts a spell; the other candidate instead matches enters the battlefield.

---

## DEV-01-05 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_05`  
**Row SHA-256:** `56efd50075e9646987669b177477cc4267e6540b6356f8c2f84d80e8c1b18530`

### Anchor
- Normalized value: `casts`

```text
Flying
Whenever you cast a historic spell, return target nonland permanent card from your graveyard to the battlefield. It gains haste. Exile it at the beginning of the next end step. If it would leave the battlefield, exile it instead of putting it anywhere else. (Artifacts, legendaries, and Sagas are historic.)
```

### Candidate A
- Normalized value: `casts`

```text
This spell can't be countered.
You have no maximum hand size.
Whenever an opponent casts a noncreature spell, draw a card.
Discard three cards: Exile Nezahal. Return it to the battlefield tapped under its owner's control at the beginning of the next end step.
```

### Candidate B
- Normalized value: `leaves_battlefield`

```text
When this creature leaves the battlefield, draw a card, then you may put a permanent card with mana value less than or equal to the number of lands you control from your hand onto the battlefield tapped.
Warp {4} (You may cast this card from your hand for its warp cost. Exile this creature at the beginning of the next end step, then you may cast it from exile on a later turn.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match casts a spell; the other candidate instead matches leaves the battlefield.

---

## DEV-01-06 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_06`  
**Row SHA-256:** `73aaa3b5381ae76c7003832e62fc6ba2a9754b1b65374f8ac3b2b5aa38909a1c`

### Anchor
- Normalized value: `leaves_battlefield`

```text
Phasing (This phases in or out before you untap during each of your untap steps. While it's phased out, it's treated as though it doesn't exist.)
When this creature phases out or leaves the battlefield, mill three cards.
{U}: Until your next upkeep, this creature can't phase out.
```

### Candidate A
- Normalized value: `leaves_battlefield`

```text
First strike
Whenever another nontoken creature you control leaves the battlefield, put a +1/+1 counter on Tokka & Rahzar and create a Treasure token. This ability triggers only once each turn.
```

### Candidate B
- Normalized value: `attacks`

```text
Vigilance
This creature can't be blocked.
Whenever this creature attacks, up to one target player mills cards equal to this creature's power. (They put that many cards from the top of their library into their graveyard.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match leaves the battlefield; the other candidate instead matches attacks.

---

## DEV-01-07 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_07`  
**Row SHA-256:** `526187cf4c1f840bb2320c09f399ac9c327d5c8b696ef7703a8383093b34f5c8`

### Anchor
- Normalized value: `leaves_battlefield`

```text
{3}: Target creature gains islandwalk until end of turn. When this artifact leaves the battlefield this turn, destroy that creature. A creature destroyed this way can't be regenerated. (A creature with islandwalk can't be blocked as long as defending player controls an Island.)
```

### Candidate A
- Normalized value: `enters`

```text
When this artifact enters, create a Food token. (It's an artifact with "{2}, {T}, Sacrifice this token: You gain 3 life.")
{5}, {T}, Sacrifice this artifact: Destroy target nonland permanent. Activate only as a sorcery.
```

### Candidate B
- Normalized value: `leaves_battlefield`

```text
{4}, {T}: Whenever target creature deals combat damage to a non-Wall creature this turn, destroy that non-Wall creature. When the targeted creature leaves the battlefield this turn, sacrifice this artifact. Activate only before blockers are declared.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match leaves the battlefield; the other candidate instead matches enters the battlefield.

---

## DEV-01-08 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_08`  
**Row SHA-256:** `568604b12d125ff51cf60c44abd47f160480caaed5038acbddd38daa8cd76f53`

### Anchor
- Normalized value: `dies`

```text
Flying
This creature can block only creatures with flying.
Undying (When this creature dies, if it had no +1/+1 counters on it, return it to the battlefield under its owner's control with a +1/+1 counter on it.)
```

### Candidate A
- Normalized value: `dies`

```text
{W/B}{W/B}{W/B}: This creature gets +3/+3 until end of turn.
Persist (When this creature dies, if it had no -1/-1 counters on it, return it to the battlefield under its owner's control with a -1/-1 counter on it.)
```

### Candidate B
- Normalized value: `enters`

```text
When this creature enters, return each other creature you control to its owner's hand.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match dies; the other candidate instead matches enters the battlefield.

---

## DEV-01-09 — trigger_event / trade_off

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_09`  
**Row SHA-256:** `1ff1642fe18559edb3b2aa0b3481f2d90ffcec1a15acb8e2a8628252be46919f`

### Anchor
- Normalized value: `dies`

```text
{B}, Sacrifice this creature: Destroy target nonblack creature.
Soulshift 6 (When this creature dies, you may return target Spirit card with mana value 6 or less from your graveyard to your hand.)
```

### Candidate A
- Normalized value: `dies`

```text
Intimidate (This creature can't be blocked except by artifact creatures and/or creatures that share a color with it.)
Whenever a Human deals damage to you, destroy it.
Other non-Human creatures you control get +1/+1 and have undying. (When a creature with undying dies, if it had no +1/+1 counters on it, return it to the battlefield under its owner's control with a +1/+1 counter on it.)
```

### Candidate B
- Normalized value: `casts`

```text
Whenever a player casts an enchantment spell, counter it.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match dies; the other candidate instead matches casts a spell.

---

## DEV-01-10 — trigger_event / trade_off

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `dev`  
**Family:** `mined_dev_trigger_event_10`  
**Row SHA-256:** `21bac24cd20038b7136dd96ebff67d03970114101e2ae5fe77af85b297c09835`

### Anchor
- Normalized value: `attacks`

```text
Enchant creature
Whenever enchanted creature attacks, put a +1/+1 counter on it. Then if it has three or more +1/+1 counters on it, sacrifice this Aura.
When you sacrifice this Aura, it deals 3 damage to any target.
```

### Candidate A
- Normalized value: `attacks`

```text
Enchant creature
Whenever enchanted creature attacks, put a +1/+1 counter on it. Then if it has three or more +1/+1 counters on it, sacrifice this Aura.
When you sacrifice this Aura, you gain 10 life.
```

### Candidate B
- Normalized value: `dies`

```text
When this creature dies, create a 1/1 white Soldier creature token with lifelink.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match attacks; the other candidate instead matches dies.

---

## DEV-02-01 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_01`  
**Row SHA-256:** `7f4b7d933e50e7c6cb3677bb2f0c432cd93b4d961b0a65d23d97aa0645ea4ce3`

### Anchor
- Normalized value: `target_opponent`

```text
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I, II — Create a Treasure token. (It's an artifact with "{T}, Sacrifice this token: Add one mana of any color.")
III — Exile the top three cards of target opponent's library. You may play those cards this turn.
```

### Candidate A
- Normalized value: `each_player`

```text
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I — Each player mills four cards. Then you may exile a creature or planeswalker card from each graveyard.
II, III — Until end of turn, you may cast spells from among cards exiled with this Saga, and you may spend mana as though it were mana of any color to cast those spells.
```

### Candidate B
- Normalized value: `target_opponent`

```text
{1}{B}, Sacrifice this enchantment: Target opponent exiles two cards from their hand. Activate only as a sorcery.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match one target opponent; the other candidate instead matches each player.

---

## DEV-02-02 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_02`  
**Row SHA-256:** `82a4407a28af2b5def6efe9f4fb271c2d95165e28004ba8090d3366c74063f33`

### Anchor
- Normalized value: `target_player`

```text
As an additional cost to cast this spell, you may sacrifice any number of creatures. This spell costs {2} less to cast for each creature sacrificed this way.
When Torgaar enters, up to one target player's life total becomes half their starting life total, rounded down.
```

### Candidate A
- Normalized value: `each_opponent`

```text
Decimate — When Legate Lanius enters, each opponent sacrifices a tenth of the creatures they control of their choice, rounded up.
Whenever an opponent sacrifices a creature, put a +1/+1 counter on Legate Lanius.
```

### Candidate B
- Normalized value: `target_player`

```text
When this creature leaves the battlefield, put a +1/+1 counter on each creature target player controls.
Evoke {3}{W} (You may cast this spell for its evoke cost. If you do, it's sacrificed when it enters.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match one target player; the other candidate instead matches each opponent.

---

## DEV-02-03 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_03`  
**Row SHA-256:** `891a98c1f8f8ff4c78235c824a109d32ca455e81a40724a82f0cf30f42bb584c`

### Anchor
- Normalized value: `target_player`

```text
Choose one —
• Exile target player's graveyard.
• Destroy target artifact.
• Each creature deals 1 damage to its controller.
```

### Candidate A
- Normalized value: `each_player`

```text
Choose one —
• Surgical Separation — Destroy target creature. Its controller creates two 1/1 red Officer creature tokens.
• Remain Fused — You draw two cards and each player loses 2 life.
```

### Candidate B
- Normalized value: `target_player`

```text
Choose two —
• Return target creature card from your graveyard to your hand.
• Target player discards a card.
• Destroy target artifact.
• Kolaghan's Command deals 2 damage to any target.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match one target player; the other candidate instead matches each player.

---

## DEV-02-04 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_04`  
**Row SHA-256:** `54c6addca3606fb6a03f507ec5b075d5361b4b5c36ba107611346a9bf6a78ba6`

### Anchor
- Normalized value: `target_player`

```text
Choose two —
• Create a token that's a copy of target Elf you control.
• Return one or two target permanent cards from your graveyard to your hand.
• Destroy target creature or enchantment.
• Creatures target player controls get +3/+3 until end of turn. Untap them.
```

### Candidate A
- Normalized value: `target_player`

```text
Spree (Choose one or more additional costs.)
+ {1} — Destroy target artifact.
+ {1} — Destroy target enchantment.
+ {1} — Put a +1/+1 counter on each creature target player controls.
```

### Candidate B
- Normalized value: `each_player`

```text
Each player who controls a creature with power 4 or greater draws a card. Then destroy all creatures.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match one target player; the other candidate instead matches each player.

---

## DEV-02-05 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_05`  
**Row SHA-256:** `4a7a69493e3b234f3959a8bd86a1d252ccf0afa169d1dbd507c5e96b71e155bf`

### Anchor
- Normalized value: `each_player`

```text
Exile all creatures. Each player may put any number of creature cards from their hand onto the battlefield. Then put all cards exiled this way into their owners' hands. Exile Worlds Within Worlds.
```

### Candidate A
- Normalized value: `target_player`

```text
Target player discards a card.
Cipher (Then you may exile this spell card encoded on a creature you control. Whenever that creature deals combat damage to a player, its controller may cast a copy of the encoded card without paying its mana cost.)
```

### Candidate B
- Normalized value: `each_player`

```text
Return all creatures to their owners' hands. Each player may shuffle their hand and graveyard into their library, then each player who does draws seven cards.
Exile Turtles in Time.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match each player; the other candidate instead matches one target player.

---

## DEV-02-06 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_06`  
**Row SHA-256:** `243e51dede7a5c5e09ab49fe4c70b328cec8d043f6a668bd36957e84116dd225`

### Anchor
- Normalized value: `each_opponent`

```text
Whenever this creature is dealt damage, each opponent gains that much life.
```

### Candidate A
- Normalized value: `each_opponent`

```text
Whenever an instant or sorcery spell you control that targets only a single creature deals damage to that creature, Imodane deals that much damage to each opponent.
```

### Candidate B
- Normalized value: `target_opponent`

```text
{T}: This creature deals damage equal to its power to target opponent.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match each opponent; the other candidate instead matches one target opponent.

---

## DEV-02-07 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_07`  
**Row SHA-256:** `9e51e3766a841640878c2bc72bb3186c8a083c199e6496c914c2ee6de9ce7b6d`

### Anchor
- Normalized value: `each_opponent`

```text
Deathtouch
Whenever another creature you control dies, you gain life equal to its toughness.
Whenever you gain life, each opponent loses 1 life.
```

### Candidate A
- Normalized value: `each_opponent`

```text
At the beginning of each opponent's upkeep, you manifest the top card of that player's library. (Put it onto the battlefield face down as a 2/2 creature. Turn it face up any time for its mana cost if it's a creature card.)
Whenever a creature you control but don't own dies, its owner loses 2 life and you gain 2 life.
```

### Candidate B
- Normalized value: `target_player`

```text
Whenever this creature or another Vampire you control dies, you may pay {B}. If you do, target player loses 2 life and you gain 2 life.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match each opponent; the other candidate instead matches one target player.

---

## DEV-02-08 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_08`  
**Row SHA-256:** `588d807ac8ecc5612d4ea5e03582705b1870c9fe107ffff201e6073a1402e914`

### Anchor
- Normalized value: `target_opponent`

```text
Whenever one or more loyalty counters are removed from Chandra, she deals that much damage to target opponent or planeswalker.
+1: Exile the top card of your library. You may play it this turn.
−7: Exile the top seven cards of your library. You may play them this turn.
```

### Candidate A
- Normalized value: `each_player`

```text
+1: Draw a card, then put a card from your hand on top of your library.
−1: Exile another target permanent you own, then return it to the battlefield under your control.
−6: Choose left or right. Each player gains control of all nonland permanents other than Aminatou controlled by the next player in the chosen direction.
Aminatou, the Fateshifter can be your commander.
```

### Candidate B
- Normalized value: `target_opponent`

```text
+2: Exile the top three cards of target opponent's library.
−X: Put a creature card with mana value X exiled with Ashiok onto the battlefield under your control. That creature is a Nightmare in addition to its other types.
−10: Exile all cards from all opponents' hands and graveyards.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match one target opponent; the other candidate instead matches each player.

---

## DEV-02-09 — affected_player_set / trade_off

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_09`  
**Row SHA-256:** `2e2f08b850a74ff32ece46f103b86ead5a51b376c10f023b802094910b15d310`

### Anchor
- Normalized value: `each_player`

```text
At the beginning of your upkeep, this creature deals 1 damage to each player.
```

### Candidate A
- Normalized value: `each_opponent`

```text
Choose up to three target permanent cards in graveyards that were put there from the battlefield this turn. Return them to the battlefield tapped under their owners' control. You draw a card for each opponent who controls one or more of those permanents.
```

### Candidate B
- Normalized value: `each_player`

```text
Spectacle {1}{B}{B} (You may cast this spell for its spectacle cost rather than its mana cost if an opponent lost life this turn.)
Flying, trample
At the beginning of your upkeep, this creature deals 1 damage to each player. Then if you have 10 or less life, put a +1/+1 counter on this creature.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match each player; the other candidate instead matches each opponent.

---

## DEV-02-10 — affected_player_set / trade_off

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_affected_player_set_10`  
**Row SHA-256:** `f6859723546ee98d5596d496736d99c909a6f2b7f09a3be2ed6ba21e36ee5709`

### Anchor
- Normalized value: `each_opponent`

```text
Whenever a creature you control enters, this enchantment deals 1 damage to each opponent.
```

### Candidate A
- Normalized value: `target_opponent`

```text
Whenever you cast a Spirit or Arcane spell, target opponent loses 1 life and you gain 1 life.
Soulshift 2 (When this creature dies, you may return target Spirit card with mana value 2 or less from your graveyard to your hand.)
```

### Candidate B
- Normalized value: `each_opponent`

```text
Creatures you control get +1/+1.
Whenever a creature you control enters, this enchantment deals 1 damage to each opponent.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match each opponent; the other candidate instead matches one target opponent.

---

## DEV-03-01 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_01`  
**Row SHA-256:** `5ff6a8f3c1e6b42c7d473c5ecff3fd4c00a5ccfd6577f7fdc5e3073f85b5329b`

### Anchor
- Normalized value: `to_graveyard`

```text
This land enters tapped.
{T}: Add {G} or {W}.
{4}, {T}: Surveil 1. (Look at the top card of your library. You may put it into your graveyard.)
```

### Candidate A
- Normalized value: `to_hand`

```text
This land enters tapped unless you control a Plains.
{T}: Add {W}.
{2}{W}{W}, {T}: Look at the top five cards of your library. You may reveal a historic card from among them and put it into your hand. Put the rest on the bottom of your library in a random order. (Artifacts, legendaries, and Sagas are historic.)
```

### Candidate B
- Normalized value: `to_graveyard`

```text
This land enters tapped.
{T}: Add {W} or {B}.
{2}{W}{B}, {T}: Surveil 1. (Look at the top card of your library. You may put it into your graveyard.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match to the graveyard; the other candidate instead matches to a hand.

---

## DEV-03-02 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_02`  
**Row SHA-256:** `d92a53e6de992a5d60a7aa481b7df635071065f19c9232f5dfdb6a13b7424bf9`

### Anchor
- Normalized value: `from_graveyard`

```text
{1}{W}, Exile this card from your graveyard: Create a 1/1 colorless Thopter artifact creature token with flying. Activate only as a sorcery.
```

### Candidate A
- Normalized value: `from_graveyard`

```text
{T}, Exile three cards from your graveyard: Target player loses 3 life.
```

### Candidate B
- Normalized value: `to_battlefield`

```text
Whenever this creature becomes tapped, exile up to one target nonland, nontoken permanent. Return that card to the battlefield under its owner's control at the beginning of the next end step.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match from the graveyard; the other candidate instead matches to the battlefield.

---

## DEV-03-03 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_03`  
**Row SHA-256:** `615aa4da52a41550defd4466bc0f055ebca136ec4552bdddaacb5aa7193c65cf`

### Anchor
- Normalized value: `to_graveyard`

```text
Madness {X}{B}{B} (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.)
Create three tapped 2/2 black Zombie creature tokens and you gain 3 life. If this spell's madness cost was paid, instead create X of those tokens and you gain X life.
```

### Candidate A
- Normalized value: `to_battlefield`

```text
Separate all creature cards in your graveyard into two piles. Exile the pile of an opponent's choice and return the other to the battlefield.
```

### Candidate B
- Normalized value: `to_graveyard`

```text
Gain control of target creature until end of turn. Untap that creature. It gets +2/+0 and gains haste until end of turn.
Madness {3}{R} (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match to the graveyard; the other candidate instead matches to the battlefield.

---

## DEV-03-04 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_04`  
**Row SHA-256:** `a94aa5621a557ab1ccc0732d381fa0c655d65eac7498e4ca77cbd5a54df66e93`

### Anchor
- Normalized value: `from_graveyard`

```text
Target creature gets +3/+3 and gains flying until end of turn.
Whenever a Zombie you control enters, you may pay {W}. If you do, return this card from your graveyard to your hand.
```

### Candidate A
- Normalized value: `to_hand`

```text
({2/U} can be paid with any two mana or with {U}. This card's mana value is 6.)
Look at the top five cards of your library. If you control more creatures than each other player, put two of those cards into your hand. Otherwise, put one of them into your hand. Then put the rest on the bottom of your library in any order.
```

### Candidate B
- Normalized value: `from_graveyard`

```text
Create two 1/1 green Snake creature tokens.
Whenever a nontoken Snake you control enters, you may return this card from your graveyard to your hand.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match from the graveyard; the other candidate instead matches to a hand.

---

## DEV-03-05 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_05`  
**Row SHA-256:** `730aad0ef68ba663a7762b0879efea24977f118fbb402ca064e48249512a9de0`

### Anchor
- Normalized value: `to_hand`

```text
Menace
When this creature dies, each player may discard their hand and draw seven cards.
Mountaincycling {2} ({2}, Discard this card: Search your library for a Mountain card, reveal it, put it into your hand, then shuffle.)
```

### Candidate A
- Normalized value: `to_battlefield`

```text
Ward {2}
At the beginning of combat on your turn, gain control of target creature an opponent controls until end of turn. Untap that creature. It gains haste until end of turn.
Whenever a creature you control but don't own dies, return it to the battlefield under its owner's control and you draw a card.
```

### Candidate B
- Normalized value: `to_hand`

```text
Flying
When this creature dies, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match to a hand; the other candidate instead matches to the battlefield.

---

## DEV-03-06 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_06`  
**Row SHA-256:** `8b05255d40c56f1a19145aad3524e441bdab314d6e429ad8cb44e1ae8beed8bb`

### Anchor
- Normalized value: `from_exile`

```text
Whenever you cast an artifact spell, create a 1/1 colorless Drone artifact creature token with flying and "This token can block only creatures with flying."
Warp {U/R} (You may cast this card from your hand for its warp cost. Exile this creature at the beginning of the next end step, then you may cast it from exile on a later turn.)
```

### Candidate A
- Normalized value: `to_graveyard`

```text
Whenever you cast an instant or sorcery spell from your hand during an opponent's turn, exile that card with three time counters on it instead of putting it into your graveyard as it resolves. Then if the exiled card doesn't have suspend, it gains suspend. (At the beginning of your upkeep, remove a time counter. When the last is removed, you may play it without paying its mana cost.)
```

### Candidate B
- Normalized value: `from_exile`

```text
Whenever you play a land from exile or cast a spell from exile, you gain 2 life.
Draw Arcanum — {T}: Look at the top card of your library. You may exile it face down.
Play Arcanum — {T}: Until end of turn, you may play cards exiled with Urianger Augurelt. Spells you cast this way cost {2} less to cast.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match from exile; the other candidate instead matches to the graveyard.

---

## DEV-03-07 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_07`  
**Row SHA-256:** `cb5f8d41af7512e3c788a15cba789c17b082e5c581e38c193a873ba9f1eddd3d`

### Anchor
- Normalized value: `from_graveyard`

```text
Haunt (When this creature dies, exile it haunting target creature.)
When this creature enters or the creature it haunts dies, return target creature card from your graveyard to your hand.
```

### Candidate A
- Normalized value: `to_battlefield`

```text
Whenever a creature you control enters during combat, you may attach target Equipment you control to target creature you control.
Warp-Strike — {3}: Exile Noctis. Return it to the battlefield under its owner's control tapped and attacking at the beginning of that player's next declare attackers step. It can't be blocked that combat.
```

### Candidate B
- Normalized value: `from_graveyard`

```text
When Commander Musiker enters, choose one —
• Exile up to one target card from a graveyard. You gain 2 life.
• Investigate. You lose 2 life. (Create a Clue token. It's an artifact with "{2}, Sacrifice this token: Draw a card.")
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match from the graveyard; the other candidate instead matches to the battlefield.

---

## DEV-03-08 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_08`  
**Row SHA-256:** `e2553ecf9d7e0f9890a6db7d3f5a1dcf7a3b038d334e5fb00560e0acbc19482e`

### Anchor
- Normalized value: `to_hand`

```text
Choose one or both —
• Return target creature to its owner's hand.
• Target player searches their library and/or graveyard for a card named Ezio, Blade of Vengeance, reveals it, and puts it into their hand. If they search their library this way, they shuffle.
```

### Candidate A
- Normalized value: `from_graveyard`

```text
Return up to two target creature cards from your graveyard to your hand.
```

### Candidate B
- Normalized value: `to_hand`

```text
Return up to two target creatures to their owner's hand. You may search your library and/or graveyard for a card named Jace, Arcane Strategist, reveal it, and put it into your hand. If you search your library this way, shuffle.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match to a hand; the other candidate instead matches from the graveyard.

---

## DEV-03-09 — zone / trade_off

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_09`  
**Row SHA-256:** `66fcd4ea7dac40cc8ea53cc20107937b38aa558fd980cb4f656b95685236512e`

### Anchor
- Normalized value: `from_library`

```text
Exile all cards from your library. Then shuffle your graveyard into your library.
```

### Candidate A
- Normalized value: `to_battlefield`

```text
This land enters tapped.
{T}, Sacrifice this land: Search your library for a Forest or Plains card, put it onto the battlefield, then shuffle.
```

### Candidate B
- Normalized value: `from_library`

```text
Draw X cards, where X is the number of cards that were put into target player's graveyard from their library this turn.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match from the library; the other candidate instead matches to the battlefield.

---

## DEV-03-10 — zone / trade_off

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_zone_10`  
**Row SHA-256:** `4664a37be09dba560f355d4fe614cf016910b864bea01cf9c99daed9ab2ac1f4`

### Anchor
- Normalized value: `from_battlefield`

```text
Dash {1}{R} (You may cast this spell for its dash cost. If you do, it gains haste, and it's returned from the battlefield to its owner's hand at the beginning of the next end step.)
```

### Candidate A
- Normalized value: `from_graveyard`

```text
Return up to one target permanent card from your graveyard to your hand.
Create a Clue token. (It's an artifact with "{2}, Sacrifice this token: Draw a card.")
```

### Candidate B
- Normalized value: `from_battlefield`

```text
Flying
This creature can't block.
Dash {1}{B} (You may cast this spell for its dash cost. If you do, it gains haste, and it's returned from the battlefield to its owner's hand at the beginning of the next end step.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match from the battlefield; the other candidate instead matches from the graveyard.

---

## DEV-04-01 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_01`  
**Row SHA-256:** `259f0644c66f55da169d86db1f6a75e19268437c84cc5ce22bdd6e924ef16a5c`

### Anchor
- Normalized value: `you_control`

```text
{T}: Add one mana of any color.
{3}, {T}: Up to X target creatures you control get +1/+0 and gain indestructible until end of turn, where X is the number of Bobbleheads you control as you activate this ability. Activate only as a sorcery.
```

### Candidate A
- Normalized value: `you_control`

```text
{T}: Add one mana of any color.
{3}, {T}: Up to X target creatures you control each gain haste until end of turn and can't be blocked this turn except by creatures with haste, where X is the number of Bobbleheads you control as you activate this ability.
```

### Candidate B
- Normalized value: `target_creature`

```text
{2}: Target creature gains banding until end of turn. (Any creatures with banding, and up to one without, can attack in a band. Bands are blocked as a group. If any creatures with banding a player controls are blocking or being blocked by a creature, that player divides that creature's combat damage, not its controller, among any of the creatures it's being blocked by or is blocking.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match controlled by you; the other candidate instead matches target creature.

---

## DEV-04-02 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_02`  
**Row SHA-256:** `dbdae7d006f8f77cf2c2c611e8ac10ff039ffb26dd716f853cd4688354c2053b`

### Anchor
- Normalized value: `you_control`

```text
Exile two target permanents you control. Return those cards to the battlefield under their owner's control at the beginning of the next end step.
Flashback {5}{U} (You may cast this card from your graveyard for its flashback cost. Then exile it.)
```

### Candidate A
- Normalized value: `you_control`

```text
Exile two target artifacts, creatures, and/or lands you control, then return those cards to the battlefield under your control.
```

### Candidate B
- Normalized value: `target_creature`

```text
Put target creature card from an opponent's graveyard onto the battlefield tapped under your control, then exile that player's graveyard.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match controlled by you; the other candidate instead matches target creature.

---

## DEV-04-03 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_03`  
**Row SHA-256:** `8c1ab15dbbce3ca7167b9c48193df1a9ba2b33dcdf7b8f15ee29ac6427c5140e`

### Anchor
- Normalized value: `target_creature`

```text
Target creature gets +3/+3 until end of turn.
Cycling {5}{R}{G}{W} ({5}{R}{G}{W}, Discard this card: Draw a card.)
When you cycle this card, target creature gets +6/+6 until end of turn.
```

### Candidate A
- Normalized value: `target_permanent`

```text
Target permanent becomes an artifact in addition to its other types until end of turn.
Draw a card.
```

### Candidate B
- Normalized value: `target_creature`

```text
Target creature gets +2/+2 and gains trample until end of turn.
Draw a card.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match target creature; the other candidate instead matches target permanent.

---

## DEV-04-04 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_04`  
**Row SHA-256:** `77a033e745513c150ecceb23dc96d5abca3bbd979f251e4e10c18a77e9003fbd`

### Anchor
- Normalized value: `target_permanent`

```text
Flying
{T}, Tap two untapped Birds you control: Return target permanent to its owner's hand.
```

### Candidate A
- Normalized value: `target_creature`

```text
Boast — {3}{B}: Return target creature card from your graveyard to your hand. (Activate only if this creature attacked this turn and only once each turn.)
```

### Candidate B
- Normalized value: `target_permanent`

```text
Flash
{2}{U}{B}, Return an unblocked attacking Rogue you control to its owner's hand: Put this card from your hand onto the battlefield tapped and attacking.
Whenever Zareth San deals combat damage to a player, you may put target permanent card from that player's graveyard onto the battlefield under your control.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match target permanent; the other candidate instead matches target creature.

---

## DEV-04-05 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_05`  
**Row SHA-256:** `be6bc2265096a7f7803cf3ee12f0defeb579d1be94d45caca8d37257560b6a01`

### Anchor
- Normalized value: `opponent_controls`

```text
This spell has flash as long as you control a Spirit.
When you cast this spell, tap up to two target creatures you don't control.
Enchant creature you control
Enchanted creature gets +1/+2.
```

### Candidate A
- Normalized value: `opponent_controls`

```text
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after III.)
I — You and target opponent each draw two cards.
II — Exile target artifact an opponent controls.
III — Each player chooses three nonland permanents they control. Destroy all other nonland permanents.
```

### Candidate B
- Normalized value: `target_creature`

```text
You may cast Spirit spells as though they had flash.
Whenever you cast a creature spell during an opponent's turn, tap up to one target creature.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match controlled by an opponent; the other candidate instead matches target creature.

---

## DEV-04-06 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_06`  
**Row SHA-256:** `c1db5bd4ddb9aa5c420c9be41066042519eca6aee5f61d78a690ab632b9d3f8f`

### Anchor
- Normalized value: `target_artifact_enchantment`

```text
When this creature enters, you may exile target artifact or enchantment.
When this creature leaves the battlefield, return the exiled card to the battlefield under its owner's control.
```

### Candidate A
- Normalized value: `target_artifact_enchantment`

```text
When this creature enters, you may exile a creature card from your graveyard. If you do, return target artifact or enchantment card from your graveyard to your hand.
```

### Candidate B
- Normalized value: `target_permanent`

```text
Flying
When this creature enters, return target permanent to its owner's hand.
Suspend 3—{1}{U} (Rather than cast this card from your hand, you may pay {1}{U} and exile it with three time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, you may cast it without paying its mana cost. It has haste.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match target artifact or enchantment; the other candidate instead matches target permanent.

---

## DEV-04-07 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_07`  
**Row SHA-256:** `b7e4c0a5b32938ef77ad737a6fb9b3ca82e44305b85abd2edcd378e7fa286051`

### Anchor
- Normalized value: `you_control`

```text
Draw cards equal to the mana value of target artifact or creature you control. An opponent gains control of that permanent.
```

### Candidate A
- Normalized value: `target_creature`

```text
Devoid (This card has no color.)
Target creature can't be blocked this turn.
Draw a card.
```

### Candidate B
- Normalized value: `you_control`

```text
Strive — This spell costs {2}{R} more to cast for each target beyond the first.
Choose any number of target creatures you control. For each of them, create a token that's a copy of that creature, except it has haste. Exile those tokens at the beginning of the next end step.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match controlled by you; the other candidate instead matches target creature.

---

## DEV-04-08 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_08`  
**Row SHA-256:** `eeccdd95770863f5dc76677142024d330a278bab82f28ec508eb394a186256f8`

### Anchor
- Normalized value: `opponent_controls`

```text
When this creature enters, you may sacrifice a creature. When you do, destroy target artifact an opponent controls.
```

### Candidate A
- Normalized value: `you_control`

```text
When this creature enters, destroy up to X target artifacts without mana abilities, where X is the number of Vampires you control.
```

### Candidate B
- Normalized value: `opponent_controls`

```text
When this creature enters, choose one —
• Disintegration Ray — Destroy target enchantment an opponent controls. You lose life equal to its mana value.
• Death Ray — Creatures you control gain deathtouch until end of turn.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match controlled by an opponent; the other candidate instead matches controlled by you.

---

## DEV-04-09 — target_eligibility / trade_off

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_09`  
**Row SHA-256:** `18312c76e6b2152ce00bf7cc7cdc398a8eeeb75882665487e6bed3d4721e0ca1`

### Anchor
- Normalized value: `target_creature`

```text
Black spells you cast cost {1} less to cast.
If a nontoken creature an opponent controls would die, instead exile it and you gain 2 life.
{4}{B}{B}, {T}: Put target creature card exiled with The Darkness Crystal onto the battlefield tapped under your control with two additional +1/+1 counters on it.
```

### Candidate A
- Normalized value: `target_creature`

```text
Equipped creature gets +2/+2 and has protection from green and from white.
Whenever equipped creature deals combat damage to a player, exile up to one target creature you own, then search your library for a basic land card. Put both cards onto the battlefield under your control, then shuffle.
Equip {2}
```

### Candidate B
- Normalized value: `target_nonland`

```text
When this enchantment enters, exile target nonland permanent an opponent controls until this enchantment leaves the battlefield.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match target creature; the other candidate instead matches target nonland permanent.

---

## DEV-04-10 — target_eligibility / trade_off

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_target_eligibility_10`  
**Row SHA-256:** `19049324586f9d18270688a98ea38157079a73a8f68722837ee8a19f2297fdae`

### Anchor
- Normalized value: `opponent_controls`

```text
Ward {2} (Whenever this enchantment becomes the target of a spell or ability an opponent controls, counter it unless that player pays {2}.)
When this enchantment enters, exile target artifact, creature, or enchantment an opponent controls until this enchantment leaves the battlefield.
```

### Candidate A
- Normalized value: `opponent_controls`

```text
You may cast this spell as though it had flash if you pay {2} more to cast it.
When this enchantment enters, exile target artifact or creature an opponent controls until this enchantment leaves the battlefield.
```

### Candidate B
- Normalized value: `target_creature`

```text
Choose one —
• Destroy target creature with no counters on it.
• Remove up to three counters from target creature.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match controlled by an opponent; the other candidate instead matches target creature.

---

## DEV-05-01 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_01`  
**Row SHA-256:** `32efab9890b4eba0bd84abf15a45b8d0408244a7d9bdd8d0ac73842904c61a21`

### Anchor
- Normalized value: `destroy`

```text
Destroy target creature or planeswalker that's blue or red. You gain 1 life.
```

### Candidate A
- Normalized value: `destroy`

```text
Destroy target creature without flying.
```

### Candidate B
- Normalized value: `damage`

```text
Roku's Mastery deals X damage to target creature. If X is 4 or more, scry 2. (Look at the top two cards of your library, then put any number of them on the bottom and the rest on top in any order.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match destroy; the other candidate instead matches damage.

---

## DEV-05-02 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_02`  
**Row SHA-256:** `ae836f3706a36c9e16dc7ca30c6479318f57579cd819e5754fb788f6851e3b31`

### Anchor
- Normalized value: `draw`

```text
When this creature leaves the battlefield, you draw two cards and each opponent draws a card.
```

### Candidate A
- Normalized value: `draw`

```text
When this creature leaves the battlefield, you may pay {2}. If you do, draw a card.
```

### Candidate B
- Normalized value: `sacrifice`

```text
{T}: Target creature gets +1/+1 until end of turn. When that creature leaves the battlefield this turn, sacrifice this creature. Activate only during combat and only if defending player controls no snow lands.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match draw; the other candidate instead matches sacrifice.

---

## DEV-05-03 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_03`  
**Row SHA-256:** `c026a2d09a18c4c91cf99291f2ff6e74fb4c0fe1e35269cc2bfa0bb171f9ea24`

### Anchor
- Normalized value: `put_counter`

```text
When this creature enters, look at the top four cards of your library. You may reveal an artifact card from among them and put it into your hand. Put the rest on the bottom of your library in a random order.
Whenever one or more artifacts you control enter, put a +1/+1 counter on this creature. This ability triggers only once each turn.
```

### Candidate A
- Normalized value: `put_counter`

```text
Eluge's power and toughness are each equal to the number of Islands you control.
Whenever Eluge enters or attacks, put a flood counter on target land. It's an Island in addition to its other types for as long as it has a flood counter on it.
The first instant or sorcery spell you cast each turn costs {U} (or {1}) less to cast for each land you control with a flood counter on it.
```

### Candidate B
- Normalized value: `destroy`

```text
All Slivers have "When this permanent enters, destroy target artifact or enchantment."
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match put a counter; the other candidate instead matches destroy.

---

## DEV-05-04 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_04`  
**Row SHA-256:** `49500a91ad2150dda593e2a53d7bd8ee6e13cc31ada8c2ca0b6844eecd150a59`

### Anchor
- Normalized value: `counter`

```text
Counter target spell. You may cast a creature, instant, sorcery, or planeswalker spell from your graveyard with mana value less than or equal to that spell's mana value without paying its mana cost.
```

### Candidate A
- Normalized value: `destroy`

```text
If you've cast another white spell this turn, you may cast this spell without paying its mana cost.
Destroy all enchantments.
```

### Candidate B
- Normalized value: `counter`

```text
Reveal any number of blue cards in your hand. Counter target spell unless its controller pays {1} for each card revealed this way.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match counter; the other candidate instead matches destroy.

---

## DEV-05-05 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_05`  
**Row SHA-256:** `2b0b64345c8b8da891e95296b10a4dc34f6234e54b95c2f4d29fd12b0f83ee70`

### Anchor
- Normalized value: `lose_life`

```text
Flying
Whenever a player casts a nonblack spell, that player loses 1 life.
```

### Candidate A
- Normalized value: `draw`

```text
Grakk can't attack or block.
Whenever you cast an Aura spell that targets a creature an opponent controls, draw a card. This ability triggers only once each turn.
```

### Candidate B
- Normalized value: `lose_life`

```text
Whenever an opponent casts or copies an instant or sorcery spell, they lose 1 life.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match life loss; the other candidate instead matches draw.

---

## DEV-05-06 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_06`  
**Row SHA-256:** `00bc68e8911521ad08ebca6c6eb092be642bfbb323112c0a7d2479db4331b772`

### Anchor
- Normalized value: `mill`

```text
When The Master enters, target player gets two rad counters.
{T}: Put target creature card in a graveyard that was milled this turn onto the battlefield under your control. It's a green Mutant with base power and toughness 3/3. (It loses its other colors and creature types.)
```

### Candidate A
- Normalized value: `create`

```text
When this creature enters, create a 1/1 white Human creature token.
```

### Candidate B
- Normalized value: `mill`

```text
Lifelink
Flesh Flayer — When this creature enters, mill three cards.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match mill; the other candidate instead matches create.

---

## DEV-05-07 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_07`  
**Row SHA-256:** `557a2bc844842212d0d65507b9e0ca7a0460b3388169bbf5a420489312d8c2fe`

### Anchor
- Normalized value: `tap`

```text
Search your library for up to X basic land cards, where X is the greatest power among creatures you control. Put those cards onto the battlefield tapped, then shuffle.
```

### Candidate A
- Normalized value: `tap`

```text
Search your library for up to two basic land cards and/or Gate cards, put them onto the battlefield tapped, then shuffle.
You take the initiative.
```

### Candidate B
- Normalized value: `create`

```text
Create two 1/1 white Vampire creature tokens with lifelink.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match tap; the other candidate instead matches create.

---

## DEV-05-08 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_08`  
**Row SHA-256:** `fbfee71bdabe4e08d8f4b94d4cdf6b65856abe27c7b0d5b36f826dafef230233`

### Anchor
- Normalized value: `counter`

```text
Counter target instant or sorcery spell. Its controller reveals cards from the top of their library until they reveal an instant or sorcery card. That player may cast that card without paying its mana cost. Then the player shuffles.
```

### Candidate A
- Normalized value: `lose_life`

```text
Target creature gets -3/-3 until end of turn. You lose 3 life.
```

### Candidate B
- Normalized value: `counter`

```text
This spell costs {1} less to cast if you control a Wizard.
Counter target spell.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match counter; the other candidate instead matches life loss.

---

## DEV-05-09 — operation / trade_off

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_09`  
**Row SHA-256:** `2ae05aa0fb1b83b3b34b5c82549d75ebada5f1c9ffc0256a9434341c48225793`

### Anchor
- Normalized value: `return`

```text
Morbid — When this creature enters, if a creature died this turn, return a creature card at random from your graveyard to your hand.
```

### Candidate A
- Normalized value: `discard`

```text
Converge — Target player discards X cards, where X is the number of colors of mana spent to cast this spell.
```

### Candidate B
- Normalized value: `return`

```text
Flying
When this creature enters, if you cast it, return any number of target permanent cards with cycling abilities from your graveyard to the battlefield.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match return; the other candidate instead matches discard.

---

## DEV-05-10 — operation / trade_off

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_operation_10`  
**Row SHA-256:** `60e24323fd81d53b89c78eb2a471f836ccd9a5e6733bad5eb31c6f0c04152b96`

### Anchor
- Normalized value: `sacrifice`

```text
Menace
Whenever a creature you control with menace becomes blocked, defending player sacrifices a creature of their choice that's blocking it.
{B}{R}: Creatures you control with menace get +1/+0 until end of turn.
```

### Candidate A
- Normalized value: `sacrifice`

```text
Protection from red
{W}, Sacrifice this creature: The next time a red source of your choice would deal damage this turn, prevent that damage.
```

### Candidate B
- Normalized value: `put_counter`

```text
Put two +1/+1 counters on target permanent.
Awaken 4—{6}{G} (If you cast this spell for {6}{G}, also put four +1/+1 counters on target land you control and it becomes a 0/0 Elemental creature with haste. It's still a land.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match sacrifice; the other candidate instead matches put a counter.

---

## DEV-06-01 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_01`  
**Row SHA-256:** `18f8d315df12f5bc87a6009bd66b697bce40de7afc1bfef76e4668284b1152d1`

### Anchor
- Normalized value: `next_turn`

```text
Flying
When this creature enters, if you cast it, target opponent takes an extra turn after this one. Until your next turn, you and planeswalkers you control gain protection from that player. (You and planeswalkers you control can't be targeted, dealt damage, or enchanted by anything controlled by that player.)
```

### Candidate A
- Normalized value: `next_turn`

```text
When this creature enters, detain up to two target creatures your opponents control. (Until your next turn, those creatures can't attack or block and their activated abilities can't be activated.)
```

### Candidate B
- Normalized value: `end_of_turn`

```text
Vigilance
When this creature enters, other creatures you control gain vigilance until end of turn.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match until your next turn; the other candidate instead matches until end of turn.

---

## DEV-06-02 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_02`  
**Row SHA-256:** `129f6ecf99e69aa03da38dc23a496a3523ebcb70bc797883bf814a4dce0195ad`

### Anchor
- Normalized value: `next_turn`

```text
+1: Until your next turn, creatures can't attack you or planeswalkers you control unless their controller pays 2 life for each of those creatures.
−3: Search your library for a Dragon card, reveal it, put it into your hand, then shuffle.
−7: Destroy all non-Dragon creatures.
Sivitri, Dragon Master can be your commander.
```

### Candidate A
- Normalized value: `end_of_turn`

```text
Compleated ({G/P} can be paid with {G} or 2 life. For each {G/P} paid with life, this planeswalker enters with two fewer loyalty counters.)
+1: Create an X/X green Phyrexian Horror creature token, where X is Nissa's loyalty.
−1: Destroy target artifact or enchantment.
−7: Until end of turn, creatures you control get +1/+1 for each Forest you control and gain trample.
```

### Candidate B
- Normalized value: `next_turn`

```text
+1: Until your next turn, whenever a creature deals combat damage to Vraska, destroy that creature.
−3: Destroy target nonland permanent.
−7: Create three 1/1 black Assassin creature tokens with "Whenever this token deals combat damage to a player, that player loses the game."
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match until your next turn; the other candidate instead matches until end of turn.

---

## DEV-06-03 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_03`  
**Row SHA-256:** `d5e8dabb95cadb1c410f3b2454798ecd40424af6425c333142a4ff0a76e01e0f`

### Anchor
- Normalized value: `while_condition`

```text
You may choose not to untap Lwaxana Troi during your untap step.
{2}, {T}: Choose another target creature you control. For as long as Lwaxana Troi remains tapped, if a triggered ability of that creature triggers, that ability triggers an additional time.
```

### Candidate A
- Normalized value: `while_condition`

```text
You may choose not to untap this creature during your untap step.
{T}: Tap target land. It doesn't untap during its controller's untap step for as long as this creature remains tapped.
```

### Candidate B
- Normalized value: `end_of_turn`

```text
Vigilance (Attacking doesn't cause this creature to tap.)
{8}: This creature and up to one other target creature each get +3/+3 until end of turn.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match for as long as a condition holds; the other candidate instead matches until end of turn.

---

## DEV-06-04 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_04`  
**Row SHA-256:** `1b38739b94b08dcfc6d5e590ba6a0d40e1051c1e4b783b94bf30720eaa971e3f`

### Anchor
- Normalized value: `next_turn`

```text
+1: Choose up to two target creatures. Until your next turn, whenever either of those creatures deals combat damage, you draw a card.
−2: Tap up to two target nonland permanents. They don't untap during their controller's next untap step.
−7: Draw three cards. You get an emblem with "You may cast spells from your hand without paying their mana costs."
```

### Candidate A
- Normalized value: `this_turn`

```text
Whenever you draw your second card each turn, put a +1/+1 counter on target creature you control.
+1: Draw a card.
−7: Creatures you control can't be blocked this turn.
```

### Candidate B
- Normalized value: `next_turn`

```text
+2: Until your next turn, up to one target creature gets -2/-0 and loses flying.
−3: Create a 4/4 blue Elemental Bird creature token with flying.
−8: You get an emblem with "Islands you control have '{T}: Draw a card.'"
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match until your next turn; the other candidate instead matches this turn.

---

## DEV-06-05 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_05`  
**Row SHA-256:** `7cce4e744040a8774b15271c40f91ba7c46980284dc98fc6c8577bb7416ab421`

### Anchor
- Normalized value: `end_of_next_turn`

```text
+1: Draw a card.
−3: Put target creature on top of its owner's library.
−8: Each creature target opponent controls phases out. Until the end of your next turn, they can't phase in. (Treat them and anything attached to them as though they don't exist.)
```

### Candidate A
- Normalized value: `end_of_next_turn`

```text
Whenever you cast an instant or sorcery spell, copy it. You may choose new targets for the copy. This ability triggers only once each turn.
+2: Add two mana in any combination of colors.
+1: Exile the top five cards of your library. Until the end of your next turn, you may cast an instant or sorcery spell from among those exiled cards.
−X: Chandra deals X damage to each of up to two targets.
```

### Candidate B
- Normalized value: `end_of_turn`

```text
+1: Scry 1. You may tap an untapped artifact you control. If you do, draw a card.
−2: Create two 1/1 colorless Thopter artifact creature tokens with flying. They gain haste until end of turn.
−4: You get an emblem with "Artifact creatures you control get +1/+1" and "Artifact spells you cast cost {1} less to cast."
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match until the end of your next turn; the other candidate instead matches until end of turn.

---

## DEV-06-06 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_06`  
**Row SHA-256:** `df1163da1bbbb9812e1423a8c62e95eb7abe7ade058ea079296935110104cbdf`

### Anchor
- Normalized value: `while_condition`

```text
Flying
When this creature enters, choose target Human or artifact an opponent controls. For as long as this creature remains on the battlefield, gain control of that permanent, it loses all abilities, and it can't attack or block.
```

### Candidate A
- Normalized value: `end_of_turn`

```text
Flash
When Yuriko enters, choose one —
• Target creature gets -X/-0 until end of turn, where X is the number of cards in your graveyard.
• Surveil 2. (Look at the top two cards of your library, then put any number of them into your graveyard and the rest on top of your library in any order.)
```

### Candidate B
- Normalized value: `while_condition`

```text
Flash
When this creature enters, counter up to one target activated or triggered ability. If an ability of an artifact, creature, or planeswalker is countered this way, that permanent loses all abilities for as long as this creature remains on the battlefield. (Mana abilities can't be targeted.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match for as long as a condition holds; the other candidate instead matches until end of turn.

---

## DEV-06-07 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_07`  
**Row SHA-256:** `fbe6760976fd8158346dbebfc4e9729312782414bd01a29b7ef4c92dab0054fd`

### Anchor
- Normalized value: `this_turn`

```text
All creatures able to block this creature do so.
Channel — {2}{G}{G}, Discard this card: All creatures able to block target creature this turn do so.
```

### Candidate A
- Normalized value: `this_turn`

```text
{G}, {T}, Discard a card: Prevent all combat damage that would be dealt this turn.
```

### Candidate B
- Normalized value: `end_of_turn`

```text
Reach
Discard a card: This creature gets +1/+1 until end of turn.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match this turn; the other candidate instead matches until end of turn.

---

## DEV-06-08 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_08`  
**Row SHA-256:** `b1c1ef48361944a92c550ac8c7191c4f159db0fa94ad78cdc4990b694f34af6b`

### Anchor
- Normalized value: `while_condition`

```text
You may choose not to untap The Pandorica during your untap step.
{1}{W}, {T}: Untap another target nonland permanent, then it phases out. It can't phase in for as long as The Pandorica remains tapped. When The Pandorica becomes untapped or leaves the battlefield, that permanent phases in. Activate only as a sorcery.
```

### Candidate A
- Normalized value: `while_condition`

```text
You may choose not to untap this artifact during your untap step.
{2}, {T}: Target creature gets +0/+3 for as long as this artifact remains tapped.
```

### Candidate B
- Normalized value: `end_of_turn`

```text
When this artifact enters, search your library for a basic Mountain, Plains, or Swamp card, reveal it, put it into your hand, then shuffle.
{2}{R}{W}{B}, {T}, Sacrifice this artifact: Create three 1/1 red Warrior creature tokens. They gain menace and haste until end of turn. Activate only as a sorcery. (A creature with menace can't be blocked except by two or more creatures.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match for as long as a condition holds; the other candidate instead matches until end of turn.

---

## DEV-06-09 — duration / trade_off

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_09`  
**Row SHA-256:** `469df9fa036bd837c6e5f35fe3310d54514684965b28e7a0c62c849e382da70b`

### Anchor
- Normalized value: `end_of_combat`

```text
Firebending 1 (Whenever this creature attacks, add {R}. This mana lasts until end of combat.)
Tap an untapped Ally you control: Exile target card from a graveyard.
Whenever this creature attacks, you may cast an Ally spell from among cards you own exiled with this creature.
```

### Candidate A
- Normalized value: `this_turn`

```text
Create a 2/2 green Wolf creature token.
Morbid — Create three 2/2 green Wolf creature tokens instead if a creature died this turn.
```

### Candidate B
- Normalized value: `end_of_combat`

```text
Firebending 2 (Whenever this creature attacks, add {R}{R}. This mana lasts until end of combat.)
Whenever you cast a spell while Fire Lord Azula is attacking, copy that spell. You may choose new targets for the copy. (A copy of a permanent spell becomes a token.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match until end of combat; the other candidate instead matches this turn.

---

## DEV-06-10 — duration / trade_off

**Question:** Which candidate has the same duration as the anchor?
**Split:** `dev`  
**Family:** `mined_dev_duration_10`  
**Row SHA-256:** `0189decbe7940447639e531b257c56558093c50f20969d6cb8162221fa73a407`

### Anchor
- Normalized value: `end_of_turn`

```text
Flying
When this creature enters, you may exile one or more creature cards from your graveyard. When you do, each other creature gets -X/-X until end of turn, where X is the number of cards exiled this way.
```

### Candidate A
- Normalized value: `this_turn`

```text
At the beginning of your end step, if you lost 2 or more life this turn, create a 2/2 black Zombie creature token.
{T}, Exile The Book of Vile Darkness and artifacts you control named Eye of Vecna and Hand of Vecna: Create Vecna, a legendary 8/8 black Zombie God creature token with indestructible and all triggered abilities of the exiled cards.
```

### Candidate B
- Normalized value: `end_of_turn`

```text
When The Fugitive Doctor enters, investigate.
Whenever The Fugitive Doctor attacks, you may sacrifice a Clue. When you do, target instant or sorcery card in your graveyard gains flashback {2}{R}{G} until end of turn. (You may cast that card from your graveyard for its flashback cost. Then exile it.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match until end of turn; the other candidate instead matches this turn.

---

## CONF-01-01 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `confirm`  
**Family:** `mined_confirm_trigger_event_01`  
**Row SHA-256:** `f5dc263b6bb9291afec22719a69aa45f4fc7e0ab1c45e4f4d07b25f2c580628a`

### Anchor
- Normalized value: `dies`

```text
When this creature dies, destroy target land.
```

### Candidate A
- Normalized value: `dies`

```text
Defender (This creature can't attack.)
Tap an untapped Merfolk you control: This creature can attack this turn as though it didn't have defender.
Tap an untapped Merfolk you control: This creature gets +2/+1 until end of turn.
When this creature dies, destroy all Merfolk tapped this turn to pay for its abilities.
```

### Candidate B
- Normalized value: `enters`

```text
Flash
Crash Landing — When Commander Sofia Daguerre enters, destroy up to one target legendary permanent. That permanent's controller creates a Junk token. (It's an artifact with "{T}, Sacrifice this token: Exile the top card of your library. You may play that card this turn. Activate only as a sorcery.")
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match dies; the other candidate instead matches enters the battlefield.

---

## CONF-01-02 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `confirm`  
**Family:** `mined_confirm_trigger_event_02`  
**Row SHA-256:** `674c37012bc58992e2deda656dd5fb0ba18b12423dc573a1af2cd2df76460f5a`

### Anchor
- Normalized value: `enters`

```text
This artifact enters with X charge counters on it, where X is your life total.
Landfall — Whenever a land you control enters, you may have your life total become the number of charge counters on this artifact.
```

### Candidate A
- Normalized value: `enters`

```text
When this Equipment enters, you may search your library and/or graveyard for a card named Eivor, Battle-Ready, reveal it, and put it into your hand. If you search your library this way, shuffle.
Equipped creature gets +2/+0 and has trample.
Equip {2}
```

### Candidate B
- Normalized value: `attacks`

```text
Trample
Whenever this Vehicle attacks or blocks, it gets +1/+1 until end of turn for each Spider you control.
Crew 2
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match enters the battlefield; the other candidate instead matches attacks.

---

## CONF-01-03 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `confirm`  
**Family:** `mined_confirm_trigger_event_03`  
**Row SHA-256:** `7a4be397a4db8b3adc8968a475cc3304fc9e4bc70df65741abd7465f4577c4b9`

### Anchor
- Normalized value: `attacks`

```text
Reach
Whenever a creature you control with power equal to its toughness attacks, it gains trample until end of turn.
```

### Candidate A
- Normalized value: `enters`

```text
When this creature enters, each player may search their library for a basic land card, reveal it, put it into their hand, then shuffle.
```

### Candidate B
- Normalized value: `attacks`

```text
Fear (This creature can't be blocked except by artifact creatures and/or black creatures.)
Whenever this creature attacks and isn't blocked, defending player gets a poison counter. (A player with ten or more poison counters loses the game.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match attacks; the other candidate instead matches enters the battlefield.

---

## CONF-01-04 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `confirm`  
**Family:** `mined_confirm_trigger_event_04`  
**Row SHA-256:** `cb8fc12f488e29e4d237583402c496670bb150c8ff599dde5dbe639500745a3c`

### Anchor
- Normalized value: `upkeep`

```text
Flying
At the beginning of your upkeep, you may return target creature card from your graveyard to the battlefield.
```

### Candidate A
- Normalized value: `dies`

```text
Trample
Soulshift 8 (When this creature dies, you may return target Spirit card with mana value 8 or less from your graveyard to your hand.)
```

### Candidate B
- Normalized value: `upkeep`

```text
Fear (This creature can't be blocked except by artifact creatures and/or black creatures.)
At the beginning of your upkeep, you may return target Goblin card from your graveyard to your hand.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match upkeep; the other candidate instead matches dies.

---

## CONF-01-05 — trigger_event / clean

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `confirm`  
**Family:** `mined_confirm_trigger_event_05`  
**Row SHA-256:** `3cba7e4231433817e6dd3f6fd6b57b203b8135df1154082d979f0fcf5d72c107`

### Anchor
- Normalized value: `casts`

```text
When you next cast an instant or sorcery spell this turn, copy that spell. You may choose new targets for the copy.
Flashback {1}{U}{R} (You may cast this card from your graveyard for its flashback cost. Then exile it.)
```

### Candidate A
- Normalized value: `casts`

```text
Devoid (This card has no color.)
Return target nonland permanent you don't control to its owner's hand.
Whenever you cast a colorless spell with mana value 7 or greater, you may exile this card from your graveyard. When you do, return each nonland permanent you don't control to its owner's hand.
```

### Candidate B
- Normalized value: `dies`

```text
Until end of turn, target creature gets +2/+0 and gains "When this creature dies or is put into exile from the battlefield, return it to its owner's hand."
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match casts a spell; the other candidate instead matches dies.

---

## CONF-01-06 — trigger_event / trade_off

**Question:** Which candidate shares the anchor's trigger event?
**Split:** `confirm`  
**Family:** `mined_confirm_trigger_event_06`  
**Row SHA-256:** `1dfb1cb6be1e435fd10921922f815b849ab6c1f7aad99161451e06b45b90c071`

### Anchor
- Normalized value: `casts`

```text
Flying
Cascade (When you cast this spell, exile cards from the top of your library until you exile a nonland card that costs less. You may cast it without paying its mana cost. Put the exiled cards on the bottom in a random order.)
```

### Candidate A
- Normalized value: `casts`

```text
Body Thief — When you cast this spell, you may exile a creature you control and put a takeover counter on it.
You may have The Master enter as a copy of a creature card in exile with a takeover counter on it.
```

### Candidate B
- Normalized value: `upkeep`

```text
({W/B} can be paid with either {W} or {B}.)
At the beginning of your upkeep, put target creature card from a graveyard onto the battlefield under your control.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match casts a spell; the other candidate instead matches upkeep.

---

## CONF-02-01 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_affected_player_set_01`  
**Row SHA-256:** `7953ecdfa41876b24aaf72e1a45b5759785a780d6a3fff264ba82773d7cf703b`

### Anchor
- Normalized value: `target_opponent`

```text
Spree (Choose one or more additional costs.)
+ {2}{R} — Untap all creatures you control. If it's your combat phase, there is an additional combat phase after this phase.
+ {2} — Creatures you control get +1/+0 and gain first strike until end of turn.
+ {R} — Choose target opponent. Whenever a creature you control deals combat damage to that player this turn, create a tapped Treasure token.
```

### Candidate A
- Normalized value: `target_player`

```text
Tap all lands target player controls and that player loses all unspent mana.
```

### Candidate B
- Normalized value: `target_opponent`

```text
Gift a card (You may promise an opponent a gift as you cast this spell. If you do, they draw a card before its other effects.)
Target opponent sacrifices a creature with the greatest power among creatures they control. If the gift was promised, return target creature card from your graveyard to your hand.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match one target opponent; the other candidate instead matches one target player.

---

## CONF-02-02 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_affected_player_set_02`  
**Row SHA-256:** `04b4243973fb35760f820da4dad7521fde75bb7e625d05f533b708d93d0ef00b`

### Anchor
- Normalized value: `target_opponent`

```text
Whenever a source you control deals damage to you, Daredevil deals that much damage to target opponent.
Whenever Daredevil attacks, exile the top card of your library. Daredevil deals damage to you equal to that card's mana value. You may play it this turn.
```

### Candidate A
- Normalized value: `each_opponent`

```text
Menace
Myriad (Whenever this creature attacks, for each opponent other than defending player, you may create a token copy that's tapped and attacking that player or a planeswalker they control. Exile the tokens at end of combat.)
```

### Candidate B
- Normalized value: `target_opponent`

```text
When this creature dies, target opponent creates two Treasure tokens. (They're artifacts with "{T}, Sacrifice this token: Add one mana of any color.")
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match one target opponent; the other candidate instead matches each opponent.

---

## CONF-02-03 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_affected_player_set_03`  
**Row SHA-256:** `81e80c3f5088764fc7e7b570453599195b996d2490de171d8ab1dd23868251cb`

### Anchor
- Normalized value: `each_player`

```text
All Slivers have "{1}, Sacrifice this permanent: Each player discards a card."
```

### Candidate A
- Normalized value: `target_opponent`

```text
First strike
{T}: Reveal your hand and discard a card of target opponent's choice. Then that player reveals their hand and discards a card of your choice. Activate only as a sorcery.
```

### Candidate B
- Normalized value: `each_player`

```text
{4}{W}, {T}, Sacrifice this creature: Each player chooses a number of lands they control equal to the number of lands controlled by the player who controls the fewest, then sacrifices the rest. Players discard cards and sacrifice creatures the same way.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match each player; the other candidate instead matches one target opponent.

---

## CONF-02-04 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_affected_player_set_04`  
**Row SHA-256:** `1d5d9f4a9d470a624843b67623afe7c7c6ed0dfa18f62e5ebadbe98d033a2a78`

### Anchor
- Normalized value: `each_opponent`

```text
Flying, lifelink
When this creature enters, return target permanent card with mana value 4 or less from your graveyard to the battlefield.
Encore {6}{W}{W} ({6}{W}{W}, Exile this card from your graveyard: For each opponent, create a token copy that attacks that opponent this turn if able. They gain haste. Sacrifice them at the beginning of the next end step. Activate only as a sorcery.)
```

### Candidate A
- Normalized value: `target_opponent`

```text
Menace
When this creature enters, target opponent reveals their hand. You choose a nonland card from it. That player discards that card.
Evoke—Exile a black card from your hand.
```

### Candidate B
- Normalized value: `each_opponent`

```text
Whenever Krang & Shredder enter or attack, each opponent exiles cards from the top of their library until they exile a nonland card.
Disappear — At the beginning of your end step, if a permanent left the battlefield under your control this turn, you may cast a card exiled with Krang & Shredder without paying its mana cost.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match each opponent; the other candidate instead matches one target opponent.

---

## CONF-02-05 — affected_player_set / clean

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_affected_player_set_05`  
**Row SHA-256:** `487cbef1ae24788856a50024af641e3002881b2731a1c6a2aa0b89c8a87b1593`

### Anchor
- Normalized value: `target_player`

```text
(As this Saga enters and after your draw step, add a lore counter. Sacrifice after IV.)
I, II, III — Until your next turn, whenever you cast an instant or sorcery spell, target player mills cards equal to that spell's mana value.
IV — Draw a card. If a graveyard has twenty or more cards in it, draw three cards instead.
```

### Candidate A
- Normalized value: `target_opponent`

```text
As this enchantment enters, choose Mirran or Phyrexian.
• Mirran — Whenever you cast an artifact spell, create a 1/1 colorless Myr artifact creature token.
• Phyrexian — At the beginning of your end step, draw a card, then discard a card. Then if there are fifteen or more artifact cards in your graveyard, target opponent loses the game.
```

### Candidate B
- Normalized value: `target_player`

```text
Whenever another Goblin you control is put into a graveyard from the battlefield, you may have this enchantment deal 1 damage to target player or planeswalker.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match one target player; the other candidate instead matches one target opponent.

---

## CONF-02-06 — affected_player_set / trade_off

**Question:** Which candidate affects the same player set as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_affected_player_set_06`  
**Row SHA-256:** `57ebb6418a7cd0ed25ba659e7b5c255f016f70f4d9532faf20082d1a041a19ec`

### Anchor
- Normalized value: `each_player`

```text
Kicker {R} (You may pay an additional {R} as you cast this spell.)
If this spell was kicked, it has split second. (As long as this spell is on the stack, players can't cast spells or activate abilities that aren't mana abilities.)
Molten Disaster deals X damage to each creature without flying and each player.
```

### Candidate A
- Normalized value: `each_player`

```text
Flame Rift deals 4 damage to each player.
```

### Candidate B
- Normalized value: `target_player`

```text
Partner with Yannik, Scavenging Sentinel (When this creature enters, target player may put Yannik into their hand from their library, then shuffle.)
Menace
Whenever another creature you control leaves the battlefield, if it had one or more counters on it, you draw a card and you lose 1 life.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match each player; the other candidate instead matches one target player.

---

## CONF-03-01 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_zone_01`  
**Row SHA-256:** `1855f80d126b5139a9f74b16fa43f33a69a4adf20528484fa767f2df0cb6ab32`

### Anchor
- Normalized value: `to_graveyard`

```text
All creatures get -1/-1 until end of turn.
Surveil 2. (Look at the top two cards of your library, then put any number of them into your graveyard and the rest on top of your library in any order.)
```

### Candidate A
- Normalized value: `to_hand`

```text
Reveal the top ten cards of your library. Starting with the next opponent in turn order, each opponent chooses a different nonland card from among them. Put the chosen cards into your hand and the rest on the bottom of your library in a random order.
```

### Candidate B
- Normalized value: `to_graveyard`

```text
Target opponent reveals the top seven cards of their library. You may cast an instant or sorcery spell from among them without paying its mana cost. Then that player puts the rest into their graveyard.
Spell mastery — If there are two or more instant and/or sorcery cards in your graveyard, you may cast up to two instant and/or sorcery spells from among the revealed cards instead of one.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match to the graveyard; the other candidate instead matches to a hand.

---

## CONF-03-02 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_zone_02`  
**Row SHA-256:** `a6bc596d5f920b223fea4933c342dfccc637af720a3c800a59a7ceee6f267dce`

### Anchor
- Normalized value: `to_graveyard`

```text
Flying
{2}: Search your library for a Dragon permanent card and put it into your graveyard. If you do, Scion of the Ur-Dragon becomes a copy of that card until end of turn. Then shuffle.
```

### Candidate A
- Normalized value: `to_graveyard`

```text
Flying, trample
Pay 2 life: Surveil 2. (Look at the top two cards of your library, then put any number of them into your graveyard and the rest on top of your library in any order.)
```

### Candidate B
- Normalized value: `from_graveyard`

```text
Flying
Other Spirits you control get +1/+1.
Spells you cast from your graveyard cost {1} less to cast.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match to the graveyard; the other candidate instead matches from the graveyard.

---

## CONF-03-03 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_zone_03`  
**Row SHA-256:** `85fbe2c4f73cf70fdf901dc0b0f8a51dfb92e2dd3c98f7835d7df68ebbcf03c1`

### Anchor
- Normalized value: `from_battlefield`

```text
Whenever Ragavan deals combat damage to a player, create a Treasure token and exile the top card of that player's library. Until end of turn, you may cast that card.
Dash {1}{R} (You may cast this spell for its dash cost. If you do, it gains haste, and it's returned from the battlefield to its owner's hand at the beginning of the next end step.)
```

### Candidate A
- Normalized value: `from_battlefield`

```text
Whenever one or more cards are put into exile from your hand or a spell or ability you control exiles one or more permanents from the battlefield, put that many +1/+1 counters on this creature.
As long as this creature has five or more counters on it, it has flying and is an Angel in addition to its other types.
As long as this creature has ten or more counters on it, it has indestructible and is a God in addition to its other types.
```

### Candidate B
- Normalized value: `to_graveyard`

```text
Madness {2}{B} (If you discard this card, discard it into exile. When you do, cast it for its madness cost or put it into your graveyard.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match from the battlefield; the other candidate instead matches to the graveyard.

---

## CONF-03-04 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_zone_04`  
**Row SHA-256:** `a04e39725c08fbcbb8356c24b06a8e1a210a43fa0e4ee8e7e189219705fded60`

### Anchor
- Normalized value: `from_graveyard`

```text
Mill four cards, then return a creature card and a land card from your graveyard to your hand.
```

### Candidate A
- Normalized value: `from_graveyard`

```text
Shuffle all cards from your graveyard into your library. Target player mills that many cards.
```

### Candidate B
- Normalized value: `to_graveyard`

```text
Target creature gets -3/-3 until end of turn. Target player mills three cards. (They put the top three cards of their library into their graveyard.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match from the graveyard; the other candidate instead matches to the graveyard.

---

## CONF-03-05 — zone / clean

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_zone_05`  
**Row SHA-256:** `667c7bfdb05af4981c1b9564f3dfa31400431b86310e200daeca1c05056f3afb`

### Anchor
- Normalized value: `to_battlefield`

```text
Each player sacrifices all artifacts, enchantments, and nonbasic lands they control. For each land sacrificed this way, its controller may search their library for a basic land card and put it onto the battlefield tapped. Then each player who searched their library this way shuffles.
```

### Candidate A
- Normalized value: `from_graveyard`

```text
For each player, choose friend or foe. Each friend returns a creature card from their graveyard to their hand. Each foe sacrifices a creature of their choice.
```

### Candidate B
- Normalized value: `to_battlefield`

```text
As an additional cost to cast this spell, sacrifice an artifact or creature.
Search your library for an Equipment or Vehicle card, put that card onto the battlefield, then shuffle. If it has mana value less than the sacrificed permanent's mana value, scry 2.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match to the battlefield; the other candidate instead matches from the graveyard.

---

## CONF-03-06 — zone / trade_off

**Question:** Which candidate uses the same source or destination zone as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_zone_06`  
**Row SHA-256:** `fb936a13a338edeeb079fc41567d9b22845d8017128cccc68f24701161668fd7`

### Anchor
- Normalized value: `to_graveyard`

```text
When this enchantment enters, incubate 3. (Create an Incubator token with three +1/+1 counters on it and "{2}: Transform this token." It transforms into a 0/0 Phyrexian artifact creature.)
Whenever a Phyrexian you control dies, surveil 1. (Look at the top card of your library. You may put that card into your graveyard.)
```

### Candidate A
- Normalized value: `to_hand`

```text
When this Equipment enters, learn. (You may reveal a Lesson card you own from outside the game and put it into your hand, or discard a card to draw a card.)
Equipped creature gets +1/+1 and has lifelink.
Equip {1}{B}
```

### Candidate B
- Normalized value: `to_graveyard`

```text
Skeletons you control get +1/+0 and have haste.
When this enchantment enters, create a 2/2 black Skeleton Pirate creature token.
At the beginning of your end step, if you descended this turn, you may pay 1 life. If you do, return this enchantment to its owner's hand. (You descended if a permanent card was put into your graveyard from anywhere.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match to the graveyard; the other candidate instead matches to a hand.

---

## CONF-04-01 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_target_eligibility_01`  
**Row SHA-256:** `99d5e78cc9f703207d88ae32ddb16473fe6e1b058f9769cb14f4be5fd0f56738`

### Anchor
- Normalized value: `target_artifact_enchantment`

```text
Destroy target artifact or enchantment.
Conspire (As you cast this spell, you may tap two untapped creatures you control that share a color with it. When you do, copy it and you may choose a new target for the copy.)
```

### Candidate A
- Normalized value: `target_artifact_enchantment`

```text
For each opponent, destroy up to one target artifact or enchantment that player controls.
Cycling {6}{W}{W} ({6}{W}{W}, Discard this card: Draw a card.)
When you cycle this card, destroy all artifacts and enchantments.
```

### Candidate B
- Normalized value: `target_creature`

```text
Kicker {2}{B}{B}
Choose one. If this spell was kicked, choose any number instead.
• Target opponent discards two cards.
• Return target creature card with mana value 2 or less from your graveyard to the battlefield.
• Destroy target creature with mana value 3 or less.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match target artifact or enchantment; the other candidate instead matches target creature.

---

## CONF-04-02 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_target_eligibility_02`  
**Row SHA-256:** `a13d6bc94e5624831cf1d56d54a7e0f5a72130ea6506a09f9ff925387354b467`

### Anchor
- Normalized value: `target_artifact_enchantment`

```text
Ravenous (This creature enters with X +1/+1 counters on it. If X is 5 or more, draw a card when it enters.)
Trample
Heavy Power Hammer — Whenever this creature deals combat damage to a player, destroy target artifact or enchantment that player controls.
```

### Candidate A
- Normalized value: `target_artifact_enchantment`

```text
Squad {2} (As an additional cost to cast this spell, you may pay {2} any number of times. When this creature enters, create that many tokens that are copies of it.)
Grav-cannon — When this creature enters, destroy up to one target artifact or enchantment.
```

### Candidate B
- Normalized value: `target_creature`

```text
When this creature enters, you may destroy target creature with power 1 or less.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match target artifact or enchantment; the other candidate instead matches target creature.

---

## CONF-04-03 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_target_eligibility_03`  
**Row SHA-256:** `20c2d5fcf7826c18299c28cf0e875cfb44b9a9c86a83e4037c24935a07c373ef`

### Anchor
- Normalized value: `you_control`

```text
Exile up to two target creatures you control, then return those cards to the battlefield under their owner's control.
```

### Candidate A
- Normalized value: `you_control`

```text
Exile up to two target creatures you control, then return those cards to the battlefield under their owner's control.
Draw a card.
```

### Candidate B
- Normalized value: `target_creature`

```text
This spell costs {1} less to cast for each opponent you're attacking.
Exile target creature.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match controlled by you; the other candidate instead matches target creature.

---

## CONF-04-04 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_target_eligibility_04`  
**Row SHA-256:** `58630a1bbd68c28705c9fdf16889cd6118f3eafac378b35d1b271343802a45df`

### Anchor
- Normalized value: `opponent_controls`

```text
When this creature enters, choose up to one —
• Destroy target artifact an opponent controls.
• This creature fights target Zombie an opponent controls.
```

### Candidate A
- Normalized value: `target_permanent`

```text
When this creature enters, choose one —
• Put a shield counter on target permanent. (If it would be dealt damage or destroyed, remove a shield counter from it instead.)
• Proliferate. (Choose any number of permanents and/or players, then give each another counter of each kind already there.)
```

### Candidate B
- Normalized value: `opponent_controls`

```text
When this creature enters, you may sacrifice a creature or Vehicle. When you do, destroy target artifact an opponent controls.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match controlled by an opponent; the other candidate instead matches target permanent.

---

## CONF-04-05 — target_eligibility / clean

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_target_eligibility_05`  
**Row SHA-256:** `8bf0d03091bb2cfb576237cd013b00d3b1cd05abf5954e0bffb2320f2247d995`

### Anchor
- Normalized value: `target_artifact_enchantment`

```text
Choose one —
• Destroy target monocolored creature.
• Destroy target artifact or enchantment.
• Draw two cards, then discard a card.
```

### Candidate A
- Normalized value: `target_creature`

```text
Choose one —
• You gain 4 life.
• Destroy target enchantment.
• Put a +1/+1 counter on target creature.
```

### Candidate B
- Normalized value: `target_artifact_enchantment`

```text
Destroy target artifact or enchantment.
Draw a card at the beginning of the next turn's upkeep.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match target artifact or enchantment; the other candidate instead matches target creature.

---

## CONF-04-06 — target_eligibility / trade_off

**Question:** Which candidate has the same targeting restriction as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_target_eligibility_06`  
**Row SHA-256:** `1ca9cf06cf8372fa3b08768a6bbe9d832a66f994102b93fb826c26e3148321ba`

### Anchor
- Normalized value: `opponent_controls`

```text
When this creature enters, tap target artifact or creature an opponent controls. If {S} was spent to cast this spell, that permanent doesn't untap during its controller's next untap step. ({S} is mana from a snow source.)
```

### Candidate A
- Normalized value: `target_creature`

```text
0: Exile Kaya or up to one target creature. Return that card to the battlefield under its owner's control at the beginning of your next upkeep. You lose 2 life.
−1: Each opponent loses 2 life and you gain 2 life.
−2: Each opponent discards a card and you draw a card.
```

### Candidate B
- Normalized value: `opponent_controls`

```text
When this creature enters, if you control an artifact, tap target artifact or creature an opponent controls and put a stun counter on it. (If a permanent with a stun counter would become untapped, remove one from it instead.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match controlled by an opponent; the other candidate instead matches target creature.

---

## CONF-05-01 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_operation_01`  
**Row SHA-256:** `60d9d10efa5972f651b3b8b46cf2fa0db6ce9a67255340908d6a99ecff8ae7f9`

### Anchor
- Normalized value: `lose_life`

```text
At the beginning of each player's end step, if no permanents left the battlefield this turn, that player loses X life, where X is Sarevok's power.
Choose a Background (You can have a Background as a second commander.)
```

### Candidate A
- Normalized value: `lose_life`

```text
Flying
Toxic Spores — At the beginning of your end step, if a permanent you controlled left the battlefield this turn, each opponent loses 3 life.
```

### Candidate B
- Normalized value: `put_counter`

```text
At the beginning of your end step, for each player, put a +1/+1 counter on up to one target creature that player controls.
Each creature with one or more counters on it can't attack you or planeswalkers you control unless its controller pays {X}, where X is the number of counters on that creature.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match life loss; the other candidate instead matches put a counter.

---

## CONF-05-02 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_operation_02`  
**Row SHA-256:** `0a601486ecf07f46c833bb422aa9847fed9fc3207f41afb9cf884d505c9e0dcd`

### Anchor
- Normalized value: `tap`

```text
You may pay {3}{G} rather than pay this spell's mana cost.
Search your library for up to four basic land cards and reveal them. Put one of them onto the battlefield tapped under an opponent's control if the {3}{G} cost was paid. Put two of them onto the battlefield tapped under your control and the rest into your hand. Then shuffle.
```

### Candidate A
- Normalized value: `tap`

```text
Look at the top twenty cards of your library, put any number of land cards from among them onto the battlefield tapped, then shuffle. You gain 8 life.
```

### Candidate B
- Normalized value: `create`

```text
Create three 1/1 colorless Servo artifact creature tokens.
You may cast a spell with mana value 3 or less from your hand without paying its mana cost.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match tap; the other candidate instead matches create.

---

## CONF-05-03 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_operation_03`  
**Row SHA-256:** `8c5d145bb84dc8fd6c6f5cba6e9c905cf82ee33ed1854b36dcbe960baf3be1d0`

### Anchor
- Normalized value: `discard`

```text
Discard a card at random: This creature gets +1/+0 and gains first strike until end of turn.
```

### Candidate A
- Normalized value: `sacrifice`

```text
Flying
You may cast this creature from your graveyard by paying {B}{B} and sacrificing two creatures rather than paying its mana cost.
```

### Candidate B
- Normalized value: `discard`

```text
First strike
Bloodrush — {2}{R}, Discard this card: Target attacking creature gets +3/+1 and gains first strike until end of turn.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match discard; the other candidate instead matches sacrifice.

---

## CONF-05-04 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_operation_04`  
**Row SHA-256:** `50b772858ac9b5aaed226481e3799c1ea81aa466ea3c3aaff48fe66922fae833`

### Anchor
- Normalized value: `sacrifice`

```text
Domain — This spell costs {2} less to cast for each basic land type among lands you control.
Flying
Domain — At the beginning of your upkeep, sacrifice this creature unless you pay {10}. This cost is reduced by {2} for each basic land type among lands you control.
```

### Candidate A
- Normalized value: `exile`

```text
Flying, protection from black
Suspend 3—{1}{W} (Rather than cast this card from your hand, you may pay {1}{W} and exile it with three time counters on it. At the beginning of your upkeep, remove a time counter. When the last is removed, you may cast it without paying its mana cost. It has haste.)
```

### Candidate B
- Normalized value: `sacrifice`

```text
Trample
Echo {1}{G}{G} (At the beginning of your upkeep, if this came under your control since the beginning of your last upkeep, sacrifice it unless you pay its echo cost.)
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match sacrifice; the other candidate instead matches exile.

---

## CONF-05-05 — operation / clean

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_operation_05`  
**Row SHA-256:** `c0cf3feb88ec0e8722371f763de244eb5f1e6f05dfad48c16aab36720599a37d`

### Anchor
- Normalized value: `tap`

```text
Ward {2} (Whenever this creature becomes the target of a spell or ability an opponent controls, counter it unless that player pays {2}.)
Enlist (As this creature attacks, you may tap a nonattacking creature you control without summoning sickness. When you do, add its power to this creature's until end of turn.)
```

### Candidate A
- Normalized value: `tap`

```text
Whenever an opponent taps an artifact for mana, gain control of that artifact until the end of your next turn.
```

### Candidate B
- Normalized value: `return`

```text
Flying
{2}, Return two lands you control to their owner's hand: Copy target instant or sorcery spell. You may choose new targets for the copy.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match tap; the other candidate instead matches return.

---

## CONF-05-06 — operation / trade_off

**Question:** Which candidate performs the same operation as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_operation_06`  
**Row SHA-256:** `93fc533e90a42e883d4361ed2f796967bf5a17ff8b8c825cb1909b0e968ba30e`

### Anchor
- Normalized value: `untap`

```text
Skulk (This creature can't be blocked by creatures with greater power.)
When this creature enters, target creature an opponent controls doesn't untap during its controller's next untap step.
```

### Candidate A
- Normalized value: `untap`

```text
When this creature enters, untap target creature.
```

### Candidate B
- Normalized value: `lose_life`

```text
Whenever you cast a spell during an opponent's turn, you may have each opponent lose 1 life.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match untap; the other candidate instead matches life loss.

---

## CONF-06-01 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_duration_01`  
**Row SHA-256:** `7770556615a962c7c7f3ce865725146b7509cdf7ca80a2718eb5fbae9a9eb6a0`

### Anchor
- Normalized value: `this_turn`

```text
Aurelia's Fury deals X damage divided as you choose among any number of targets. Tap each creature dealt damage this way. Players dealt damage this way can't cast noncreature spells this turn.
```

### Candidate A
- Normalized value: `this_turn`

```text
Cast this spell only during an opponent's turn.
Tap target creature that player controls. That creature deals damage equal to its power to the player. Prevent all combat damage that would be dealt to and dealt by the creature this turn.
```

### Candidate B
- Normalized value: `next_turn`

```text
Convoke (Your creatures can help cast this spell. Each creature you tap while casting this spell pays for {1} or one mana of that creature's color.)
Any number of target nonland permanents you control phase out. (Treat them and anything attached to them as though they don't exist until your next turn.)
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match this turn; the other candidate instead matches until your next turn.

---

## CONF-06-02 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_duration_02`  
**Row SHA-256:** `4f06e3f24e6a8632a510654ccf368ef6c194a6190eff7d8c3c015f45aa3d9060`

### Anchor
- Normalized value: `end_of_combat`

```text
Firebending 2 (Whenever this creature attacks, add {R}{R}. This mana lasts until end of combat.)
When Azula enters, target opponent exiles a nontoken creature they control, then they exile a nonland card from their graveyard.
During your turn, you may cast cards exiled with Azula and you may cast them as though they had flash. Mana of any type can be spent to cast those spells.
```

### Candidate A
- Normalized value: `end_of_combat`

```text
Firebending X, where X is Fire Lord Zuko's power. (Whenever this creature attacks, add X {R}. This mana lasts until end of combat.)
Whenever you cast a spell from exile and whenever a permanent you control enters from exile, put a +1/+1 counter on each creature you control.
```

### Candidate B
- Normalized value: `end_of_next_turn`

```text
Trample
When Hugs enters, exile the top X cards of your library. Until the end of your next turn, you may play those cards.
You may play an additional land on each of your turns.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match until end of combat; the other candidate instead matches until the end of your next turn.

---

## CONF-06-03 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_duration_03`  
**Row SHA-256:** `fbf8bf69345099708bc91002886da9498f84f53d40e3fa124c0499d0d11a7490`

### Anchor
- Normalized value: `this_turn`

```text
Whenever another creature or artifact you control is put into a graveyard from the battlefield, put an oil counter on this creature.
Whenever this creature attacks, you may remove two oil counters from it. When you do, target creature can't block this turn.
```

### Candidate A
- Normalized value: `end_of_turn`

```text
Flying
Training (Whenever this creature attacks with another creature with greater power, put a +1/+1 counter on this creature.)
Whenever this creature attacks, you may pay {1}{W}. If you do, target attacking creature without flying gains flying until end of turn.
```

### Candidate B
- Normalized value: `this_turn`

```text
Trample
At the beginning of combat on your turn, if you've cast a noncreature spell this turn, put four +1/+1 counters on The Thing.
Whenever The Thing attacks, you may pay {R}{G}{W}{U}. When you do, double the number of each kind of counter on any number of target permanents you control.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match this turn; the other candidate instead matches until end of turn.

---

## CONF-06-04 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_duration_04`  
**Row SHA-256:** `cf100b41b0ff2ec6eca9c303caedc87b70a67e32560fe5e046bc4aa16f7226b0`

### Anchor
- Normalized value: `end_of_turn`

```text
This creature can't be blocked by more than one creature.
{5}: Target Elf you control gets +2/+2 until end of turn.
```

### Candidate A
- Normalized value: `this_turn`

```text
Defender, flying
{1}{W}: Creatures you control with defender can attack this turn as though they didn't have defender.
```

### Candidate B
- Normalized value: `end_of_turn`

```text
Protection from black
{W}: Target creature gains protection from black until end of turn.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match until end of turn; the other candidate instead matches this turn.

---

## CONF-06-05 — duration / clean

**Question:** Which candidate has the same duration as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_duration_05`  
**Row SHA-256:** `11e2bf380d1abaa3f68bce396a25c16dd254e9d55ee04ac5974d1b4828c641c4`

### Anchor
- Normalized value: `end_of_next_turn`

```text
Council's dilemma — Starting with you, each player votes for past or present. You mill a card for each past vote, then Fateful Tempest deals damage to each opponent equal to the total mana value of cards milled this way. Exile the top card of your library for each present vote. Until the end of your next turn, you may play the exiled cards.
```

### Candidate A
- Normalized value: `end_of_turn`

```text
Discard your hand, then draw four cards. For each card discarded this way, creatures you control get +1/+0 until end of turn.
Plot {3}{R} (You may pay {3}{R} and exile this card from your hand. Cast it as a sorcery on a later turn without paying its mana cost. Plot only as a sorcery.)
```

### Candidate B
- Normalized value: `end_of_next_turn`

```text
Exile the top two cards of your library. Until the end of your next turn, you may play those cards.
```

**Proposed answer:** `B`
**Proposed rationale:** The anchor and candidate B both match until the end of your next turn; the other candidate instead matches until end of turn.

---

## CONF-06-06 — duration / trade_off

**Question:** Which candidate has the same duration as the anchor?
**Split:** `confirm`  
**Family:** `mined_confirm_duration_06`  
**Row SHA-256:** `f02c2f699f105b2ec81139beec9c7c5d27e08a291c4c798dc617da0a155a5076`

### Anchor
- Normalized value: `end_of_next_turn`

```text
Haste
Feldon can't block.
Whenever Feldon is dealt damage, exile that many cards from the top of your library. Choose one of them. Until the end of your next turn, you may play that card.
```

### Candidate A
- Normalized value: `end_of_next_turn`

```text
{T}, Discard a card: Exile the top card of your library. Until the end of your next turn, you may play that card.
```

### Candidate B
- Normalized value: `end_of_turn`

```text
{T}: Add {C}.
{1}, {T}: Add one mana of any color.
Smear Campaign — {1}, {T}: Target legendary creature gains menace until end of turn. Activate only as a sorcery.
```

**Proposed answer:** `A`
**Proposed rationale:** The anchor and candidate A both match until the end of your next turn; the other candidate instead matches until end of turn.

---
