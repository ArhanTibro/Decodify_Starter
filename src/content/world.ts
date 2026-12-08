import { registerEntity } from '@/core/Registry';
import type { AbilityId } from '@/config/run';
import { Boss, type BossId } from '@/entities/bosses/Boss';
import { Captive } from '@/entities/Captive';
import { Bat, Mimic, Rat, Slime } from '@/entities/enemies/Creatures';
import { Gem } from '@/entities/Gem';

/** Level content: creatures, bosses, captives and gems. */

registerEntity('enemy.slime', (scene, spec) => new Slime(scene, spec.x, spec.y));
registerEntity('enemy.rat', (scene, spec) => new Rat(scene, spec.x, spec.y));
registerEntity('enemy.bat', (scene, spec) => new Bat(scene, spec.x, spec.y));
registerEntity('enemy.mimic', (scene, spec) => new Mimic(scene, spec.x, spec.y));

registerEntity('gem', (scene, spec) => new Gem(scene, spec.x, spec.y));

for (const id of ['son1', 'son2', 'son3', 'haradhon'] as BossId[]) {
  registerEntity(`boss.${id}`, (scene, spec) => new Boss(scene, spec.x, spec.y, id));
}

// `{ "type": "captive", "shop": "speed" | "damage" | "health" }`
registerEntity('captive', (scene, spec) => {
  const shop = (['speed', 'damage', 'health'] as AbilityId[]).includes(spec.shop as AbilityId)
    ? (spec.shop as AbilityId)
    : 'speed';
  const captive = new Captive(scene, spec.x, spec.y, shop);
  scene.captives.push(captive);
  return captive;
});
