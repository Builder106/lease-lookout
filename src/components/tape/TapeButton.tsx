import Link from 'next/link';
import type { ReactNode } from 'react';

/** The page's one action, written on a long strip of tape. */
export function TapeLink({
  href,
  className,
  children,
}: {
  href: string;
  className?: string;
  children: ReactNode;
}) {
  return (
    <Link href={href} className={`tape tape-link ${className ?? ''}`.trim()}>
      {children}
    </Link>
  );
}
