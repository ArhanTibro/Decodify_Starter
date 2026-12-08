# Progress Tracker

> Read this first. It shows exactly where work stopped. The plan and the scope of each work process are in [PLAN.md](PLAN.md).
> Update this file after every finished work process (WP) and milestone: tick the boxes, fill in the branch status, and add a line to the handoff log.

**Current milestone:** M0: Foundation
**Next WP to start:** WP 0.1 (`feat/wp0.1-foundation`)
**Integration branch:** `dev`
**Placeholder art source:** `D:\placeholder` (empty so far; generated placeholders in use)

Legend: `[ ]` not started · `[~]` in progress · `[x]` done and merged into `dev`

---

## Milestone overview

| Milestone | Target time | Status |
| :--- | :--- | :--- |
| M0 Foundation | T+0:15 | [ ] |
| M1 Combat Core | T+0:50 | [ ] |
| M2 Hub and Roguelike Loop | T+1:25 | [ ] |
| M3 Levels 1–3 and Son Bosses | T+2:05 | [ ] |
| M4 Final Level: Haradhon | T+2:20 | [ ] |
| M5 Polish and Audio (freeze) | T+2:30 | [ ] |
| M6 AI Bonus (optional) | T+2:30 | [ ] |
| M7 Submission | T+3:00 | [ ] |

---

## M0: Foundation

### [ ] WP 0.1 Foundation and placeholders (`feat/wp0.1-foundation`)
- [ ] Asset manifest `src/config/assets.ts` with generated-placeholder fallback
- [ ] Preload wiring loads only the files that exist and never errors on missing art
- [ ] `src/content/story.ts` (names, lines, shop text placeholders)
- [ ] Themes `water`, `grove`, `thicket`, `castle`
- [ ] Title subtitle "The Curse of Haradhon" (Decodify name unchanged)
- [ ] World structure in `worlds.ts` (Hub + L1–L4 stubs)
- [ ] `npm run check` green

## M1: Combat Core

### [ ] WP 1.1 Hero combat and dodge (`feat/wp1.1-combat-core`)
- [ ] `Hero` subclass via `createPlayer`
- [ ] Weapon table `src/config/weapons.ts` (Sword, Dagger, Bow, Spear)
- [ ] Attack hitboxes and fixed combo chain
- [ ] Bow projectile (arrow)
- [ ] Dodge: cooldown, charges, i-frames (config-driven)
- [ ] Player HP and HUD HP bar + dodge charges
- [ ] `npm run check` green

### [ ] WP 1.2 Enemies with HP (`feat/wp1.2-enemies`)
- [ ] `Enemy` HP, hurt flash, knockback, contact damage
- [ ] Original enemy #1
- [ ] Original enemy #2
- [ ] Original enemy #3 (ranged)
- [ ] Gold drops
- [ ] Unit tests (damage and combo logic)
- [ ] `npm run check` green

## M2: Hub and Roguelike Loop

### [ ] WP 2.1 Run state and economy (`feat/wp2.1-run-economy`)
- [ ] SaveManager v2 + migration (bank, skills, rescued NPCs, shops, freed sons)
- [ ] Run state: carried gold and equipment
- [ ] Death rule: lose equipment, 10% gold to bank, return to Hub
- [ ] Unit tests (death rule, migration)
- [ ] `npm run check` green

### [ ] WP 2.2 Hub, portals and NPC rescue (`feat/wp2.2-hub-portals`)
- [ ] `hub.json` level
- [ ] `Portal` entity (locked/unlocked; portal 4 gated by freeing the 3 sons)
- [ ] `npc.captive` rescue entity → unlocks its shop
- [ ] Shopkeepers appear in the Hub once unlocked
- [ ] Title → Hub flow; Level Select + `U` still work
- [ ] `npm run check` green

### [ ] WP 2.3 Shops (`feat/wp2.3-shops`)
- [ ] `ShopScene` overlay
- [ ] Speed shop (skills + weapon)
- [ ] Damage shop (skills + weapon)
- [ ] Health shop (skills + weapon)
- [ ] `src/config/shops.ts` prices and effects
- [ ] Purchased skills apply to the hero
- [ ] `npm run check` green

## M3: Levels 1–3 and Son Bosses

### [ ] WP 3.1 Boss framework (`feat/wp3.1-boss-framework`)
- [ ] `Boss` base: HP bar, phases, data-driven attack patterns
- [ ] Arena lock + defeat → "son freed" flag + story text
- [ ] `npm run check` green

### [ ] WP 3.2 Level 1: The Drowned Ghat (`feat/wp3.2-level-water`)
- [ ] Level layout + water theme
- [ ] Water hazard mechanic
- [ ] Captive NPC → Speed shop
- [ ] Son 1 boss
- [ ] `npm run validate` + check green

### [ ] WP 3.3 Level 2: The Pale Grove (`feat/wp3.3-level-grove`)
- [ ] Level layout + grove theme
- [ ] Level mechanic / hazard
- [ ] Captive NPC → Damage shop
- [ ] Son 2 boss
- [ ] `npm run validate` + check green

### [ ] WP 3.4 Level 3: The Black Thicket (`feat/wp3.4-level-thicket`)
- [ ] Level layout + thicket theme
- [ ] Darkness / limited vision + thorns
- [ ] Captive NPC → Health shop
- [ ] Son 3 boss
- [ ] `npm run validate` + check green

## M4: Final Level, Haradhon

### [ ] WP 4.1 Haradhon's Keep and the ending (`feat/wp4.1-final-boss`)
- [ ] Castle level
- [ ] Multi-phase Haradhon boss
- [ ] Ending scene + credits
- [ ] `npm run check` green

## M5: Polish and Audio

### [ ] WP 5.1 Juice and sound (`feat/wp5.1-polish-audio`)
- [ ] Synth SFX (slash, hit, dodge, gold, boss)
- [ ] `M` mute (persisted)
- [ ] Hit-stop, screen shake, damage numbers
- [ ] Real art swapped in from `D:\placeholder` (if provided)
- [ ] `npm run check` green

## M6: AI Bonus (optional)

### [ ] WP 6.1 Reactive dialogue (`feat/wp6.1-ai-dialogue`)
- [ ] Boss/NPC taunts via `askLines` using run stats
- [ ] Authored fallback lines; verified with the gateway off
- [ ] `npm run check` green

## M7: Submission

### [ ] WP 7.1 README, check and video (`docs/wp7.1-submission`)
- [ ] README summary: levels, mechanics, controls, credits, offline AI behaviour
- [ ] `npm run check` exit 0
- [ ] Fresh-tab full playthrough (Hub → L1 → … → Haradhon)
- [ ] `U` unlock verified on Level Select
- [ ] Demo video recorded (2–5 minutes)

---

## Handoff log

Add newest entries at the top. One line per finished WP: what changed, anything unfinished, gotchas.

| Time | WP | Branch | Notes |
| :--- | :--- | :--- | :--- |
| T+0:00 | Planning | `dev` | PLAN.md and PROGRESS.md created. No code changes yet. |
