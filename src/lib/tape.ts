/** A stable tilt for each strip of tape. */

/** FNV-1a, so a label gets the same tilt on every visit. */
export function hashSeed(seed: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < seed.length; i++) {
    h ^= seed.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

/** Tilt in degrees, within plus or minus `max`, in steps of half a degree. */
export function tapeAngle(seed: string, max = 5): number {
  const steps = max * 4 + 1;
  return ((hashSeed(`${seed}:angle`) % steps) - max * 2) / 2;
}
