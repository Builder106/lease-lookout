import { describe, expect, it, vi } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import React from 'react';
import { SiteFooter, SiteHeader } from './SiteChrome';

vi.mock('next/navigation', () => ({
  useRouter: () => ({ push: vi.fn() }),
}));

describe('Site header and footer', () => {
  it('renders SiteHeader with navigation and brand links', () => {
    const html = renderToStaticMarkup(<SiteHeader />);
    expect(html).toContain('LeaseLookout home');
    expect(html).toContain('href="/walkthrough"');
    expect(html).not.toContain('/#');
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
});
