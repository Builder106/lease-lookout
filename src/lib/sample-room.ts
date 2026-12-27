import flaws from './tour-flaws.json';
import { ROOMS, type Room } from './tape';

export type Flaw = { id: string; label: string; note: string; x: number; y: number };

/** Short marker notes for the tape; the long labels stay for screen readers. */
const NOTES: Record<string, string> = {
  'parlor-scuff': 'scuff',
  'parlor-stain': 'stain',
  'parlor-outlet': 'no cover',
  'hall-scuff': 'scuff',
  'hall-dent': 'dent',
  'kitchen-chip': 'chipped edge',
  'kitchen-cabinet': 'door off its hinge',
  'bath-grout': 'cracked grout',
  'bath-ceiling': 'water stain',
  'bed-holes': 'nail holes',
  'bed-pull': 'no pull',
};

const COPY: Record<string, { title: string; body: string }> = {
  kitchen: {
    title: 'Open every cabinet before you fill it.',
    body: 'Shoot the counter edges, the stove, and under the sink. A chip you find today is one nobody can bill you for in May.',
  },
  bathroom: {
    title: 'Look up, then look at the grout.',
    body: 'Water stains on the ceiling and cracks around the tub are easy to miss and easy to blame on you later.',
  },
  bedroom: {
    title: 'Every hole in the wall has a story. Make it last year’s.',
    body: 'Nail holes, a drawer with no pull, a scuffed baseboard. Tape it, shoot it, move on.',
  },
  'living-room': {
    title: 'Tape every scuff before your boxes come in.',
    body: 'Pink tape on each stain, scratch and loose cover, then a dated photo. The whole room takes a few minutes.',
  },
  door: {
    title: 'The door is the last thing you check.',
    body: 'Dents in the frame and scuffs down the hall add up. Shoot them on the way in, and again on the way out.',
  },
};

export const TOUR_ROOMS = ROOMS.filter((r) => r.href.startsWith('/tour/'));

export function tourRoom(slug: string) {
  const room = TOUR_ROOMS.find((r) => r.slug === slug);
  if (!room) return undefined;
  const shot = (
    flaws as Record<
      string,
      Record<
        string,
        { id: string; label: string; x: number; y: number; visible: boolean; kind: string }[]
      >
    >
  )[room.shot];
  const pick = (crop: string): Flaw[] =>
    (shot?.[crop] ?? [])
      .filter((f) => f.visible && f.kind === 'flaw')
      .map((f) => ({ id: f.id, label: f.label, note: NOTES[f.id] ?? f.label, x: f.x, y: f.y }));
  const i = TOUR_ROOMS.indexOf(room);
  return {
    room,
    copy: COPY[room.slug],
    flaws: { portrait: pick('4x5'), landscape: pick('16x9') },
    next: TOUR_ROOMS[i + 1] as Room | undefined,
  };
}
