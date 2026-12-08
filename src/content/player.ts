import { GAME } from '@/config/game';
import { Player } from '@/entities/Player';
import type { GameScene } from '@/scenes/GameScene';

/**
 * ┌──────────────────────────────────────────────────────────────────┐
 * │  YOUR CHARACTER LIVES HERE                                       │
 * └──────────────────────────────────────────────────────────────────┘
 *
 * The hero is the fire knight: src/assets/hero/hero.png, a strip of 28 frames
 * of 100×68 (frame size set in src/config/assets.ts), built from
 * entities/hero/Elementals_fire_knight_FREE_v1.1 by entities/hero/build_hero.py:
 *
 *   0-7 idle | 8-15 run | 16-18 jump (rising) | 19-21 fall | 22-27 hurt
 *
 * The art is 1x (the knight is ~44 px tall, matching the Hub art), and each
 * frame is centred on the knight's body so flipping left keeps him in place.
 * To change the art, edit and re-run build_hero.py, then update the arrays below.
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
  };
  runFrameRate: number;
  /** Frames per second for the other animations (defaults: idle 3, others 1). */
  frameRates?: { idle?: number; jump?: number; fall?: number; hurt?: number };
}

export const PLAYER_SPEC: PlayerSpec = {
  // TODO(workshop): change this to your own spritesheet key (challenge 4).
  texture: 'hero',
  // Torso and legs only; the sword and the head's top pixels stay outside.
  body: { width: 18, height: 40, offsetX: 41, offsetY: 28 },
  anims: {
    idle: [0, 1, 2, 3, 4, 5, 6, 7],
    run: [8, 9, 10, 11, 12, 13, 14, 15],
    jump: [16, 17, 18],
    fall: [19, 20, 21],
    hurt: [22, 23, 24, 25, 26, 27],
  },
  runFrameRate: 12,
  frameRates: { idle: 8, jump: 10, fall: 8, hurt: 14 },
};

/** Swap this for your own subclass to change how the hero moves. */
export function createPlayer(scene: GameScene, x: number, y: number): Player {
  // TODO(workshop): return your own Player subclass here (challenge 8).
  // (x, y) is the centre of the spawn tile. Place the sprite so the collision
  // box stands on that tile's floor; a tall hero would otherwise spawn inside
  // the ground.
  const frameHeight = scene.textures.getFrame(PLAYER_SPEC.texture, 0)?.height ?? GAME.TILE_SIZE;
  const feet = y + GAME.TILE_SIZE / 2;
  const top = feet - (PLAYER_SPEC.body.offsetY + PLAYER_SPEC.body.height);
  return new Player(scene, x, top + frameHeight / 2, PLAYER_SPEC);
}
