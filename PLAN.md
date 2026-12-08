# Decodify: The Curse of Haradhon (Execution Plan)

> Time budget: **2 hours** (reduced from 3). Features freeze at **T+1:45**. The last 15 minutes are for the README, `npm run check` and the demo video.
> Status of every item is tracked in [PROGRESS.md](PROGRESS.md). Read that file first before starting any work.
> **Working in parallel:** the team splits into four lanes (§6). Do Step 0 (§6.1) first, then stay inside your lane's files (§6.2).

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

Difficulty rises with every portal. Level details (layout, hazards and boss patterns) will be written per level when each work process starts. Level ids: `ghat`, `grove`, `thicket`, `keep`; the Hub is `hub`.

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
- Do not edit `docs/*.md`. `README.md` is edited only in WP B5 (to add the R6 summary).
- Every level and boss must be reachable via Level Select + `U` so judges can test them.

---

## 4. Placeholder asset strategy

Final images are dropped into the **`entities/` folder in the project root**, one subfolder per entity (`entities/hero/`, `entities/boss-son-1/`, …). Until then, every visual is a **generated placeholder** (canvas-drawn shapes). The `entities/` folder is a drop zone only and is **deleted in the final `dev` → `main` merge**.

- A single asset manifest, `src/config/assets.ts`, maps each texture key to a file in **`src/assets/`**. It is the source of truth for keys, paths and frame sizes.
- Files are discovered at build time (`import.meta.glob`): an existing file replaces the placeholder, and a missing file keeps the **generated placeholder**. There are no 404s and no console errors.
- To swap in real art: copy (or export) the image from `entities/<entity>/` to `src/assets/` under the manifest path, and set the frame size in the manifest if it differs.
- **Every gameplay lane codes against texture keys, never file paths.** Lane D swaps the art in behind those keys, so nobody waits for art.
- **Licenses:** before using a pack, read its licence file. The GandalfHardcore pack (hub art) forbids redistributing the raw files: ship only the composed images in `src/assets/`, and keep raw packs out of public commits.

Art that has arrived (Lane D integrates it):

| Drop folder | Contents | Goes to |
| :--- | :--- | :--- |
| `entities/backgrounds/All Background Images/` | GandalfHardcore pack | Hub done (`build_hub.py`); reuse for level backgrounds and tiles |
| `entities/hero/Elementals_fire_knight_FREE_v1.1/` | Fire knight sheets | `hero`, `hero-attack` |
| `entities/enemy/Monsters Creatures Fantasy 2/` | Bat, Mimic, Rat, Slime | Enemy roster (see Lane A, WP A2) |

Placeholder text (names, lines, shop descriptions) lives in `src/content/story.ts` so the writing can be replaced in one place.

---

## 5. Git workflow (parallel)

- `dev` is the integration branch and always stays green (`npm run check`).
- One branch per WP, cut from the **latest** `dev`: `feat/<lane><n>-<slug>`, e.g. `feat/a1-combat-core`. Use `fix/...` and `docs/...` as before.
- **Merge small and often.** Merge into `dev` as soon as a slice works and `npm run check` is green; do not sit on a branch for the whole session. Pull `dev` into your branch (`git pull origin dev`) before you merge and at every checkpoint (§6.4).
- **Stay inside your lane's files** (§6.2). If you must touch a file owned by another lane, keep the change tiny, say so in the PR/handoff, and tell the owner.
- **Shared files are append-only** (§6.3): add your lines in your own marked block; do not reformat or reorder others' code.
- After each WP: tick the boxes in `PROGRESS.md`, set the lane status, and add one line to the handoff log. Edit only your lane's section to avoid conflicts there too.
- `PLAN.md`, `PROGRESS.md` and the root `entities/` folder exist only on `dev` and feature branches. **Delete all three in the final `dev` → `main` merge.**

---

## 6. Parallel work plan

Four lanes run at the same time, one person each. With three people, Lane D's art work is shared out and its audio/AI work is cut first (§8).

