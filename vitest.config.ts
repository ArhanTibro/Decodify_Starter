import { fileURLToPath, URL } from 'node:url';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  test: {
    environment: 'node',
    // `forks` fails to start workers on newer Node releases (26+); threads works everywhere.
    pool: 'threads',
    include: ['tests/unit/**/*.test.ts'],
    reporters: ['default'],
  },
});
