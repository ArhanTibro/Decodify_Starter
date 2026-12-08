import Phaser from 'phaser';
import { GAME, SCENES } from '@/config/game';
import { resolveTheme } from '@/config/theme';
import { createBackground } from '@/core/background';
import { STORY } from '@/content/story';
import { run } from '@/systems/RunState';

/** Haradhon is free: the curse is broken. */
export class EndingScene extends Phaser.Scene {
  constructor() {
    super(SCENES.ENDING);
  }

  create(): void {
    createBackground(this, resolveTheme('hub'), GAME.WIDTH);
    this.add.rectangle(0, 0, GAME.WIDTH, GAME.HEIGHT, 0x000000, 0.55).setOrigin(0);
    const cx = GAME.WIDTH / 2;
    this.add
      .text(cx, 150, STORY.ending[0], {
        fontFamily: GAME.FONT,
        fontSize: '46px',
        fontStyle: 'bold',
        color: '#ffe9a8',
        stroke: '#1b0f14',
        strokeThickness: 8,
      })
      .setOrigin(0.5);
    this.add
      .text(cx, 230, [STORY.bosses.haradhon.freed, STORY.ending[1], '', `Deaths this journey: ${run.deaths}`].join('\n'), {
        fontFamily: GAME.FONT,
        fontSize: '18px',
        color: '#eaf3ff',
        align: 'center',
        wordWrap: { width: 720 },
      })
      .setOrigin(0.5, 0);
    this.add
      .text(cx, 460, 'Press ENTER to return to the title', { fontFamily: GAME.FONT, fontSize: '18px', color: '#ffd166' })
      .setOrigin(0.5);
    this.cameras.main.fadeIn(800);
    this.input.keyboard?.once('keydown-ENTER', () => {
      run.reset();
      this.scene.start(SCENES.TITLE);
    });
  }
}
