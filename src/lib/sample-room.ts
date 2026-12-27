import flaws from './sample-room-flaws.json';

export type Flaw = {
  id: string;
  /** Full description, for screen readers. */
  label: string;
  /** What the renter writes on the tape. */
  note: string;
  /** Where the tape sits on the photo, 0 to 1. The bottom edge of the tape rests on `top`. */
  x: number;
  top: number;
  /** Set when the flaw is close to the right edge, so the tape grows to the left. */
  edge?: 'right';
};

/** `lift` clears the flaw itself: tape goes beside the damage, never over it. */
const TAPE: Record<string, { note: string; lift: number; edge?: 'right' }> = {
  'parlor-scuff': { note: 'scuff', lift: 0.015 },
  'parlor-stain': { note: 'stain', lift: 0.035 },
  'parlor-outlet': { note: 'no cover', lift: 0.03, edge: 'right' },
};

/** The living room's flaws, placed from the positions scripts/blender/unit2.py exports. */
export const SAMPLE_FLAWS: Flaw[] = flaws.map((f) => {
  const { note, lift, edge } = TAPE[f.id];
  return { id: f.id, label: f.label, note, x: f.x, top: f.y - lift, edge };
});
