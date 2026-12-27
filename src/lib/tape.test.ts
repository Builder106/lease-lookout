import { describe, expect, it } from 'vitest';

import { TAPE_STRIPS, hashSeed, tapeAngle, tapeVariant } from './tape';

describe('tape', () => {
  it('gives a seed the same shape and tilt every time', () => {
    expect(tapeVariant('kitchen')).toBe(tapeVariant('kitchen'));
    expect(tapeAngle('kitchen')).toBe(tapeAngle('kitchen'));
    expect(hashSeed('a')).not.toBe(hashSeed('b'));
  });

  it('keeps the shape and the tilt in range', () => {
    for (const seed of [
      'lease',
      'kitchen',
      'bathroom',
      'bedroom',
      'living-room',
      'door',
      'x',
      '',
    ]) {
      expect(tapeVariant(seed)).toBeGreaterThanOrEqual(0);
      expect(tapeVariant(seed)).toBeLessThan(TAPE_STRIPS.length);
      expect(Math.abs(tapeAngle(seed))).toBeLessThanOrEqual(5);
      expect(Math.abs(tapeAngle(seed, 2))).toBeLessThanOrEqual(2);
    }
  });
});
