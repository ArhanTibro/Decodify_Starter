import Phaser from 'phaser';
import { TUNING } from '@/config/physics';
import { comboAnimKey } from '@/core/animations';
import { Player } from '@/entities/Player';
import { playSfx } from '@/core/audio';
import { input } from '@/systems/InputManager';
import { approach } from '@/utils/math';
import type { ComboStep, PlayerSpec } from '@/content/player';
import type { Enemy } from '@/entities/Enemy';
import type { GameScene } from '@/scenes/GameScene';

type Phase = 'none' | 'swing' | 'recover';

/** Dash-dodge: Shift or K. Short burst with i-frames, then a cooldown. */
const DODGE = { speed: 560, durationMs: 170, invulnMs: 320, cooldownMs: 650 };

/**
 * The fire knight: the Player controller plus a sequence-based attack combo.
 *
 *   Space        → 1_atk
 *   then A       → 2_atk
 *   then S       → 3_atk
 *   then D       → sp_atk
 *
 * The next key counts while the current step is swinging (it is queued and
 * plays when the swing ends) or recovering (it plays at once). Any other key
 * is ignored; doing nothing lets the step recover back to idle. The steps,
 * frames, timings and hit areas are data in PLAYER_SPEC.combo.
 *
 * While attacking the hero slides to a stop and cannot jump or turn.
 */
export class Hero extends Player {
  private step = -1;
  private phase: Phase = 'none';
  private nextQueued = false;
  private hitsDone = new Set<number>();
  /** Enemies already damaged by the current step (one hit per enemy per step). */
  private struck = new Set<Enemy>();
  private dodgeQueued = false;
  private dodgeUntil = 0;
  private dodgeReadyAt = 0;
  private nextGhostAt = 0;

  /** Last hit area, in world px (for debugging and tests). */
  lastHitbox?: Phaser.Geom.Rectangle;

  constructor(scene: Phaser.Scene, x: number, y: number, spec: PlayerSpec) {
    super(scene, x, y, spec);
    this.on(Phaser.Animations.Events.ANIMATION_UPDATE, this.onAnimUpdate, this);
    this.on(Phaser.Animations.Events.ANIMATION_COMPLETE, this.onAnimComplete, this);
    const queueDodge = () => (this.dodgeQueued = true);
    scene.input.keyboard?.on('keydown-SHIFT', queueDodge);
    scene.input.keyboard?.on('keydown-K', queueDodge);
  }

  get dodging(): boolean {
    return this.scene.time.now < this.dodgeUntil;
  }

  get attacking(): boolean {
    return this.phase !== 'none';
  }

  /** Name of the attack being played (e.g. '2_atk'), or null. */
  get currentAttack(): string | null {
    return this.attacking ? (this.steps[this.step]?.name ?? null) : null;
  }

  private get steps(): ComboStep[] {
    return this.spec.combo ?? [];
  }

  override update(time: number, delta: number): void {
    if (this.dead) return;
    this.readCombo();

    if (this.updateDodge(time)) return;

    if (!this.attacking) {
      const wasGrounded = this.body.blocked.down;
      super.update(time, delta);
      if (wasGrounded && this.body.velocity.y < -TUNING.jumpVelocity * 0.8) playSfx(this.scene, 'sfx-jump', 0.4);
      return;
    }

    // Rooted while attacking: slide to a stop, swallow jump presses.
    const dt = Math.min(delta, 40) / 1000;
    input.consumeJump();
    const decel = this.body.blocked.down ? TUNING.runDecel : TUNING.airAccel;
    this.body.setVelocityX(approach(this.body.velocity.x, 0, decel * dt));
    this.setAlpha(this.isInvulnerable(time) ? 0.45 + 0.25 * Math.sin(time / 55) : 1);
  }

  override hurt(fromX: number, time: number): boolean {
    const hit = super.hurt(fromX, time);
    if (hit) this.endCombo();
    return hit;
  }

  override kill(): void {
    this.endCombo();
    super.kill();
  }

  /* ------------------------------------------------------------ dodge */

