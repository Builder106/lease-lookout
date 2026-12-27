'use client';

import { useState, type CSSProperties } from 'react';

import type { Flaw, Spot } from '@/lib/sample-room';

const place = (crop: 'wide' | 'tall', s: Spot, id: string) => ({
  [`--${crop}-left`]: `${s.left}%`,
  [`--${crop}-top`]: `${s.top}%`,
  [`--${crop}-width`]: `${s.width}%`,
  [`--${crop}-height`]: `${s.height}%`,
  [`--${crop}-inset`]: `${s.inset}% 8.5%`,
  [`--${crop}-tilt`]: `${s.tilt}deg`,
  [`--${crop}-light`]: `url('/room/${crop}-light-${id}.webp')`,
  [`--${crop}-dark`]: `url('/room/${crop}-dark-${id}.webp')`,
});

const TALL = '(max-width: 699px)';
const DARK = '(prefers-color-scheme: dark)';
const srcs = (name: string, small: number, full: number) =>
  `/room/${name}-small.webp ${small}w, /room/${name}.webp ${full}w`;

/**
 * The sample room, filling its parent, with a real button over each flaw. Pressing one
 * lays down that strip of tape: a cutting from a second photo of the same room, so its
 * light and shadow already match.
 */
export function TapePhoto({
  alt,
  flaws,
  pretaped,
}: {
  alt: string;
  flaws: Flaw[];
  /** A flaw that starts with tape on it, to show what the outlines are for. */
  pretaped: Flaw['id'];
}) {
  const [taped, setTaped] = useState<ReadonlySet<string>>(new Set([pretaped]));

  function toggle(id: string) {
    const next = new Set(taped);
    if (!next.delete(id)) next.add(id);
    setTaped(next);
  }

  const left = flaws.length - taped.size;
  return (
    <>
      <div className="room__shot">
        <picture>
          <source
            media={`${TALL} and ${DARK}`}
            srcSet={srcs('tall-dark', 780, 1161)}
            sizes="100vw"
          />
          <source media={TALL} srcSet={srcs('tall-light', 780, 1161)} sizes="100vw" />
          <source media={DARK} srcSet={srcs('wide-dark', 1600, 2592)} sizes="max(100vw, 160vh)" />
          <img
            src="/room/wide-light.webp"
            srcSet={srcs('wide-light', 1600, 2592)}
            sizes="max(100vw, 160vh)"
            alt={alt}
            width={2592}
            height={1458}
            fetchPriority="high"
          />
        </picture>
        {flaws.map((f) => (
          <button
            key={f.id}
            type="button"
            className="room__spot"
            style={
              { ...place('wide', f.wide, f.id), ...place('tall', f.tall, f.id) } as CSSProperties
            }
            aria-pressed={taped.has(f.id)}
            aria-label={`Tape the ${f.label}`}
            onClick={() => toggle(f.id)}
          />
        ))}
      </div>
      <p className="room__hint" aria-live="polite">
        {left > 0
          ? `This is a sample room. Tap the ${left === 1 ? 'last dashed outline' : 'dashed outlines'} to tape what else is wrong.`
          : 'That is the whole job. Now do the same in each room of your place.'}
      </p>
    </>
  );
}
