import { describe, expect, it } from 'vitest';

import { SAMPLE_FLAWS } from './sample-room';

describe('sample room', () => {
  it('has three flaws, each with a short note and tape inside the photo', () => {
    expect(SAMPLE_FLAWS.map((f) => f.note)).toEqual(['scuff', 'stain', 'no cover']);
    for (const f of SAMPLE_FLAWS) {
      expect(f.label.length).toBeGreaterThan(0);
      expect(f.x).toBeGreaterThan(0);
      expect(f.x).toBeLessThan(1);
      expect(f.top).toBeGreaterThan(0);
      expect(f.top).toBeLessThan(1);
    }
  });
});
