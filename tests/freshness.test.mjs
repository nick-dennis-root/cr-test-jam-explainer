import { test } from 'node:test';
import assert from 'node:assert/strict';
import { loadSnapshot } from '../filters.mjs';

test('a refresh reads the current snapshot rather than the browser cache', async () => {
  const original = globalThis.fetch;
  globalThis.fetch = async (_url, options) => ({ok: true, json: async () => ({asOf: options?.cache === 'no-store' ? 'current' : 'stale'})});
  try { assert.equal((await loadSnapshot()).asOf, 'current'); }
  finally { globalThis.fetch = original; }
});
