/** The tape walk's shared pieces: torn tape shapes, a stable tilt per label, and the rooms. */

export const TAPE_STRIPS = [
  {
    w: 200,
    h: 42,
    d: 'M4 2 L196 4 L192 10 L198 16 L193 22 L199 28 L194 34 L197 40 L6 39 L9 33 L3 27 L8 21 L2 15 L7 9 Z',
  },
  {
    w: 160,
    h: 40,
    d: 'M6 3 L154 1 L151 7 L157 12 L152 17 L158 23 L153 29 L157 34 L152 39 L7 38 L10 33 L4 28 L9 22 L3 16 L8 11 L2 6 Z',
  },
  {
    w: 120,
    h: 38,
    d: 'M5 2 L116 3 L112 9 L118 15 L113 20 L117 26 L112 31 L116 36 L4 36 L8 30 L2 25 L7 19 L1 13 L6 8 Z',
  },
  {
    w: 90,
    h: 36,
    d: 'M4 2 L86 1 L83 7 L88 12 L84 18 L89 24 L84 30 L87 35 L5 34 L8 28 L2 23 L7 17 L2 11 L6 6 Z',
  },
  {
    w: 140,
    h: 40,
    d: 'M3 4 L138 2 L134 8 L139 13 L135 19 L139 25 L134 31 L138 37 L4 38 L2 32 L7 27 L1 21 L6 15 L2 9 Z',
  },
  {
    w: 180,
    h: 40,
    d: 'M7 1 L176 3 L173 8 L179 14 L174 20 L178 25 L173 31 L177 38 L5 39 L9 34 L4 29 L8 24 L2 18 L7 13 L3 7 Z',
  },
] as const;

/** FNV-1a, so a label gets the same tape and tilt on every visit. */
export function hashSeed(seed: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < seed.length; i++) {
    h ^= seed.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return h >>> 0;
}

export function tapeVariant(seed: string): number {
  return hashSeed(seed) % TAPE_STRIPS.length;
}

/** Tilt in degrees, within plus or minus `max`, in steps of half a degree. */
export function tapeAngle(seed: string, max = 5): number {
  const steps = max * 4 + 1;
  return ((hashSeed(`${seed}:angle`) % steps) - max * 2) / 2;
}

export type Room = {
  slug: string;
  label: string;
  href: string;
  /** The render this room uses, named as in scripts/blender/unit2.py. */
  shot: 'lease' | 'kitchen' | 'bathroom' | 'bedroom' | 'parlor' | 'hall';
};

/** In the order a visitor walks: the lease on the counter, then the rooms, then the door. */
export const ROOMS: readonly Room[] = [
  { slug: 'lease', label: 'Lease', href: '/lease', shot: 'lease' },
  { slug: 'kitchen', label: 'Kitchen', href: '/tour/kitchen', shot: 'kitchen' },
  { slug: 'bathroom', label: 'Bath', href: '/tour/bathroom', shot: 'bathroom' },
  { slug: 'bedroom', label: 'Bedroom', href: '/tour/bedroom', shot: 'bedroom' },
  { slug: 'living-room', label: 'Living room', href: '/tour/living-room', shot: 'parlor' },
  { slug: 'door', label: 'Door', href: '/tour/door', shot: 'hall' },
];
