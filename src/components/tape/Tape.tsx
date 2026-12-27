import type { CSSProperties, ReactNode } from 'react';

import { tapeAngle } from '@/lib/tape';

/** A strip of real pink tape with a word on it. The same seed always gives the same tilt. */
export function Tape({
  seed,
  children,
  className,
}: {
  seed: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <span
      className={`tape ${className ?? ''}`.trim()}
      style={{ '--tape-angle': `${tapeAngle(seed, 2)}deg` } as CSSProperties}
    >
      {children}
    </span>
  );
}
