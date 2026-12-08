# Decodify: The Curse of Haradhon (Execution Plan)

> Time budget: **2 hours** (reduced from 3). Features freeze at **T+1:45**. The last 15 minutes are for the README, `npm run check` and the demo video.
> Status of every item is tracked in [PROGRESS.md](PROGRESS.md). Read that file first before starting any work.

---

## 1. Story

Haradhon had ten sons. A **black curse** fell on his family: seven sons have already died because of it. Demons have now possessed the bodies of the **three surviving sons**, and the root of the curse has taken **Haradhon himself**.

The hero travels out from the village (the **Hub**) through four portals, defeats each possessed son and frees him from the demon, then faces Haradhon in the castle to break the curse for good.

| Portal | Level | Setting | Boss |
| :--- | :--- | :--- | :--- |
| 1 | **The Drowned Ghat** | Water: river banks, rising water, slippery planks | Eldest son (possessed) |
| 2 | **The Pale Grove** | Light forest: sunlit trees, open canopies | Middle son (possessed) |
| 3 | **The Black Thicket** | Deep forest: dark, thorns, limited sight | Youngest son (possessed) |
| 4 | **Haradhon's Keep** | Castle: final, unlocked after the three sons are freed | **Haradhon** (curse core) |

Difficulty rises with every portal. Level details (layout, hazards and boss patterns) will be written per level when each work process starts.

---

## 2. Game pillars

1. **2D roguelike platformer.** Each run starts at the Hub and goes through a portal. Dying sends you back to the Hub.
2. **Hub and shops.** The Hub starts with **no shops**. Rescuing NPCs inside levels unlocks shops in the Hub permanently.
   - Shop 1: **Speed** (move speed and dodge upgrades)
   - Shop 2: **Damage** (attack power, weapons)
   - Shop 3: **Health** (max HP, healing)
   - Each shop also sells **different weapons**.
3. **Combat.** There are four weapons: **Sword, Dagger, Bow and Arrow, Spear**, plus throwables if time allows. Each weapon has a **fixed combo chain** and a **timed dodge** with upgradeable cooldown, charges and i-frames.
4. **Roguelike death rule.**
   - Lost on death: all **equipment** (weapons and throwables picked up or bought for the run).
   - Kept: **skills** (permanent upgrades bought in shops) and **unlocked shops / rescued NPCs**.
   - Money: **10%** of the gold carried goes to the **bank**, and the rest is lost.
5. **Offline-safe AI bonus (optional).** NPC and boss dialogue can react to the run, with authored lines used as the fallback.

> The design is expected to change. Mechanic numbers (prices, cooldowns, HP) are placeholders and live in config files so they can be tuned quickly.

---

## 3. Hard constraints (from the hackathon rules)

- The game name stays **Decodify** on the title screen, in `index.html`, the `README.md` heading and `package.json`.
- The **`U` unlock-all** shortcut on Level Select must keep working.
- `npm run check` must pass at every milestone (validate, typecheck, test and build).
- No API keys in `src/`. Never commit `.env.local`.
- The game must boot and finish with the AI server **off**.
- Do not edit `docs/*.md`. `README.md` is edited only in M7 (to add the R6 summary).
- Every level and boss must be reachable via Level Select + `U` so judges can test them.

---

## 4. Placeholder asset strategy

Final images are dropped into the **`entities/` folder in the project root**, one subfolder per entity (`entities/hero/`, `entities/boss-son-1/`, …). Until then, every visual is a **generated placeholder** (canvas-drawn shapes). The `entities/` folder is a drop zone only and is **deleted in the final `dev` → `main` merge**.

- A single asset manifest, `src/config/assets.ts`, maps each texture key to a file in **`src/assets/<entity>/`**.
- Files are discovered at build time (`import.meta.glob`): an existing file replaces the placeholder, and a missing file keeps the **generated placeholder**. There are no 404s and no console errors.
- To swap in real art: copy the image from `entities/<entity>/` to `src/assets/<entity>/` under the manifest name, and adjust the frame size in the manifest if it differs.

Expected files (sizes follow `docs/ASSETS.md`; this list grows as work continues; the source of truth is `src/config/assets.ts`):

