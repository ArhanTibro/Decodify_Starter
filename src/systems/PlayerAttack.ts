import Phaser from 'phaser';
import { DEPTH } from '@/config/game';
import { Enemy } from '@/entities/Enemy';
import { run } from '@/systems/RunState';
import type { GameScene } from '@/scenes/GameScene';

/**
 * Placeholder melee swing (J or X) so enemies and bosses can be fought.
 * The hero's real moveset (weapons, combos, dodge) replaces this; keep the
 * contract: call `enemy.hit(run.damage, player.x)` for each enemy struck.
 */
export class PlayerAttack {
  private nextAt = 0;
  private queued = false;

  constructor(private scene: GameScene) {
    const queue = () => (this.queued = true);
    scene.input.keyboard?.on('keydown-J', queue);
    scene.input.keyboard?.on('keydown-X', queue);
  }

  update(time: number): void {
    if (!this.queued) return;
    this.queued = false;
    const player = this.scene.player;
    if (player.dead || time < this.nextAt) return;
    this.nextAt = time + 320;

    const dir = player.direction;
    const reach = 46;
    const x = player.x + dir * (reach / 2 + 6);
    const y = player.y;

    const slash = this.scene.add
      .image(x, y, 'slash')
      .setFlipX(dir < 0)
      .setDepth(DEPTH.effects)
      .setAlpha(0.9);
    this.scene.tweens.add({ targets: slash, alpha: 0, scale: 1.25, duration: 160, onComplete: () => slash.destroy() });

    const bodies = this.scene.physics.overlapRect(x - reach / 2, y - 26, reach, 52, true, false);
    for (const body of bodies) {
      const target = (body as Phaser.Physics.Arcade.Body).gameObject;
      if (target instanceof Enemy) this.scene.strikeEnemy(target);
    }
  }
}
