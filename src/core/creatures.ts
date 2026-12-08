import Phaser from 'phaser';

/**
 * Sprite specs for every creature/NPC strip (enemies, bosses, captives,
 * shopkeepers). Frames are horizontal strips; `body` is the hitbox inside one
 * frame at scale 1. If an art file is missing, a coloured placeholder strip
 * of the same size is generated so nothing breaks.
 */
export interface CreatureArt {
  key: string;
  file: string;
  frame: number;
  frames: number;
  fps: number;
  body: { w: number; h: number; x: number; y: number };
  /** Placeholder colour. */
  color: string;
}

export const CREATURES = {
  slime: { key: 'enemy-slime', file: 'enemy-slime/walk.png', frame: 156, frames: 6, fps: 8, body: { w: 34, h: 20, x: 61, y: 68 }, color: '#4cc25a' },
  rat: { key: 'enemy-rat', file: 'enemy-rat/run.png', frame: 70, frames: 8, fps: 14, body: { w: 34, h: 16, x: 18, y: 26 }, color: '#4a4f6a' },
  bat: { key: 'enemy-bat', file: 'enemy-bat/fly.png', frame: 87, frames: 11, fps: 14, body: { w: 30, h: 22, x: 29, y: 34 }, color: '#6a2a3a' },
  mimic: { key: 'enemy-mimic', file: 'enemy-mimic/walk.png', frame: 146, frames: 6, fps: 9, body: { w: 36, h: 24, x: 55, y: 58 }, color: '#8a5a4a' },
  captive1: { key: 'captive-1', file: 'npc-captive/captive-1.png', frame: 128, frames: 6, fps: 6, body: { w: 30, h: 66, x: 48, y: 62 }, color: '#4a6a3a' },
  captive2: { key: 'captive-2', file: 'npc-captive/captive-2.png', frame: 128, frames: 7, fps: 6, body: { w: 30, h: 66, x: 48, y: 62 }, color: '#5a4a6a' },
  captive3: { key: 'captive-3', file: 'npc-captive/captive-3.png', frame: 128, frames: 6, fps: 6, body: { w: 30, h: 66, x: 48, y: 62 }, color: '#6a5a3a' },
  trader1: { key: 'trader-1', file: 'npc-shop/trader-1.png', frame: 128, frames: 6, fps: 6, body: { w: 30, h: 70, x: 40, y: 58 }, color: '#3a3a6a' },
  trader2: { key: 'trader-2', file: 'npc-shop/trader-2.png', frame: 128, frames: 14, fps: 8, body: { w: 30, h: 70, x: 40, y: 58 }, color: '#6a3a3a' },
  trader3: { key: 'trader-3', file: 'npc-shop/trader-3.png', frame: 128, frames: 6, fps: 6, body: { w: 30, h: 70, x: 40, y: 58 }, color: '#3a6a5a' },
} satisfies Record<string, CreatureArt>;

export type CreatureId = keyof typeof CREATURES;

export function animKey(id: CreatureId): string {
  return `${CREATURES[id].key}-loop`;
}

/** Placeholders for missing strips + small generated textures (gem, water, thorns, cage). */
export function createCreaturePlaceholders(scene: Phaser.Scene): void {
  for (const art of Object.values(CREATURES) as CreatureArt[]) {
    if (scene.textures.exists(art.key)) continue;
    const tex = scene.textures.createCanvas(art.key, art.frame * art.frames, art.frame);
    if (!tex) continue;
    const ctx = tex.getContext();
    for (let i = 0; i < art.frames; i++) {
      ctx.fillStyle = art.color;
      const b = art.body;
      ctx.fillRect(i * art.frame + b.x, b.y - (i % 2), b.w, b.h);
    }
    tex.refresh();
    for (let i = 0; i < art.frames; i++) tex.add(i, 0, i * art.frame, 0, art.frame, art.frame);
  }

  canvas(scene, 'gem', 20, 20, (ctx) => {
    ctx.fillStyle = '#7ef2ff';
    ctx.beginPath();
    ctx.moveTo(10, 1);
    ctx.lineTo(19, 8);
    ctx.lineTo(10, 19);
    ctx.lineTo(1, 8);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#ffffffaa';
    ctx.fillRect(7, 5, 4, 3);
    ctx.strokeStyle = '#1b5a7a';
    ctx.stroke();
  });

  canvas(scene, 'water', 32, 32, (ctx) => {
    ctx.fillStyle = '#1f6fa8cc';
    ctx.fillRect(0, 6, 32, 26);
    ctx.fillStyle = '#7fd4f4';
    ctx.fillRect(0, 6, 32, 3);
    ctx.fillStyle = '#ffffff66';
    ctx.fillRect(6, 12, 8, 2);
    ctx.fillRect(20, 20, 7, 2);
  });

  canvas(scene, 'thorns', 32, 32, (ctx) => {
    ctx.fillStyle = '#2d4a24';
    ctx.fillRect(0, 22, 32, 10);
    ctx.fillStyle = '#7a3a5a';
    for (let x = 2; x < 32; x += 8) {
      ctx.beginPath();
      ctx.moveTo(x, 24);
      ctx.lineTo(x + 3, 8 + (x % 3) * 3);
      ctx.lineTo(x + 6, 24);
      ctx.fill();
    }
  });

  canvas(scene, 'slash', 48, 48, (ctx) => {
    ctx.strokeStyle = '#fff4c2';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(10, 24, 28, -1.1, 1.1);
    ctx.stroke();
  });
}

export function registerCreatureAnims(scene: Phaser.Scene): void {
  for (const id of Object.keys(CREATURES) as CreatureId[]) {
    const art = CREATURES[id] as CreatureArt;
    const key = animKey(id);
    if (scene.anims.exists(key) || !scene.textures.exists(art.key)) continue;
    scene.anims.create({
      key,
      frames: scene.anims.generateFrameNumbers(art.key, { start: 0, end: art.frames - 1 }),
      frameRate: art.fps,
      repeat: -1,
    });
  }
}

function canvas(
  scene: Phaser.Scene,
  key: string,
  w: number,
  h: number,
  draw: (ctx: CanvasRenderingContext2D) => void,
): void {
  if (scene.textures.exists(key)) return;
  const tex = scene.textures.createCanvas(key, w, h);
  if (!tex) return;
  draw(tex.getContext());
  tex.refresh();
}

/** Size a physics body to the art's hitbox at the sprite's current scale. */
export function fitBody(sprite: Phaser.Physics.Arcade.Sprite, id: CreatureId): void {
  const b = (CREATURES[id] as CreatureArt).body;
  const body = sprite.body as Phaser.Physics.Arcade.Body;
  // Arcade sizes are in unscaled frame pixels; Phaser applies the scale.
  body.setSize(b.w, b.h, false);
  body.setOffset(b.x, b.y);
}