| Key | File (in `src/assets/`) | Size |
| :--- | :--- | :--- |
| `hero` | `hero/hero.png` | 256×32 strip (idle, run×4, jump, fall, hurt) |
| `hero-attack` | `hero/hero-attack.png` | strip, per-weapon swing frames |
| `npc-captive-*` | `npc/captive-1.png` … | 32×32 |
| `shopkeeper-*` | `npc/shop-speed.png`, `shop-damage.png`, `shop-health.png` | 32×32 |
| `portal` | `world/portal.png` | 48×96 |
| `enemy-*` | `enemy/<name>.png` | 2-frame strips, 64×32 |
| `boss-son-1..3` | `boss/son-1.png` … | 64×64 (2-frame strip 128×64) |
| `boss-haradhon` | `boss/haradhon.png` | 96×96 |
| `weapon-*` | `items/sword.png`, `dagger.png`, `bow.png`, `spear.png`, `arrow.png` | 32×32 |
| `tiles-*` | `tiles/<theme>-solid.png` | 32×32 |
| `bg-*` | `bg/<level>.png` | 960×540 |

Placeholder text (names, lines, shop descriptions) lives in `src/content/story.ts` so the writing can be replaced in one place.

---

## 5. Git workflow

- `dev` is the integration branch and always stays green (`npm run check`).
- Create **one branch per work process (WP)** from the latest `dev`, then merge back into `dev` when the WP is done.
- **Branch naming:** `feat/wp<milestone>.<n>-<short-slug>`, for example `feat/wp1.1-combat-core`. Use `fix/...` for fixes and `docs/...` for documentation-only changes.
- After each WP, update the checklist and the handoff log in `PROGRESS.md`.
- `PLAN.md`, `PROGRESS.md` and the root `entities/` folder exist only on `dev` and feature branches. **Delete all three in the final `dev` → `main` merge.**

---

## 6. Milestones and work processes

The order follows `docs/CHALLENGES.md` priority: core challenges **1–6** first (NPCs, enemies, levels, hero, tuning, pickups), then **7–11** (themes, movement, identity, cast, audio), then **12** (AI). Each WP lists the challenges it covers.

### M0: Foundation (T+0:00 → T+0:10)

| WP | Branch | Scope | Challenges |
| :--- | :--- | :--- | :--- |
| **0.1** Foundation and placeholders | `feat/wp0.1_foundation` | Asset manifest with generated-placeholder fallback (`src/config/assets.ts`, Preload wiring). `src/content/story.ts` for names and lines. Four new themes (`water`, `grove`, `thicket`, `castle`) in `types.ts` + `theme.ts`. Title screen subtitle "The Curse of Haradhon" with the Decodify name unchanged. Art drop zone `entities/` + `src/assets/`. Vitest pool fix for newer Node. | C4 (asset path), C7 |

**Done when:** the game boots with the new themes selectable, missing image files do not break anything, and `npm run check` is green.

### M1: Combat Core (T+0:10 → T+0:35)

| WP | Branch | Scope | Challenges |
| :--- | :--- | :--- | :--- |
| **1.1** Hero combat and dodge | `feat/wp1.1-combat-core` | `Player` subclass `Hero` (via `createPlayer`). Attack key (`J`/`X`), dodge key (`K`/`Shift`). Weapon data table `src/config/weapons.ts` (Sword, Dagger, Bow, Spear: damage, range, speed, combo chain). Hitbox system. Fixed combo chain (time-window based). Dodge with cooldown, charges and i-frames, all read from config. Player HP (replacing one-hit lives inside a level). HUD HP bar and dodge charges. | C5, C8 |
| **1.2** Enemies with HP | `feat/wp1.2-enemies` | `Enemy` gains HP, hurt flash, knockback and damage on contact. 2–3 original enemies with distinct behaviour (e.g. *Jal-Bhoot* water wisp that rises from water, *Thorn Crawler* that charges, *Shade Archer* that shoots). Gold drops instead of plain coins. Unit tests for the damage and combo logic. | C2, C6 |

**Done when:** you can kill enemies with every weapon, the combo chain works, dodge i-frames prevent damage, and the tests pass.

### M2: Hub and Roguelike Loop (T+0:35 → T+1:00)