| Lane | Focus | Covers | Challenges |
| :--- | :--- | :--- | :--- |
| **A — Combat** | Hero, weapons, dodge, HP, enemies, gold drops | old WP 1.1, 1.2 | C2, C5, C6, C8 |
| **B — Hub and economy** | Save v2, run/death rule, Title → Hub, rescue, shops | old WP 2.1, 2.2 (rest), 2.3 | C1, C6, C10 |
| **C — Levels and bosses** | Boss framework, the four levels, hazards, ending | old WP 3.1–3.4, 4.1 | C2, C3, C7, C9, C10 |
| **D — Art, audio and AI** | Swap in real art, level backgrounds/tiles, SFX, AI dialogue | old WP 5.1, 6.1 + art | C4, C7, C11, C12 |

### 6.0 Already built: the Hub (branch `feat/wp2.2-hub-level`)

Decisions made while building the Hub. They are part of the plan now; build on them rather than around them.

- **Layout.** The Hub is one 2880x540 (48:9) painted image, three 960x540 screens: **campsite** (spawn, light forest, mountains) → **three shops** (same building, roof sign shows the icon: winged boot = speed, crossed swords = damage, heart = health) → **four portals** (I open, showing a Drowned Ghat preview; II–IV broken like mirrors, tinted for grove / thicket / keep). Pixel positions live in `src/config/hub.ts`.
- **Shops start rundown.** `bg-hub` shows them boarded up. `bg-hub-shops-open` is a 960x540 copy of the shop screen with all three open (lit, awning, shelves, empty counter for the shopkeeper). Draw it at x=960 and crop it per shop to open shops one by one (B3).
- **Painted floor.** Themes can set `bgWorld: true`: the bg image is drawn in world space at native size and already shows the ground, so the level's solid tiles are collision only. Without the PNG the game falls back to the procedural background and normal tiles.
- **Portals are entered with F, not by touching.** The `portal` entity is an invisible trigger over the painted arch; standing in it shows a prompt, **F** travels to its `level`, `locked` portals show a "sealed" toast. Up/W stay jump. The same F (`input.consumeInteract()`) is the interact key for shops and NPCs.
- **A level needs a `goal` or a `portal`.** The Hub has no goal; the validator accepts portals as the way out.
- **Reaching the Hub.** Until B2 routes Title → Hub, the Hub is the 3rd card on Level Select and always unlocked. Portal I points at `1-1` until `ghat` exists (C2 switches it).
- **Art pipeline.** Hub art is rebuilt with `python3 entities/backgrounds/build_hub.py`; Lane D reuses its helpers for level backgrounds and portal previews.

### 6.1 Step 0: freeze the contracts (one person, ~10 minutes, before the lanes start)

Lanes only collide where they share names and data. Agree these once, commit them to `dev` as **WP 0.2** (`feat/wp0.2-contracts`), and everyone codes against them. Stub bodies are fine; the point is that the names, types and files exist.

1. **Merge the hub work first:** `feat/wp2.2-hub-level` → `dev` (hub art, `hub.json`, `Portal` entity with **F** to enter).
2. **Ids** in `src/types.ts`:
   - `ShopId = 'speed' | 'damage' | 'health'`
   - `WeaponId = 'sword' | 'dagger' | 'bow' | 'spear'`
   - `SkillId` (e.g. `'moveSpeed' | 'dodgeCharges' | 'damage' | 'maxHp' | ...`); the values and prices live in `src/config/shops.ts`
   - `SonId = 1 | 2 | 3`
   - Level ids: `hub`, `ghat`, `grove`, `thicket`, `keep`
3. **Save v2 shape** (`SaveData` in `SaveManager.ts`, implemented by Lane B):
   `{ version: 2, unlocked, best, bank: number, skills: Partial<Record<SkillId, number>>, rescued: ShopId[], freedSons: SonId[] }`
4. **Events** added to `GameEvents` in `src/types.ts`:
   `'player:hp' {hp, max}`, `'player:died' {levelId}`, `'gold:changed' {carried, bank}`, `'enemy:killed' {x, y, gold}`, `'npc:rescued' {shop}`, `'boss:defeated' {son}`, `'boss:hp' {hp, max, name}`.
