import spots from './sample-room-spots.json';

/** Where a strip of tape sits in the picture, in percent of its size. */
export type Spot = {
  left: number;
  top: number;
  width: number;
  height: number;
  /** Room above and below the strip inside this box, in percent. */
  inset: number;
  /** Degrees. */
  tilt: number;
};

export type Flaw = {
  id: keyof typeof spots;
  /** Full description, for screen readers. The tape itself carries a short note. */
  label: string;
  /** One position for the wide picture and one for the tall picture phones get. */
  wide: Spot;
  tall: Spot;
};

const LABELS: Record<Flaw['id'], string> = {
  scuff: 'scuff on the wall',
  outlet: 'outlet with no cover',
  stain: 'stain on the floor',
};

/** The sample room's flaws, placed where scripts/blender/room.py put the tape. */
export const SAMPLE_FLAWS: Flaw[] = (Object.keys(LABELS) as Flaw['id'][]).map((id) => ({
  id,
  label: LABELS[id],
  ...spots[id],
}));
