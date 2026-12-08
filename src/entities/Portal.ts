import Phaser from 'phaser';
import { DEPTH, GAME } from '@/config/game';
import { addPortalPeek } from '@/core/portalPeek';
import type { LevelDef } from '@/types';
import type { GameScene } from '@/scenes/GameScene';

export interface PortalOptions {
  /** Level id to travel to. */
  level: string;
  /** Destination name shown in the prompt. */
  name: string;
  /** A sealed portal shows a message instead of travelling. */
  locked: boolean;
  /**
   * Level to show in the mirror (open portals whose art still shows broken
   * glass). Omit when the art already paints the peek, or the portal is sealed.
   */
  peek?: LevelDef;
  /** Centre x of the painted arch, if it differs from the trigger's. */
  artX?: number;
}

/** Trigger size: roughly the opening of the painted arch. */
const WIDTH = 64;
const HEIGHT = 150;

/**
 * A portal you enter with the interact key (F). The arch itself is painted
 * into the Hub background, so this is an invisible trigger plus a prompt (and,
 * for an opened broken mirror, a sneak peek of its level; see core/portalPeek).
 * GameScene checks the overlap and handles travel (see `updatePortals`).
 */
export class Portal extends Phaser.GameObjects.Zone {
  declare body: Phaser.Physics.Arcade.StaticBody;

  readonly options: PortalOptions;
  private prompt: Phaser.GameObjects.Text;

  constructor(scene: GameScene, x: number, y: number, options: PortalOptions) {
    // `y` is the centre of the tile the portal stands in; its floor is 16 px below.
    const floor = y + GAME.TILE_SIZE / 2;
    super(scene, x, floor - HEIGHT / 2, WIDTH, HEIGHT);
    this.options = options;

    scene.add.existing(this);
    scene.physics.add.existing(this, true);
    scene.groups.portals.add(this);

    const text = options.locked
      ? `${options.name}\nThe mirror is shattered`
      : `${options.name}\nPress F to enter`;
    this.prompt = scene.add
      .text(x, floor - 200, text, {
        fontFamily: GAME.FONT,
        fontSize: '13px',
        color: options.locked ? '#c9c2d6' : '#e8fbff',
        align: 'center',
        backgroundColor: '#0d1117cc',
        padding: { x: 8, y: 5 },
      })
      .setOrigin(0.5, 1)
      .setDepth(DEPTH.effects)
      .setVisible(false);

    // An open portal glows (the painted arches II-IV show broken mirrors).
    let glow: Phaser.GameObjects.Ellipse | undefined;
    if (!options.locked) {
      glow = scene.add
        .ellipse(x, floor - 86, 84, 150, 0x7fe0ff, options.peek ? 0.18 : 0.35)
        .setDepth(DEPTH.items)
        .setBlendMode(Phaser.BlendModes.ADD);
      scene.tweens.add({ targets: glow, alpha: 0.12, duration: 900, yoyo: true, repeat: -1 });
    }

    // Sneak peek of the level, covering the broken mirror once it opens.
    const peek = options.peek
      ? addPortalPeek(scene, options.artX ?? x, floor, options.peek)
      : undefined;

    this.once('destroy', () => {
      this.prompt.destroy();
      glow?.destroy();
      peek?.destroy();
    });
  }

  setHighlighted(on: boolean): void {
    this.prompt.setVisible(on);
  }
}
