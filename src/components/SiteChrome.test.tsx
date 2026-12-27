import { describe, expect, it, vi } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import React from 'react';
import { Landing, SiteHeader, SiteFooter } from './Landing';

vi.mock('next/navigation', () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

vi.mock('motion/react', () => {
  const FakeMotion = ({
    children,
    className,
    style,
  }: {
    children?: React.ReactNode;
    className?: string;
    style?: React.CSSProperties;
    [key: string]: unknown;
  }) => (
    <div className={className} style={style}>
      {children}
    </div>
  );
  return {
    motion: {
      div: FakeMotion,
      p: FakeMotion,
      img: FakeMotion,
    },
    AnimatePresence: ({ children }: { children?: React.ReactNode }) => <>{children}</>,
    animate: vi.fn(),
    useAnimate: () => [{ current: null }, vi.fn()],
    useMotionValue: (val: unknown) => ({
      get: () => val,
      set: vi.fn(),
    }),
    useMotionValueEvent: vi.fn(),
    useReducedMotion: () => false,
    useTransform: (fn: unknown) => ({
      get: typeof fn === 'function' ? fn : () => fn,
    }),
  };
});

describe('Landing page components', () => {
  it('renders SiteHeader with navigation and brand links', () => {
    const html = renderToStaticMarkup(<SiteHeader />);
    expect(html).toContain('LeaseLookout home');
    expect(html).toContain('href="/walkthrough"');
    expect(html).toContain('How it works');
    expect(html).toContain('Lease checks');
    expect(html).toContain('Privacy');
    expect(html).toContain('Sign in');
    expect(html).toContain('Start a record');
  });

  it('renders SiteFooter with copyright and links', () => {
    const html = renderToStaticMarkup(<SiteFooter />);
    expect(html).toContain('does not provide legal advice');
    expect(html).toContain('Privacy policy');
    expect(html).toContain('Connecticut statutes');
    expect(html).toContain('Source code');
    expect(html).toContain('Lease scanner access');
  });

  it('renders complete Landing page sections', () => {
    const html = renderToStaticMarkup(<Landing />);
    expect(html).toContain('Before you unpack, make a record.');
    expect(html).toContain('Start the move-in walkthrough');
    expect(html).toContain('Your lease and your photos should tell the same story.');
    expect(html).toContain('You only get one look at an empty apartment.');
    expect(html).toContain('Read the part that affects you.');
    expect(html).toContain('Your record is yours.');
    expect(html).toContain('Start before the boxes show up.');
  });
});