  /** Returns true while the dash owns the hero this frame. */
  private updateDodge(time: number): boolean {
    if (this.dodgeQueued) {
      this.dodgeQueued = false;
      if (time >= this.dodgeReadyAt && !this.isStunned(time)) {
        this.endCombo();
        this.dodgeUntil = time + DODGE.durationMs;
        this.dodgeReadyAt = time + DODGE.cooldownMs;
        this.invulnUntil = Math.max(this.invulnUntil, time + DODGE.invulnMs);
        this.body.setAllowGravity(false);
        this.body.setVelocity(this.direction * DODGE.speed, 0);
        this.play('player-run', true);
      }
    }
    if (time < this.dodgeUntil) {
      this.body.setVelocityX(this.direction * DODGE.speed);
      if (time >= this.nextGhostAt) {
        this.nextGhostAt = time + 35;
        const ghost = this.scene.add
          .image(this.x, this.y, this.texture.key, this.frame.name)
          .setFlipX(this.flipX)
          .setDepth(this.depth - 1)
          .setTint(0xff9a5a)
          .setAlpha(0.5);
        this.scene.tweens.add({ targets: ghost, alpha: 0, duration: 220, onComplete: () => ghost.destroy() });
      }
      return true;
    }
    if (!this.body.allowGravity) {
      this.body.setAllowGravity(true);
      this.body.setVelocityX(this.body.velocity.x * 0.4);
    }
    return false;
  }

  /* ------------------------------------------------------------ combo */

  private readCombo(): void {
    const key = input.consumeCombo();
    if (!key || this.isStunned(this.scene.time.now)) return;

    if (!this.attacking) {
      if (key === this.steps[0]?.key) this.startStep(0);
      return;
    }

    const next = this.steps[this.step + 1];
    if (!next || key !== next.key) return;
    if (this.phase === 'recover') this.startStep(this.step + 1);
    else this.nextQueued = true;
  }

  private startStep(index: number): void {
    this.step = index;
    this.phase = 'swing';
    this.nextQueued = false;
    this.hitsDone.clear();
    this.struck.clear();
    this.play(comboAnimKey(index, 'swing'));
    playSfx(this.scene, 'sfx-attack', 0.45);
  }

  private endCombo(): void {
    this.step = -1;
    this.phase = 'none';
    this.nextQueued = false;
  }

  private onAnimUpdate(
    anim: Phaser.Animations.Animation,
    frame: Phaser.Animations.AnimationFrame,
  ): void {
    if (this.phase !== 'swing' || anim.key !== comboAnimKey(this.step, 'swing')) return;
    const index = frame.index - 1;
    const step = this.steps[this.step];
    if (!step?.hitFrames.includes(index) || this.hitsDone.has(index)) return;
    this.hitsDone.add(index);
    this.strike(step);
  }

  private onAnimComplete(anim: Phaser.Animations.Animation): void {
    if (this.dead || this.phase === 'none') return;

    if (this.phase === 'swing' && anim.key === comboAnimKey(this.step, 'swing')) {
      if (this.nextQueued && this.step + 1 < this.steps.length) {
        this.startStep(this.step + 1);
      } else {
        this.phase = 'recover';
        this.play(comboAnimKey(this.step, 'recover'));
      }
      return;
    }

    if (this.phase === 'recover' && anim.key === comboAnimKey(this.step, 'recover')) {
      this.endCombo();
    }
  }

  /* -------------------------------------------------------------- hit */

  /**
   * Hit every enemy overlapping the step's hit area, each at most once per
   * step. Damage = the step's damage (1, 2, 3, 4 along the combo) × the run's
   * damage ability (see GameScene.strikeEnemy). A hit stuns the enemy.
   */
  private strike(step: ComboStep): void {
    const { reach, back, height } = step.hitbox;
    const facing = this.flipX ? -1 : 1;
    const cx = this.body.center.x;
    const left = facing > 0 ? cx - back : cx - reach;
    const area = new Phaser.Geom.Rectangle(left, this.body.bottom - height, reach + back, height);
    this.lastHitbox = area;

    const game = this.scene as GameScene;
    const groups = game.groups;
    if (!groups) return;
    for (const child of groups.enemies.getChildren()) {
      const enemy = child as Enemy;
      if (!enemy.alive || !enemy.body || this.struck.has(enemy)) continue;
      const b = enemy.body;
      const box = new Phaser.Geom.Rectangle(b.x, b.y, b.width, b.height);
      if (!Phaser.Geom.Intersects.RectangleToRectangle(area, box)) continue;
      // HP, run damage ability, coin drops and bosses are handled by the scene.
      this.struck.add(enemy);
      game.strikeEnemy(enemy, step.damage);
    }
  }
}