5. **Damage contract** (`src/entities/Damageable.ts`):
   `interface Damageable { hp: number; maxHp: number; takeHit(damage: number, fromX: number): boolean }`.
   Enemies and bosses implement it and live in `groups.enemies`, so Lane A's hitboxes work on Lane C's bosses with no extra code.
6. **Hero stats** come from one function, `getHeroStats()` in `src/config/stats.ts`: base values in config + purchased skills from the save. Lane A reads it; Lane B fills it.
7. **Entity type strings** for level JSON, each registered by its owning lane:

   | Type | Owner | Extra fields |
   | :--- | :--- | :--- |
   | `portal` (done) | B | `level`, `name`, `locked` |
   | `enemy.<name>` (e.g. `enemy.bat`, `enemy.rat`, `enemy.slime`, `enemy.mimic`) | A | none |
   | `gold` | A | `amount` |
   | `npc.captive` | B | `shop: ShopId` |
   | `npc.shopkeeper` | B | `shop: ShopId` |
   | `boss.son` | C | `son: SonId` |
   | `boss.haradhon` | C | none |
   | `hazard.water` and other level hazards | C | per hazard |

8. **Registration split:** `src/content/index.ts` only imports `./combat`, `./hub` and `./world`; each lane registers its entities in its own file (`combat.ts` A, `hub.ts` B, `world.ts` C). This removes the main merge hotspot.
9. **Interact key is `F`** (`input.consumeInteract()`). Up/W stay jump.

### 6.2 File ownership

| Lane | Owns (create and edit freely) |
| :--- | :--- |
| A | `src/entities/Hero.ts`, `src/entities/Player.ts`, `src/entities/Enemy.ts`, `src/entities/enemies/*`, `src/entities/Gold.ts`, `src/config/weapons.ts`, `src/config/physics.ts`, `src/systems/combat/*`, `src/content/combat.ts`, `src/content/player.ts`, HUD HP/dodge widgets |
| B | `src/systems/SaveManager.ts`, `src/systems/GameState.ts`, `src/config/shops.ts`, `src/config/stats.ts`, `src/config/hub.ts`, `src/scenes/ShopScene.ts`, the Title/Level Select scenes, `src/entities/Portal.ts`, `src/entities/Captive.ts`, `src/entities/Shopkeeper.ts`, `src/content/hub.ts`, `src/levels/hub/*` |
| C | `src/entities/bosses/*`, `src/entities/hazards/*`, `src/levels/<level>/*`, `src/levels/worlds.ts`, `src/scenes/EndingScene.ts`, `src/content/world.ts`, `src/config/theme.ts` (level themes) |
| D | `src/assets/**`, `src/config/assets.ts`, `src/core/textures.ts`, `src/core/animations.ts`, `src/core/background.ts`, `src/audio/*`, `src/ai/*`, `entities/**` build scripts, `src/content/story.ts` (writing) |

### 6.3 Shared hotspots (append-only, small diffs)

| File | Rule |
| :--- | :--- |
| `src/types.ts` | Frozen in Step 0. Later additions: append only, at the bottom of the relevant type. |
| `src/scenes/GameScene.ts` | Each lane adds **one** hook call (e.g. `this.combat.update()`, `this.updatePortals()`) and puts the logic in its own file under `src/systems/`. No large edits here. |
| `src/scenes/HudScene.ts` | A adds HP/dodge, B adds gold/bank, C adds the boss bar: each in its own `create*()` method. |
| `src/content/index.ts` | Only imports; registrations go in the lane files (§6.1.8). |
| `PROGRESS.md` | Edit only your lane's section and append to the handoff log. |

### 6.4 Timeline and checkpoints

All lanes start right after Step 0. At each checkpoint everyone merges what is green into `dev`, pulls `dev`, and runs the game once together.

