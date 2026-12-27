import Link from 'next/link';

import { Wordmark } from '@/components/BrandMark';
import { InviteForm } from '@/components/InviteForm';

const NAV = [
  { href: '/walkthrough', label: 'Move-in walkthrough' },
  { href: '/privacy', label: 'Privacy' },
];

const SOURCE_URL = 'https://github.com/Builder106/lease-lookout';

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b-2 border-border bg-background/95">
      <div className="mx-auto flex min-h-16 w-full max-w-6xl flex-wrap items-center justify-between gap-3 px-5 py-2 sm:px-8">
        <Link href="/" aria-label="LeaseLookout home" className="inline-flex min-h-11 items-center">
          <Wordmark />
        </Link>
        <nav aria-label="Main navigation" className="hidden md:block">
          <ul className="flex flex-wrap items-center gap-6 text-sm text-muted-foreground">
            {NAV.map((item) => (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className="inline-flex min-h-11 items-center underline-offset-4 hover:text-foreground hover:underline focus-visible:outline-2 focus-visible:outline-offset-4"
                >
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <div className="flex items-center gap-4">
          <Link
            href="/login"
            className="inline-flex min-h-11 items-center text-sm text-muted-foreground underline-offset-4 hover:text-foreground hover:underline"
          >
            Sign in
          </Link>
          <Link
            href="/walkthrough"
            className="landing-button landing-button-dark hidden sm:inline-flex"
          >
            Start a record
          </Link>
        </div>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="border-t-2 border-border bg-card">
      <div className="mx-auto max-w-6xl px-5 py-14 sm:px-8">
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <Wordmark />
            <p className="mt-3 max-w-[17rem] text-sm leading-relaxed text-muted-foreground">
              Keep a record of the apartment you moved into and the lease you signed.
            </p>
          </div>
          <FooterCol
            title="Product"
            links={[
              { href: '/walkthrough', label: 'Move-in walkthrough' },
              { href: '/login', label: 'Sign in' },
            ]}
          />
          <FooterCol
            title="Legal"
            links={[
              { href: '/privacy', label: 'Privacy policy' },
              {
                href: 'https://www.cga.ct.gov/current/pub/chap_830.htm',
                label: 'Connecticut statutes',
              },
              { href: SOURCE_URL, label: 'Source code' },
            ]}
          />
          <div>
            <h3 className="font-bold">Lease scanner access</h3>
            <p className="mt-3 text-sm text-muted-foreground">Invite-only while in beta.</p>
            <div className="mt-3">
              <InviteForm />
            </div>
          </div>
        </div>

        <div className="mt-12 border-t-2 border-border pt-6">
          <p className="max-w-3xl text-xs leading-relaxed text-muted-foreground">
            LeaseLookout is not a law firm and does not provide legal advice. For a specific
            situation, contact a tenant-rights attorney or legal-aid clinic. Connecticut lease
            checks only, for now.
          </p>
          <p className="mt-4 font-mono text-xs text-muted-foreground">
            © {new Date().getFullYear()} LeaseLookout
          </p>
        </div>
      </div>
    </footer>
  );
}

function FooterCol({ title, links }: { title: string; links: { href: string; label: string }[] }) {
  return (
    <div>
      <h3 className="font-bold">{title}</h3>
      <ul className="mt-3 space-y-2 text-sm">
        {links.map((link) => {
          const isExternal = link.href.startsWith('http');
          const className =
            'inline-flex min-h-8 items-center text-muted-foreground underline-offset-4 hover:text-foreground hover:underline';
          return (
            <li key={link.href + link.label}>
              {isExternal ? (
                <a href={link.href} target="_blank" rel="noreferrer noopener" className={className}>
                  {link.label}
                </a>
              ) : (
                <Link href={link.href} className={className}>
                  {link.label}
                </Link>
              )}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
