import { describe, expect, it } from 'vitest';
import { SaveManager, type StorageLike } from '@/systems/SaveManager';

function memoryStorage(): StorageLike & { dump: () => Map<string, string> } {
  const data = new Map<string, string>();
  return {
    getItem: (key) => data.get(key) ?? null,
    setItem: (key, value) => void data.set(key, value),
    removeItem: (key) => void data.delete(key),
    dump: () => data,
  };
}

describe('SaveManager', () => {
  it('starts with only the first level unlocked', () => {
    const save = new SaveManager(memoryStorage());
    expect(save.isUnlocked('ghat')).toBe(true);
    expect(save.isUnlocked('grove')).toBe(false);
  });

  it('persists unlocks across instances', () => {
    const storage = memoryStorage();
    const first = new SaveManager(storage);
    first.unlock('grove');

    const second = new SaveManager(storage);
    expect(second.isUnlocked('grove')).toBe(true);
  });

  it('keeps the best values, never the worst', () => {
    const save = new SaveManager(memoryStorage());
    save.recordBest('ghat', { coins: 10, score: 500 });
    save.recordBest('ghat', { coins: 4, score: 900 });

    expect(save.bestFor('ghat')).toEqual({ coins: 10, score: 900 });
  });

  it('resets to defaults', () => {
    const save = new SaveManager(memoryStorage());
    save.unlock('grove');
    save.recordBest('ghat', { coins: 5, score: 50 });
    save.reset();

    expect(save.isUnlocked('grove')).toBe(false);
    expect(save.bestFor('ghat')).toBeUndefined();
  });

  it('survives corrupt JSON', () => {
    const storage = memoryStorage();
    storage.setItem('decodify.save.v1', '{not json');
    const save = new SaveManager(storage);
    expect(save.isUnlocked('ghat')).toBe(true);
  });

  it('discards saves from an unknown version', () => {
    const storage = memoryStorage();
    storage.setItem('decodify.save.v1', JSON.stringify({ version: 99, unlocked: ['1-9'] }));
    const save = new SaveManager(storage);
    expect(save.isUnlocked('1-9')).toBe(false);
  });

  it('works with no storage at all (SSR / tests)', () => {
    const save = new SaveManager(null);
    expect(save.isUnlocked('ghat')).toBe(true);
    save.unlock('grove');
    expect(save.isUnlocked('grove')).toBe(true);
  });

  it('unlockAll unlocks every provided level id and persists', () => {
    const storage = memoryStorage();
    const first = new SaveManager(storage);
    first.unlockAll(['ghat', 'grove', 'thicket']);

    const second = new SaveManager(storage);
    expect(second.isUnlocked('ghat')).toBe(true);
    expect(second.isUnlocked('grove')).toBe(true);
    expect(second.isUnlocked('thicket')).toBe(true);
  });
});
