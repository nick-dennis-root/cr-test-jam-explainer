import { test } from 'node:test';
import assert from 'node:assert/strict';
import { matches } from '../filters.mjs';

const item = { states: ['IL'], plans: ['Monthly'], cases: ['Refund'] };
test('all selected filters must match the scenario', () => {
  assert.equal(matches(item, { state: 'IL', plan: 'Monthly', money: 'Refund' }), true);
  assert.equal(matches(item, { state: 'IL', plan: 'Full term', money: 'Refund' }), false);
});
test('an unspecified dimension is not guessed', () => {
  assert.equal(matches({ states: [], plans: [], cases: [] }, { state: 'IL', plan: '', money: '' }), false);
  assert.equal(matches(item, { state: '', plan: '', money: '' }), true);
});
