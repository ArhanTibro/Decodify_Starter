import { Coin } from '@/entities/Coin';
import type { GameScene } from '@/scenes/GameScene';

/** A rare gem. Spent in shops for a double (+2) ability boost. */
export class Gem extends Coin {
  readonly isGem = true;

  constructor(scene: GameScene, x: number, y: number) {
    super(scene, x, y);
    this.setTexture('gem');
    this.body.setSize(16, 16).setOffset(2, 2);
  }
}
