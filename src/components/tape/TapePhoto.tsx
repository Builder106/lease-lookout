'use client';

import { useState } from 'react';

import type { Flaw } from '@/lib/tour';

import { Tape } from './Tape';

/**
 * A room photo with its flaws. Tap a flaw and a strip of tape slaps on beside it.
 * Every flaw is a real button, so it works by keyboard too.
 */
export function TapePhoto({ shot, alt, flaws }: { shot: string; alt: string; flaws: Flaw[] }) {
  const [taped, setTaped] = useState<Set<string>>(new Set());
  const toggle = (id: string) =>
    setTaped((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  return (
    <figure className="tape-photo">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcSet={`/tour/${shot}-4x5-dark.jpg`} />
        <img src={`/tour/${shot}-4x5-light.jpg`} alt={alt} width={1080} height={1350} />
      </picture>
      {flaws.map((f) => (
        <button
          key={f.id}
          type="button"
          className="tape-photo__spot"
          style={{ left: `${f.x * 100}%`, top: `${f.y * 100}%` }}
          aria-pressed={taped.has(f.id)}
          aria-label={`${taped.has(f.id) ? 'Remove tape from' : 'Tape'} the ${f.label}`}
          onClick={() => toggle(f.id)}
        >
          {taped.has(f.id) ? (
            <Tape seed={f.id} className="tape--slap">
              {f.note}
            </Tape>
          ) : null}
        </button>
      ))}
      <figcaption>
        {taped.size} of {flaws.length} taped. Sample apartment, rendered.
      </figcaption>
    </figure>
  );
}
