import Link from 'next/link';
import type { ButtonHTMLAttributes, ReactNode } from 'react';

type Look = 'pink' | 'plain';

const cls = (look: Look, className?: string) =>
  `tape-btn tape-btn--${look} ${className ?? ''}`.trim();

/** A link that looks like a button. Pressing it moves the button into its own shadow. */
export function TapeLink({
  href,
  look = 'pink',
  className,
  children,
}: {
  href: string;
  look?: Look;
  className?: string;
  children: ReactNode;
}) {
  return (
    <Link href={href} className={cls(look, className)}>
      {children}
    </Link>
  );
}

export function TapeButton({
  look = 'pink',
  className,
  type = 'button',
  ...rest
}: { look?: Look } & ButtonHTMLAttributes<HTMLButtonElement>) {
  return <button type={type} className={cls(look, className)} {...rest} />;
}