| Time | Checkpoint | What must work on `dev` |
| :--- | :--- | :--- |
| T+0:20 | Step 0 merged | Hub on `dev`; contracts compile; `npm run check` green |
| T+0:45 | **CP1** | A: hero attacks and dodges, enemies have HP. B: save v2 + death rule (back to Hub, 10% banked). C: boss base class + Level 1 layout. D: hero art in. |
| T+1:10 | **CP2** | Full loop: Hub → Portal I → Ghat → die → Hub. Rescue → shop opens → buy → effect. Son 1 beatable. Enemy art in. |
| T+1:35 | **CP3** | Levels 2–3 and Haradhon playable, portals II–IV and IV gating work, ending screen. SFX in. |
| T+1:45 | **Freeze** | Bug fixes only. |
| T+2:00 | Submit | Lane B: README + video (M7). Everyone: playtest. |

### 6.5 Lane work packages

Each WP is a branch. Order inside a lane matters; lanes do not wait for each other except where **Needs** says so (and then they use a stub until it lands).

#### Lane A: Combat

| WP | Branch | Scope | Needs |
| :--- | :--- | :--- | :--- |
| **A1** Hero combat and dodge | `feat/a1-combat-core` | `Hero` via `createPlayer`. **Done:** sequence combo Space → A → S → D (1_atk, 2_atk, 3_atk, sp_atk) with per-step hit areas in `PLAYER_SPEC.combo`; arrows move, W/Up jump. **To do:** dodge `K`/`Shift`, switch weapon `Q`/`E`, `src/config/weapons.ts` (damage, range, speed). Hitboxes hit any `Damageable` in `groups.enemies` (now: a hit defeats the enemy). Dodge cooldown, charges, i-frames. Player HP instead of one-hit lives, emits `player:hp`. HUD HP bar + dodge pips. Stats from `getHeroStats()`. | Step 0 |
| **A2** Enemies with HP | `feat/a2-enemies` | `Enemy` implements `Damageable`: HP, hurt flash, knockback, contact damage. Roster built for the art we have: **Bat** (flying, swoops; the water-wisp role), **Rat** (fast ground charger), **Slime** (slow, splits or hops), **Mimic** (ambush chest). Ranged "Shade Archer" only if time allows (no art). Unit tests for damage and combo logic. | A1 |
| **A3** Gold drops | `feat/a3-gold` | `gold` entity and drops on `enemy:killed`; adds to carried gold through Lane B's `gameState` API. | A2; B1 (stub `addGold` until then) |
| **A4** Bow + spear feel | `feat/a4-weapons` | Arrow projectile, spear reach, per-weapon tuning. Throwables if time allows. | A1 |

#### Lane B: Hub and economy

| WP | Branch | Scope | Needs |
| :--- | :--- | :--- | :--- |
| **B1** Save v2, run state, death rule | `feat/b1-run-economy` | Save v2 + migration from v1 (bank, skills, rescued, freedSons). `gameState`: carried gold, run equipment, `addGold()`. Death: lose equipment, **10%** of carried gold to the bank, return to the Hub. Unit tests (death rule, migration). `getHeroStats()` reads skills. | Step 0 |
| **B2** Title → Hub, portal gating | `feat/b2-hub-flow` | Title starts the Hub; Level Select stays with `U`. Portal targets: I → `ghat`, II → `grove`, III → `thicket`, IV → `keep`. A portal opens once the previous son is freed; IV opens when all three are freed. Opened portals show the next level's preview (ask Lane D for art; the "shattered" look stays for sealed ones). Fix the hub hint in `story.ts` (says UP; the key is F). | B1 |
| **B3** Rescue and shopkeepers | `feat/b3-rescue` | `npc.captive {shop}`: touch/F to free → `npc:rescued` → save. In the Hub, a rescued shop draws its slice of `bg-hub-shops-open` over the rundown one (crop per shop, positions in `src/config/hub.ts`) and spawns `npc.shopkeeper` behind the counter. | B1 |
| **B4** Shops | `feat/b4-shops` | `ShopScene` overlay opened with F at a shopkeeper. Speed, Damage and Health shops sell skills (permanent) and one weapon each (run equipment). Prices and effects in `src/config/shops.ts`. Pay from bank + carried gold. | B3; A1 for weapons |
| **B5** Submission | `docs/b5-submission` | README summary (levels, mechanics, controls, credits incl. art licences, offline AI behaviour), `npm run check`, fresh-tab playthrough, `U` verified, 2–5 min video. | Freeze |

