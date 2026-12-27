import { describe, expect, it } from 'vitest';

import { hashSeed, tapeAngle } from './tape';

describe('tape', () => {
  it('gives a seed the same tilt every time', () => {
    expect(tapeAngle('kitchen')).toBe(tapeAngle('kitchen'));
    expect(hashSeed('a')).not.toBe(hashSeed('b'));
  });

  it('keeps the tilt in range', () => {
    for (const seed of ['lease', 'kitchen', 'bathroom', 'bedroom', 'door', 'x', '']) {
      expect(Math.abs(tapeAngle(seed))).toBeLessThanOrEqual(5);
      expect(Math.abs(tapeAngle(seed, 2))).toBeLessThanOrEqual(2);
    }
  });
});
