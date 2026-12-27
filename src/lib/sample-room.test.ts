import { describe, expect, it } from 'vitest';

import { SAMPLE_FLAWS } from './sample-room';

describe('sample room', () => {
  it('has three flaws, each with tape inside both pictures', () => {
    expect(SAMPLE_FLAWS.map((f) => f.id)).toEqual(['scuff', 'outlet', 'stain']);
    for (const { label, wide, tall } of SAMPLE_FLAWS) {
      expect(label.length).toBeGreaterThan(0);
      for (const s of [wide, tall]) {
        expect(s.left).toBeGreaterThan(0);
        expect(s.left + s.width).toBeLessThan(100);
        expect(s.top).toBeGreaterThan(0);
        expect(s.top + s.height).toBeLessThan(100);
      }
    }
  });
});
