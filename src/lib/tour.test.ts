import { describe, expect, it } from 'vitest';

import { TOUR_ROOMS, tourRoom } from './tour';

describe('tour', () => {
  it('has copy and at least one visible flaw for every room', () => {
    for (const r of TOUR_ROOMS) {
      const t = tourRoom(r.slug)!;
      expect(t.copy.title.length).toBeGreaterThan(0);
      expect(t.flaws.portrait.length).toBeGreaterThan(0);
      for (const f of t.flaws.portrait) {
        expect(f.x).toBeGreaterThanOrEqual(0);
        expect(f.x).toBeLessThanOrEqual(1);
        expect(f.note.length).toBeLessThan(24);
      }
    }
  });

  it('links each room to the next and ends at the door', () => {
    expect(tourRoom('kitchen')!.next?.slug).toBe('bathroom');
    expect(tourRoom('door')!.next).toBeUndefined();
    expect(tourRoom('lease')).toBeUndefined();
    expect(tourRoom('nope')).toBeUndefined();
  });
});
