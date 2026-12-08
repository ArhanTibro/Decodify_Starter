import Phaser from 'phaser';
import { DEPTH } from '@/config/game';

/**
 * Base class for anything the player can stomp.
 *
 * Subclasses implement `tick(time, delta)` and get physics, death handling and
 * a squashed "defeated" animation for free.
 *
 * Adding a new enemy is three small steps — see docs/CHALLENGES.md, challenge 2.
 */
export abstract class Enemy extends Phaser.Physics.Arcade.Sprite {
  declare body: Phaser.Physics.Arcade.Body;

  alive = true;
  points = 100;
  /** How fast the enemy patrols, px/s. */
  speed = 60;
  /** Hit points. Attacks and stomps subtract the hero's damage. */
  hp = 1;
  /** Damage dealt to the hero on contact. */
  contactDamage = 1;
  /** Coins dropped on death. */
  drop = 2;
  private hitUntil = 0;

  constructor(scene: Phaser.Scene, x: number, y: number, texture: string, frame = 0) {
    super(scene, x, y, texture, frame);
    scene.add.existing(this);
    scene.physics.add.existing(this);
    this.setDepth(DEPTH.enemies);
    this.body.setCollideWorldBounds(false);
  }

  override preUpdate(time: number, delta: number): void {
    super.preUpdate(time, delta);
    if (this.alive) this.tick(time, delta);
  }

  protected abstract tick(time: number, delta: number): void;

  /**
   * Take a hit. Returns true when this hit killed the enemy.
   * A short grace window stops one swing from hitting twice.
   */
  hit(damage: number, fromX: number): boolean {
    if (!this.alive || this.scene.time.now < this.hitUntil) return false;
    this.hitUntil = this.scene.time.now + 220;
    this.hp -= damage;
    if (this.hp <= 0) {
      this.kill();
      return true;
    }
    this.setTintFill(0xffffff);
    this.scene.time.delayedCall(80, () => this.active && this.clearTint());
    this.onHurt(fromX);
    return false;
  }

  /** Knockback on a non-fatal hit. Override for heavy enemies. */
  protected onHurt(fromX: number): void {
    const away = this.x < fromX ? -1 : 1;
    this.body.setVelocity(away * 160, -140);
  }

  /** Stomped: flatten, fade, then remove. */
  kill(): void {
    if (!this.alive) return;
    this.alive = false;
    this.body.checkCollision.none = true;
    this.body.setVelocity(0, 0);
    this.body.setAllowGravity(false);
    this.scene.tweens.add({
      targets: this,
      scaleY: 0.15,
      alpha: 0,
      y: this.y + 10,
      duration: 160,
      onComplete: () => this.destroy(),
    });
  }
}
