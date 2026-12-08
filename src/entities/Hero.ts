import Phaser from 'phaser';
import { TUNING } from '@/config/physics';
import { comboAnimKey } from '@/core/animations';
import { Player } from '@/entities/Player';
import { gameState } from '@/systems/GameState';
import { input } from '@/systems/InputManager';
import { approach } from '@/utils/math';
import type { ComboStep, PlayerSpec } from '@/content/player';
import type { Enemy } from '@/entities/Enemy';
import type { GameScene } from '@/scenes/GameScene';

type Phase = 'none' | 'swing' | 'recover';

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

  /** Last hit area, in world px (for debugging and tests). */
  lastHitbox?: Phaser.Geom.Rectangle;

  constructor(scene: Phaser.Scene, x: number, y: number, spec: PlayerSpec) {
    super(scene, x, y, spec);
    this.on(Phaser.Animations.Events.ANIMATION_UPDATE, this.onAnimUpdate, this);
    this.on(Phaser.Animations.Events.ANIMATION_COMPLETE, this.onAnimComplete, this);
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

    if (!this.attacking) {
      super.update(time, delta);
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
    this.play(comboAnimKey(index, 'swing'));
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
   * Hit every enemy overlapping the step's hit area. Enemies have no HP yet,
   * so a hit defeats them (Lane A's Damageable work replaces this).
   */
  private strike(step: ComboStep): void {
    const { reach, back, height } = step.hitbox;
    const facing = this.flipX ? -1 : 1;
    const cx = this.body.center.x;
    const left = facing > 0 ? cx - back : cx - reach;
    const area = new Phaser.Geom.Rectangle(left, this.body.bottom - height, reach + back, height);
    this.lastHitbox = area;

    const groups = (this.scene as GameScene).groups;
    if (!groups) return;
    for (const child of groups.enemies.getChildren()) {
      const enemy = child as Enemy;
      if (!enemy.alive || !enemy.body) continue;
      const b = enemy.body;
      const box = new Phaser.Geom.Rectangle(b.x, b.y, b.width, b.height);
      if (!Phaser.Geom.Intersects.RectangleToRectangle(area, box)) continue;
      enemy.kill();
      gameState.addScore(enemy.points);
    }
  }
}