#### Lane C: Levels and bosses

| WP | Branch | Scope | Needs |
| :--- | :--- | :--- | :--- |
| **C1** Boss framework | `feat/c1-boss-framework` | `Boss` base implementing `Damageable`: HP bar (`boss:hp`), phases, attack patterns as data, arena lock. Defeat → `boss:defeated {son}` → Lane B's save marks the son freed → story text → back to Hub. Test with a dummy level; hit it with the debug key until A1 lands. | Step 0 |
| **C2** Level 1: The Drowned Ghat | `feat/c2-level-ghat` | id `ghat`, theme `water`. Layout, water hazard (slow/drown), 1 `npc.captive {shop: 'speed'}`, Son 1 boss. Remove starter levels `1-1`/`1-2` once `ghat` works, and update `tests/e2e/smoke.spec.ts` to use `ghat`. | C1 |
| **C3** Level 2: The Pale Grove | `feat/c3-level-grove` | id `grove`, theme `grove`. New hazard/mechanic, captive → `damage`, Son 2. | C1 |
| **C4** Level 3: The Black Thicket | `feat/c4-level-thicket` | id `thicket`, theme `thicket`. Darkness/limited vision, thorns, captive → `health`, Son 3. | C1 |
| **C5** Haradhon's Keep and ending | `feat/c5-final-boss` | id `keep`, theme `castle`. Multi-phase Haradhon (son patterns + curse phase), `EndingScene` "The curse is broken", credits. | C1 |

C2–C5 are independent of each other once C1 is in; if Lane C gets a helper, split the levels between them.

#### Lane D: Art, audio and AI

| WP | Branch | Scope | Needs |
| :--- | :--- | :--- | :--- |
| **D1** Hero art | `feat/d1-hero-art` | Fire knight → `hero` / `hero-attack` sheets; update `PLAYER_SPEC` frames and the manifest. Fix the collision box if the frame size changes (tell Lane A). | none |
| **D2** Enemy art | `feat/d2-enemy-art` | Bat, Rat, Slime, Mimic sheets → manifest keys `enemy-bat` etc. | none (A2 uses the keys) |
| **D3** Level art | `feat/d3-level-art` | Backgrounds `bg-water`, `bg-grove`, `bg-thicket`, `bg-castle` and theme tiles from the GandalfHardcore pack (reuse `entities/backgrounds/build_hub.py` helpers). Previews for portals II–IV when they open (B2). | none |
| **D4** Sound | `feat/d4-audio` | Synthesized WebAudio SFX (slash, hit, dodge, gold, portal, boss roar) triggered from the §6.1 events, so no gameplay file changes are needed. `M` mute persisted. Music loop if time allows. | Step 0 events |
| **D5** Juice | `feat/d5-juice` | Hit-stop, screen shake, damage numbers, driven by events. | A1 |
| **D6** AI dialogue (optional) | `feat/d6-ai-dialogue` | Sons and Haradhon taunt from run stats via `askLines`, authored fallback lines, never awaited in the game loop; verified with the AI server off. | C1 |

---

## 7. Controls (target)

| Action | Keys |
| :--- | :--- |
| Move | Left / Right arrows |
| Jump | `W`, Up, `Z` |
| Attack | `Space` (1_atk) |
| Combo (in sequence, while the previous attack plays) | `Space` → `A` (2_atk) → `S` (3_atk) → `D` (sp_atk) |
| Dodge | `K` or `Shift` |
| Switch weapon | `Q` / `E` |
| Interact (portal, shop, NPC) | `F` (done for portals) |
| Pause | `Esc` / `P` |
| Mute | `M` |
| Unlock all (Level Select) | `U` |

---

## 8. Cut list (if behind schedule, drop in this order)

1. D6 AI dialogue
2. Throwables (A4)
3. Music loop (keep SFX)
4. Fourth weapon variety in combos (share combo patterns)
5. Boss phases beyond 2 (Sons get 1 phase, Haradhon gets 2)
6. Ranged enemy without art
