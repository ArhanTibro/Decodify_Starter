import { GAME } from '@/config/game';
import { Hero } from '@/entities/Hero';
import type { Player } from '@/entities/Player';
import type { GameScene } from '@/scenes/GameScene';
import type { ComboKey } from '@/systems/InputManager';

/**
 * ┌──────────────────────────────────────────────────────────────────┐
 * │  YOUR CHARACTER LIVES HERE                                       │
 * └──────────────────────────────────────────────────────────────────┘
 *
 * The hero is the fire knight: src/assets/hero/hero.png, a 16-column grid of
 * 216×108 frames (frame size set in src/config/assets.ts), packed from the
 * Elementals: Fire Knight pack:
 *
 *   0-7 idle | 8-15 run | 16-18 jump (rising) | 19-21 fall | 22-27 hurt
 *   28-38 1_atk | 39-50 2_atk | 51-60 3_atk | 61-78 sp_atk  (swing + recover)
 *   79-91 death
 *
 * The art is 1x (the knight is ~44 px tall, matching the Hub art), and each
 * frame is centred on the knight's body so flipping left keeps him in place.
 * To change the art, repack the sheet in the same grid, then update the arrays below.
 *
 * To change abilities, subclass Player and return it from `createPlayer`.
 * docs/EXTENDING.md walks through both.
 */
export interface PlayerSpec {
  texture: string;
  body: { width: number; height: number; offsetX: number; offsetY: number };
  anims: {
    idle: number[];
    run: number[];
    jump: number[];
    fall: number[];
    hurt: number[];
    /** Optional: played once when the hero dies, then the sprite fades. */
    death?: number[];
  };
  runFrameRate: number;
  /** Frames per second for the other animations (defaults: idle 3, others 1). */
  frameRates?: { idle?: number; jump?: number; fall?: number; hurt?: number; death?: number };
  /** Attack combo, in order. Used by the Hero (src/entities/Hero.ts). */
  combo?: ComboStep[];
}

/**
 * One step of the attack combo. The combo is sequence based: Space plays step
 * 1; pressing the next step's key while the current step is swinging or
 * recovering continues the combo. Any other key is ignored.
 */
export interface ComboStep {
  /** Key that triggers this step (the first step must be 'space'). */
  key: ComboKey;
  /** Name of the source animation in the art pack. */
  name: string;
  /** Sheet frames of the swing; the next step starts after these. */
  swing: number[];
  /** Sheet frames played back to idle when the combo stops here. */
  recover: number[];
  frameRate: number;
  /**
   * Damage of this step, multiplied by the run's damage ability. Linear along
   * the combo: Space 1, A 2, S 3, D 4. Each step damages an enemy at most once.
   */
  damage: number;
  /** Indices into `swing` where the hit can land (several = a wider window). */
  hitFrames: number[];
  /** Hit area in px, relative to the body centre and the feet, facing right. */
  hitbox: { reach: number; back: number; height: number };
}

export const PLAYER_SPEC: PlayerSpec = {
  // TODO(workshop): change this to your own spritesheet key (challenge 4).
  texture: 'hero',
  // Torso and legs only (the frame is centred on the body, feet on the bottom
  // row); the sword and the top of the head stay outside the box.
  body: { width: 18, height: 40, offsetX: 99, offsetY: 68 },
  anims: {
    idle: range(0, 7),
    run: range(8, 15),
    jump: range(16, 18),
    fall: range(19, 21),
    hurt: range(22, 27),
    death: range(79, 91),
  },
  runFrameRate: 12,
  frameRates: { idle: 8, jump: 10, fall: 8, hurt: 14, death: 12 },
  combo: [
    {
      key: 'space',
      name: '1_atk',
      damage: 1,
      swing: range(28, 34),
      recover: range(35, 38),
      frameRate: 16,
      hitFrames: [4],
      hitbox: { reach: 68, back: 10, height: 70 },
    },
    {
      key: 'a',
      name: '2_atk',
      damage: 2,
      swing: range(39, 49),
      recover: [50],
      frameRate: 16,
      hitFrames: [5],
      hitbox: { reach: 73, back: 61, height: 70 },
    },
    {
      key: 's',
      name: '3_atk',
      damage: 3,
      swing: range(51, 59),
      recover: [60],
      frameRate: 14,
      hitFrames: [6],
      hitbox: { reach: 104, back: 10, height: 80 },
    },
    {
      key: 'd',
      name: 'sp_atk',
      damage: 4,
      swing: range(61, 77),
      recover: [78],
      frameRate: 16,
      hitFrames: [4, 12],
      hitbox: { reach: 106, back: 10, height: 100 },
    },
  ],
};

/** Inclusive list of frame numbers. */
function range(first: number, last: number): number[] {
  return Array.from({ length: last - first + 1 }, (_, i) => first + i);
}

/** Swap this for your own subclass to change how the hero moves. */
export function createPlayer(scene: GameScene, x: number, y: number): Player {
  // (x, y) is the centre of the spawn tile. Place the sprite so the collision
  // box stands on that tile's floor; a tall hero would otherwise spawn inside
  // the ground.
  const frameHeight = scene.textures.getFrame(PLAYER_SPEC.texture, 0)?.height ?? GAME.TILE_SIZE;
  const feet = y + GAME.TILE_SIZE / 2;
  const top = feet - (PLAYER_SPEC.body.offsetY + PLAYER_SPEC.body.height);
  return new Hero(scene, x, top + frameHeight / 2, PLAYER_SPEC);
}
