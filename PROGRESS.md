# Progress Tracker

> Read this first. It shows where work stopped and how the pieces fit, so the next person can continue.
> PLAN.md has been removed; this file is the single source of status. Delete `PROGRESS.md` and the root `entities/` folder before merging to `main`.

**Time budget:** 2 hours (feature freeze T+1:45)
**Integration branch:** `dev`
**Art drop zone:** `entities/<entity>/` (raw packs). Game art lives in `src/assets/<entity>/`.
**Licence note:** the GandalfHardcore pack forbids redistributing raw files. Keep `entities/backgrounds/All Background Images/` out of the public repo; ship only the composed images in `src/assets/`.

Legend: `[ ]` not started · `[~]` in progress · `[x]` done

---

## Game loop (as built)

Title (ENTER) → **Hub** (village) → portal (F) → level → boss → cage opens → touch the villager → back to the Hub with a **power**, an open **shop**, and the **next portal** awake.

| Portal | Level id | Theme | Enemies | Boss (possessed) | Caged villager → shop | Power on clear |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| I | `ghat` The Drowned Ghat | water, burning-water pits | Slime, Rat | Eldest Son (giant slime, hop + slam) | Bhola → Speed stall (Trader 1) | Speed +1 |
| II | `grove` The Pale Grove | light forest, springs, spike pits | Rat, Bat | Middle Son (giant rat, telegraphed charge) | Kamini → Damage forge (Trader 2) | Damage +1 |
| III | `thicket` The Black Thicket | deep forest, darkness, thorns | Bat, Slime, Rat, Mimic | Youngest Son (giant bat, hover + dive) | Dadu → Health hut (Trader 3) | Max HP +3 levels (big) |
| IV | `keep` Haradhon's Keep | castle, spike pits | Mimic, Rat, Bat | Haradhon (giant mimic: hop/charge, summons bats < 50% HP) | none | Ending scene |

**Roguelike rules** (`src/systems/RunState.ts`, numbers in `src/config/run.ts`):
- HP hearts (base 5). Hazards and pits cost 1 HP and respawn you on the last safe ground.
- At 0 HP: back to the Hub, **all portals except I sealed**, **abilities back to level 1**, **shops closed**, gems lost, **10% of coins kept**.
- Shops: `[1]` normal boost +1 level for coins (8 × current level); `[2]` double boost +2 levels for 1 gem.
- Gems: one hidden per level and one dropped by each boss.
- The Hub heals you to full.

---

## Done

### [x] WP 0.1 Foundation (`feat/wp0.1_foundation`, merged)
Asset manifest with placeholder fallback, themes, `story.ts`, title text, `entities/` drop zone, vitest pool fix.

### [x] WP 2.2a Hub level and portals (`feat/wp2.2-hub-level`, merged)
Painted 2880×540 Hub (`src/config/hub.ts`, rebuilt by `entities/backgrounds/build_hub.py`), `portal` entity (F to enter), validator accepts portals.

### [x] Levels and gameplay loop (`feat/levels-gameplay-loop`)
- [x] `RunState`: abilities, coins, gems, cleared levels, HP, death reset, shop purchases (+ 5 unit tests)
- [x] Title → Hub directly; `L` on Title opens Level Select (`U` still unlocks all)
- [x] Portals II–IV open in order as levels are cleared; open portals glow
- [x] 4 enemy types from the Monsters pack: `enemy.slime`, `enemy.rat`, `enemy.bat`, `enemy.mimic` (HP, hurt flash, knockback, coin drops)
- [x] `Boss` (4 bosses, HP bar, intro lines, rage under 50% HP, possession aura) → `boss:defeated`
- [x] `captive` entity: Homeless 1–3 in a cage, freed when the boss dies, touch to rescue → level clear
- [x] Hub shops: rescued shop draws its open slice of `bg-hub-shops-open`, trader stands at the counter, F opens `ShopScene`
- [x] `gem` pickup; HUD shows hearts, coins, gems, SPD/DMG/HP levels, boss bar
- [x] New tile kinds `water` and `thorns` (hazards); thicket darkness (light circle around the hero)
- [x] 4 levels: `ghat`, `grove`, `thicket`, `keep`; starter `1-1`/`1-2` removed
- [x] `EndingScene` after Haradhon
- [x] `npm run check` green (31 tests); headless Edge run: title, hub, all levels, boss kill → rescue → hub (shop + portal II open), death reset, zero console errors

### [x] Hero art + combo (fire knight, merged from `dev`)
- [x] Fire knight sheet (`src/assets/hero/hero.png`, built by `entities/hero/build_hero.py`), idle/run/jump/fall/hurt/death + 4 attacks
- [x] `Hero` (`src/entities/Hero.ts`): Space 1_atk → A 2_atk → S 3_atk → D sp_atk (data in `PLAYER_SPEC.combo`); stun on hit; death animation
- [x] Controls: arrows move, W/↑/Z jump (A/S/D are combo keys now)

