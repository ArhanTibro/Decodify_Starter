import { expect, test, type Page } from '@playwright/test';

/**
 * End-to-end smoke tests.
 *
 * They prove the built game boots into the Hub, survives input, that beating a
 * boss and rescuing the villager returns to the Hub with the next portal open,
 * and that the U judge shortcut unlocks every level — all without a runtime error.
 *
 *   npx playwright install chromium
 *   npm run test:e2e
 */

function collectErrors(page: Page): string[] {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(`pageerror: ${error.message}`));
  page.on('console', (message) => {
    if (message.type() === 'error') errors.push(`console: ${message.text()}`);
  });
  return errors;
}

async function activeScenes(page: Page): Promise<string[]> {
  return page.evaluate(() => {
    const game = (window as { __DECODIFY__?: any }).__DECODIFY__;
    return (game?.scene.getScenes(true) ?? []).map((scene: any) => scene.scene.key as string);
  });
}

async function bootToTitle(page: Page): Promise<void> {
  await page.goto('/');
  await page.waitForFunction(() => {
    const game = (window as { __DECODIFY__?: { isBooted?: boolean } }).__DECODIFY__;
    return Boolean(game?.isBooted);
  });
  await page.waitForTimeout(700);
  await expect.poll(() => activeScenes(page)).toContain('Title');
}

async function levelId(page: Page): Promise<string | undefined> {
  return page.evaluate(
    () => (window as { __DECODIFY__?: any }).__DECODIFY__.scene.getScene('Game')?.levelDef?.id,
  );
}

test('boots into the Hub and survives movement and attack input', async ({ page }) => {
  const errors = collectErrors(page);
  await bootToTitle(page);
  await page.keyboard.press('Enter');
  await expect.poll(() => levelId(page)).toBe('hub');

  await page.keyboard.down('ArrowRight');
  await page.waitForTimeout(350);
  await page.keyboard.press('KeyW');
  await page.waitForTimeout(350);
  await page.keyboard.up('ArrowRight');
  await page.keyboard.press('Space');
  await page.keyboard.press('Shift');
  await page.waitForTimeout(400);

  expect(errors, errors.join('\n')).toEqual([]);
});

test('beating the Ghat boss and rescuing the villager opens the next portal', async ({ page }) => {
  const errors = collectErrors(page);
  await bootToTitle(page);
  await page.keyboard.press('Enter');
  await expect.poll(() => levelId(page)).toBe('hub');

  await page.evaluate(() =>
    (window as { __DECODIFY__?: any }).__DECODIFY__.scene
      .getScene('Game')
      .scene.start('Game', { levelId: 'ghat' }),
  );
  await expect.poll(() => levelId(page)).toBe('ghat');

  // Defeat the boss through the same path the hero's combo uses.
  await page.evaluate(() => {
    const scene = (window as { __DECODIFY__?: any }).__DECODIFY__.scene.getScene('Game');
    const boss = scene.groups.enemies.getChildren().find((enemy: any) => enemy.maxHp);
    boss.hit(boss.hp, scene.player.x);
  });
  await page.waitForTimeout(600);

  // Walk into the freed villager.
  await page.evaluate(() => {
    const scene = (window as { __DECODIFY__?: any }).__DECODIFY__.scene.getScene('Game');
    const captive = scene.captives[0];
    scene.player.body.reset(captive.trigger.x, captive.trigger.y);
  });

  await expect.poll(() => levelId(page), { timeout: 8000 }).toBe('hub');
  const portals = await page.evaluate(() =>
    (window as { __DECODIFY__?: any }).__DECODIFY__.scene
      .getScene('Game')
      .groups.portals.getChildren()
      .map((portal: any) => portal.options.locked),
  );
  expect(portals).toEqual([false, false, true, true]);
  expect(errors, errors.join('\n')).toEqual([]);
});

test('U on Level Select unlocks every level', async ({ page }) => {
  const errors = collectErrors(page);
  await bootToTitle(page);
  await page.keyboard.press('KeyL');
  await expect.poll(() => activeScenes(page)).toContain('LevelSelect');
  await page.keyboard.press('KeyU');
  await page.waitForTimeout(300);

  const unlocked = await page.evaluate(
    () => JSON.parse(localStorage.getItem('decodify.save.v1') ?? 'null')?.unlocked ?? [],
  );
  expect(unlocked).toEqual(expect.arrayContaining(['hub', 'ghat', 'grove', 'thicket', 'keep']));
  expect(errors, errors.join('\n')).toEqual([]);
});
