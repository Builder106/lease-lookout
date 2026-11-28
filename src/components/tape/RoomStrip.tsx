import Link from 'next/link';

import { ROOMS } from '@/lib/tape';

import { Tape } from './Tape';

/** The room tabs: strips of tape along the top. The current room's tape is pink. */
export function RoomStrip({ current }: { current?: string }) {
  return (
    <nav aria-label="Rooms" className="tape-rooms">
      <ul>
        {ROOMS.map((room) => (
          <li key={room.slug}>
            <Link
              href={room.href}
              className="tape-tab"
              aria-current={room.slug === current ? 'page' : undefined}
            >
              <Tape seed={room.slug}>{room.label}</Tape>
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
