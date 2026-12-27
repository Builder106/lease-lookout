'use client';

import { useState } from 'react';

import type { Flaw } from '@/lib/sample-room';

import { Tape } from './Tape';

/**
 * A room photo with its flaws. Tap an outline and a strip of tape slaps on beside the
 * flaw. Every outline is a real button, so it works by keyboard too.
 */
export function TapePhoto({
  src,
  alt,
  flaws,
  pretaped,
}: {
  /** Path of the picture without its theme and extension. */
  src: string;
  alt: string;
  flaws: Flaw[];
  /** A flaw that starts with tape on it, to show what the outlines are for. */
  pretaped: string;
}) {
  const [taped, setTaped] = useState<ReadonlySet<string>>(new Set([pretaped]));
  const [touched, setTouched] = useState(false);

  function toggle(id: string) {
    const next = new Set(taped);
    if (!next.delete(id)) next.add(id);
    setTaped(next);
    setTouched(true);
  }

  const left = flaws.length - taped.size;
  return (
    <figure className="tape-photo">
      <div className="tape-photo__frame">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcSet={`${src}-dark.jpg`} />
          <img src={`${src}-light.jpg`} alt={alt} width={1080} height={1350} fetchPriority="high" />
        </picture>
        {flaws.map((f) => {
          const on = taped.has(f.id);
          return (
            <button
              key={f.id}
              type="button"
              className="tape-spot"
              data-edge={f.edge}
              style={{ left: `${f.x * 100}%`, top: `${f.top * 100}%` }}
              aria-pressed={on}
              aria-label={`Tape the ${f.label}`}
              onClick={() => toggle(f.id)}
            >
              <Tape seed={f.id} className={on && touched ? 'tape--slap' : undefined}>
                {f.note}
              </Tape>
            </button>
          );
        })}
      </div>
      <figcaption aria-live="polite">
        {left > 0
          ? `Sample room. Tap the ${left === 1 ? 'last outline' : 'outlines'} to tape what else is wrong.`
          : 'That is the whole job. Now do the same in each room of your place.'}
      </figcaption>
    </figure>
  );
}
