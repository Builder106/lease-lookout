import type { Metadata } from 'next';
import { notFound } from 'next/navigation';

import { RoomStrip } from '@/components/tape/RoomStrip';
import { TapeLink } from '@/components/tape/TapeButton';
import { TapePhoto } from '@/components/tape/TapePhoto';
import { TOUR_ROOMS, tourRoom } from '@/lib/tour';

export function generateStaticParams() {
  return TOUR_ROOMS.map((r) => ({ room: r.slug }));
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ room: string }>;
}): Promise<Metadata> {
  const tour = tourRoom((await params).room);
  return tour ? { title: `${tour.room.label}: the tape walk`, description: tour.copy.body } : {};
}

export default async function TourRoom({ params }: { params: Promise<{ room: string }> }) {
  const tour = tourRoom((await params).room);
  if (!tour) notFound();
  const { room, copy, flaws, next } = tour;
  return (
    <main className="tape-tour">
      <RoomStrip current={room.slug} />
      <div className="tape-tour__body">
        <TapePhoto
          shot={room.shot}
          alt={`Sample ${room.label.toLowerCase()}, drawn in ink, with ${flaws.portrait.length} things to tape.`}
          flaws={flaws.portrait}
        />
        <div className="tape-tour__text">
          <h1 className="tape-display">{copy.title}</h1>
          <p>{copy.body}</p>
          <p className="tape-tour__actions">
            <TapeLink href="/walkthrough">Start your walk</TapeLink>
            {next ? (
              <TapeLink href={next.href} look="plain">
                Next: {next.label}
              </TapeLink>
            ) : null}
          </p>
          <p className="tape-tour__fine">Not a lawyer. Your photos stay on your phone.</p>
        </div>
      </div>
    </main>
  );
}
