import type { CSSProperties, ReactNode } from 'react';

import { TAPE_STRIPS, tapeAngle, tapeVariant } from '@/lib/tape';

/**
 * A strip of pink tape with a marker note on it. The same seed always gives the
 * same torn shape and tilt, so a label never changes between visits.
 */
export function Tape({
  seed,
  children,
  className,
}: {
  seed: string;
  children: ReactNode;
  className?: string;
}) {
  const strip = TAPE_STRIPS[tapeVariant(seed)];
  return (
    <span
      className={`tape ${className ?? ''}`.trim()}
      style={{ '--tape-angle': `${tapeAngle(seed)}deg` } as CSSProperties}
    >
      <svg
        className="tape__strip"
        viewBox={`0 0 ${strip.w} ${strip.h}`}
        preserveAspectRatio="none"
        aria-hidden="true"
        focusable="false"
      >
        <path d={strip.d} />
      </svg>
      <span className="tape__note">{children}</span>
    </span>
  );
}