### [x] Music and SFX (merged from `dev`)
- [x] `src/core/audio.ts`: `playSfx`, `playMusic`, `M` mute (persisted); BGM hub / sons / final boss; SFX click, coin, teleport

### [x] Integration after the merge (`feat/levels-gameplay-loop`)
- [x] Combo hits go through `GameScene.strikeEnemy(enemy, power)`: enemy HP, damage ability, coin drops, bosses. Step power 1 / 1 / 1.25 / 2 (finisher)
- [x] Placeholder J/X attack (`PlayerAttack.ts`) removed
- [x] Roguelike death waits for the hero's death animation (`deathDurationMs`), then returns to the Hub
- [x] New: dash-dodge on **Shift / K** (170 ms dash, 320 ms i-frames, 650 ms cooldown, afterimages) in `Hero.ts`
- [x] SFX wired: `sfx-attack` on each combo step, `sfx-jump` on jump
- [x] Title and Ghat hint show the new controls
- [x] `npm run check` green (31 tests); headless Edge: combo damages a slime, dodge moves the hero, full loop + death reset, zero console errors

---

## Integration points (for further changes)

The game rules only depend on these contracts, so the actions branch can replace movement and attacks freely:

| Replace | File | Keep this contract |
| :--- | :--- | :--- |
| Hero attacks | `src/entities/Hero.ts` (`strike`) | For each enemy hit, call `scene.strikeEnemy(enemy, power)` (applies `run.damage × power`, drops coins, adds score). |
| Player taking damage | `GameScene.handleEnemy` → `damagePlayer(amount)` | Call `scene.damagePlayer(n)` for any hit; it handles HP, HUD and roguelike death. I-frames still come from `player.hurt()`. |
| Hero speed | `TUNING.maxRun` | Set per level to `base × run.speedMultiplier`; the hero must read `TUNING.maxRun`. |
| Enemy movement and attacks | `src/entities/enemies/Creatures.ts` (`tick()`) | Extend `Enemy`; keep `hp`, `contactDamage`, `drop`, `hit(damage, fromX)`; join `scene.groups.enemies`. |
| Boss patterns | `src/entities/bosses/Boss.ts` (`hop` / `charge` / `swoop` / `curse`) | Emit `boss:hp` on damage and `boss:defeated {id}` in `kill()`; ids `son1`, `son2`, `son3`, `haradhon`. |
| Dodge | `src/entities/Hero.ts` (`DODGE`) | Uses the run frames; swap in roll frames when they are packed. |

---

## Next / open

- [ ] Level backgrounds `bg-water`, `bg-grove`, `bg-thicket`, `bg-castle` (manifest keys exist; procedural fallback in use)
- [ ] Weapons (sword, dagger, bow, spear) sold in shops, if time allows
- [ ] Balance pass: enemy HP, boss HP, coin prices (`src/config/run.ts`, `src/entities/bosses/Boss.ts`)
- [ ] e2e smoke test still references the removed levels `1-1`/`1-2` (not part of `npm run check`)
- [ ] Touch controls: attack and dodge buttons
- [ ] Vitest can fail once at startup with "Cannot read properties of undefined (reading 'config')"; rerun `npm run check`
- [ ] README summary (levels, mechanics, controls incl. Space + A/S/D combo, Shift dodge, F interact, M mute, art credits: Craftpix Monsters/Homeless/Traders, GandalfHardcore), demo video

---

## Handoff log

Newest first.

| Time | WP | Branch | Notes |
| :--- | :--- | :--- | :--- |
| T+~1:20 | Merge + integration | `feat/levels-gameplay-loop` | Merged `dev` (fire knight hero + combo, music/SFX). Combo now deals HP damage via `strikeEnemy`; dodge added; roguelike death waits for the death animation; PlayerAttack removed. |
| T+~1:00 | Levels + gameplay loop | `feat/levels-gameplay-loop` | Full roguelike loop playable end to end. PLAN.md removed. Enemy/boss/hero behaviour isolated in `Creatures.ts`, `Boss.ts`, `PlayerAttack.ts` for the actions-branch merge. |
| T+0:35 | 2.2a Hub | `feat/wp2.2-hub-level` | Hub art, portals, F interact, `bgWorld` themes, shop/portal positions in `src/config/hub.ts`. |
| T+0:10 | 0.1 | `feat/wp0.1_foundation` | Asset manifest, themes, story text, entities drop zone, vitest pool fix. |