| WP | Branch | Scope | Challenges |
| :--- | :--- | :--- | :--- |
| **2.1** Run state and economy | `feat/wp2.1-run-economy` | Extend `SaveManager` (version 2 with migration): bank gold, permanent skills, rescued NPCs, unlocked shops, freed sons. `GameState` run data: carried gold and equipment. Death rule: lose equipment, **10%** of gold goes to the bank, return to the Hub. Unit tests for the death rule and migration. | C6 |
| **2.2** Hub, portals and NPC rescue | `feat/wp2.2-hub-portals` | `hub.json` level. `Portal` entity (locked/unlocked states; portal 4 opens only after the three sons are freed). `npc.captive` rescue entity in levels, which unlocks its shop. Shopkeeper NPCs appear in the Hub only once unlocked. Title → Hub flow. Level Select stays, with `U` working. | C1, C3, C10 |
| **2.3** Shops | `feat/wp2.3-shops` | `ShopScene` overlay. Speed, Damage and Health shops each sell skills (permanent) and weapons (run equipment). Prices and effects in `src/config/shops.ts`. Pay from bank + carried gold. | C6, C10 |

**Done when:** a full loop works: Hub → portal → die → back at the Hub with 10% banked and skills kept, rescue an NPC → its shop appears → buy an upgrade → it takes effect.

### M3: Levels 1–3 and the Son Bosses (T+1:00 → T+1:30)

| WP | Branch | Scope | Challenges |
| :--- | :--- | :--- | :--- |
| **3.1** Boss framework | `feat/wp3.1-boss-framework` | `Boss` base class: HP bar, phases, attack patterns as data, arena lock, defeat → "son freed" save flag + cutscene text. | C2, C10 |
| **3.2** Level 1: The Drowned Ghat | `feat/wp3.2-level-water` | Water theme, water hazard (slow/drown zone), 1 captive NPC (unlocks the Speed shop), Son 1 boss. | C3, C7 |
| **3.3** Level 2: The Pale Grove | `feat/wp3.3-level-grove` | Light forest, new hazard/mechanic, captive NPC (unlocks the Damage shop), Son 2 boss. | C3, C7 |
| **3.4** Level 3: The Black Thicket | `feat/wp3.4-level-thicket` | Deep forest (darkness / limited vision), thorns, captive NPC (unlocks the Health shop), Son 3 boss. | C3, C7 |

**Done when:** all three levels are playable start to boss, each boss can be beaten, and `npm run validate` passes.

### M4: Final Level, Haradhon (T+1:30 → T+1:40)

| WP | Branch | Scope | Challenges |
| :--- | :--- | :--- | :--- |
| **4.1** Haradhon's Keep and the ending | `feat/wp4.1-final-boss` | Castle level, multi-phase Haradhon boss (reuses patterns from the sons plus a curse phase), ending scene "The curse is broken", credits. | C3, C9, C10 |

### M5: Polish and Audio (T+1:40 → T+1:45, then feature freeze)

| WP | Branch | Scope | Challenges |
| :--- | :--- | :--- | :--- |
| **5.1** Juice and sound | `feat/wp5.1-polish-audio` | Synthesized WebAudio SFX (slash, hit, dodge, gold, boss roar) with no files needed, music loop if time allows, `M` mute persisted. Hit-stop, screen shake, damage numbers. Swap in real art from `entities/` if it has arrived. | C4, C11 |

### M6: AI Bonus (optional; only if M0–M5 are green by T+1:40)

| WP | Branch | Scope | Challenges |
| :--- | :--- | :--- | :--- |
| **6.1** Reactive dialogue | `feat/wp6.1-ai-dialogue` | Possessed sons and Haradhon taunt based on run stats (deaths, gold, weapon) via `askLines`, with authored lines as the fallback. Never awaited in the game loop. | C12 |

### M7: Submission (T+1:45 → T+2:00)

| WP | Branch | Scope |
| :--- | :--- | :--- |
| **7.1** README, check and video | `docs/wp7.1-submission` | README summary (levels, mechanics, controls, credits, offline AI behaviour), `npm run check` green, full playthrough in a fresh tab, `U` shortcut verified, record the 2–5 minute video. |

---

## 7. Controls (target)

| Action | Keys |
| :--- | :--- |
| Move | `A`/`D`, Left/Right |
| Jump | `Space`, `W`, `Z`, Up |
| Attack (combo) | `J` or `X` |
| Dodge | `K` or `Shift` |
| Switch weapon | `Q` / `E` |
| Interact (portal, shop, NPC) | Up / `W` near the target, or `F` |
| Pause | `Esc` / `P` |
| Mute | `M` |
| Unlock all (Level Select) | `U` |

---

## 8. Cut list (if behind schedule, drop in this order)

1. M6 AI dialogue
2. Throwables
3. Music loop (keep SFX)
4. Fourth weapon variety in combos (share combo patterns)
5. Boss phases beyond 2 (Sons get 1 phase, Haradhon gets 2)
