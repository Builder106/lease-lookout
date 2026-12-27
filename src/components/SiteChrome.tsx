import {
  ArrowRight,
  CalendarClock,
  Camera,
  FileSearch,
  Lock,
  NotebookPen,
  ReceiptText,
  type LucideIcon,
} from 'lucide-react';
import Image from 'next/image';
import Link from 'next/link';

import { Wordmark } from '@/components/BrandMark';
import { InviteForm } from '@/components/InviteForm';
import { SeverityPill } from '@/components/SeverityPill';
import type { Severity } from '@/lib/report-types';

const NAV = [
  { href: '/walkthrough', label: 'Move-in walkthrough' },
  { href: '/#how', label: 'How it works' },
  { href: '/#examples', label: 'Lease checks' },
  { href: '/#privacy', label: 'Privacy' },
];

const SOURCE_URL = 'https://github.com/Builder106/lease-lookout';

const STEPS: { Icon: LucideIcon; title: string; body: string }[] = [
  {
    Icon: Camera,
    title: 'Walk through the apartment',
    body: 'Take a photo of each room before your things cover it up.',
  },
  {
    Icon: NotebookPen,
    title: 'Add a note when a photo is not enough',
    body: 'Write down things like a loose handle, a stain, or a broken lock.',
  },
  {
    Icon: CalendarClock,
    title: 'Keep the dates',
    body: 'See the deposit-return date LeaseLookout tracks for your state.',
  },
  {
    Icon: ReceiptText,
    title: 'Check a deduction against your record',
    body: 'Paste a cleaned copy of the letter and compare its charges with the rooms you saved.',
  },
];

const EXAMPLES: { severity: Severity; title: string; quote: string; statute: string }[] = [
  {
    severity: 'illegal',
    title: 'Landlord exculpation and hold-harmless language',
    quote: '…hold the Landlord harmless and indemnify the Landlord against any and all claims…',
    statute: 'Conn. Gen. Stat. § 47a-4(a)(3)',
  },
  {
    severity: 'illegal',
    title: 'Security deposit over the legal limit',
    quote: "…a security deposit equal to three months' rent…",
    statute: 'Conn. Gen. Stat. § 47a-21(b)',
  },
  {
    severity: 'questionable',
    title: 'Late fee before the 9-day grace period',
    quote: '…a late fee of $50 shall apply if rent is not received by the 3rd of the month…',
    statute: 'Conn. Gen. Stat. § 47a-15a',
  },
];

const CHECKS = [
  ['Security deposits', 'Caps, interest, and the return window after move-out.'],
  ['Fees and charges', 'Early late fees and disguised non-refundable charges.'],
  ['Entry and privacy', 'Landlord entry without reasonable notice.'],
  ['Repairs', "Clauses that move the landlord's basic repair duties onto the tenant."],
];

export function Landing() {
  return (
    <div className="flex min-h-screen flex-col">
      <SiteHeader />
      <main className="flex-1">
        <Hero />
        <ProofChain />
        <HowItWorks />
        <LeaseChecks />
        <Privacy />
        <FinalCta />
      </main>
      <SiteFooter />
    </div>
  );
}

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

function Hero() {
  return (
    <section className="landing-hero border-b-2 border-border">
      <div className="mx-auto grid min-h-[calc(100dvh-4rem)] max-w-6xl items-center gap-10 px-5 py-14 sm:px-8 lg:grid-cols-[0.9fr_1.1fr] lg:gap-8 lg:py-16">
        <div className="max-w-[39rem]">
          <h1 className="text-balance text-[clamp(3rem,7vw,5.75rem)] font-extrabold leading-[0.9] tracking-[-0.055em]">
            Before you unpack, make a record.
          </h1>
          <p className="mt-6 max-w-[35rem] text-pretty text-[clamp(1rem,1.5vw,1.2rem)] leading-[1.6] text-muted-foreground">
            Take photos room by room. Write down what is already damaged. Keep the dates in case
            your deposit comes up later.
          </p>
          <div className="mt-8 flex flex-wrap gap-4">
            <Link href="/walkthrough" className="landing-button landing-button-pink">
              Start the move-in walkthrough
              <ArrowRight className="h-4 w-4" aria-hidden />
            </Link>
            <a href="#how" className="landing-button landing-button-paper">
              See how it works
            </a>
          </div>
          <p className="mt-4 text-sm text-muted-foreground">No account needed.</p>

          <div id="access" className="mt-10 scroll-mt-24 border-t-2 border-border pt-6">
            <p className="mb-3 max-w-md text-sm leading-relaxed text-muted-foreground">
              Need to check a Connecticut lease? The lease scanner is still invite-only.
            </p>
            <InviteForm />
          </div>
        </div>

        <figure className="landing-render">
          <Image
            src="/landing-evidence.png"
            alt="A lease, a dated move-in record, and a deduction sheet connected by pink evidence pins"
            width={1400}
            height={1050}
            priority
            sizes="(max-width: 1023px) 100vw, 55vw"
            className="block h-auto w-full"
          />
          <figcaption className="border-t-2 border-border bg-card px-4 py-3 text-sm text-muted-foreground">
            Your lease explains the agreement. Your record shows what was already there.
          </figcaption>
        </figure>
      </div>
    </section>
  );
}

function ProofChain() {
  return (
    <section className="border-b-2 border-border bg-secondary text-secondary-foreground">
      <div className="mx-auto max-w-6xl px-5 py-16 sm:px-8 sm:py-20">
        <div className="grid items-end gap-6 lg:grid-cols-[0.8fr_1.2fr] lg:gap-16">
          <div>
            <h2 className="text-balance text-[clamp(2rem,4.5vw,3.6rem)] font-extrabold leading-[0.96] tracking-[-0.04em]">
              Your lease and your photos should tell the same story.
            </h2>
            <p className="mt-5 max-w-xl text-pretty leading-relaxed text-secondary-foreground/70">
              LeaseLookout keeps the clause, the room, and the later charge close enough to compare.
            </p>
          </div>
          <EvidenceChain />
        </div>
      </div>
    </section>
  );
}

function EvidenceChain() {
  return (
    <svg
      viewBox="0 0 960 220"
      role="img"
      aria-labelledby="evidence-chain-title evidence-chain-description"
      className="evidence-chain block h-auto w-full"
    >
      <title id="evidence-chain-title">
        A lease clause connected to a move-in record and a deduction check
      </title>
      <desc id="evidence-chain-description">
        Three paper tabs connected by a pink evidence line.
      </desc>
      <path
        className="evidence-chain-line"
        d="M140 110 C250 110 260 110 360 110 S560 110 660 110 S760 110 820 110"
        fill="none"
        stroke="var(--primary)"
        strokeWidth="12"
        strokeLinecap="square"
      />
      <g className="evidence-chain-card evidence-chain-card-one">
        <rect
          x="24"
          y="34"
          width="230"
          height="150"
          fill="var(--card)"
          stroke="var(--border)"
          strokeWidth="4"
        />
        <rect x="24" y="34" width="230" height="35" fill="var(--foreground)" />
        <text x="42" y="59" fill="var(--background)" fontSize="18" fontWeight="700">
          LEASE
        </text>
        <path
          d="M44 94 H202 M44 116 H190 M44 138 H210"
          fill="none"
          stroke="var(--muted-foreground)"
          strokeWidth="7"
        />
      </g>
      <g className="evidence-chain-card evidence-chain-card-two">
        <rect
          x="365"
          y="18"
          width="230"
          height="184"
          fill="var(--card)"
          stroke="var(--border)"
          strokeWidth="4"
        />
        <rect x="365" y="18" width="230" height="35" fill="var(--primary)" />
        <text x="383" y="43" fill="#0e0e0e" fontSize="18" fontWeight="700">
          MOVE-IN RECORD
        </text>
        <rect
          x="388"
          y="77"
          width="184"
          height="82"
          fill="var(--accent)"
          stroke="var(--border)"
          strokeWidth="3"
        />
        <path
          d="M405 139 V98 H442 V119 H475 V92 H553 V139 Z"
          fill="none"
          stroke="var(--border)"
          strokeWidth="4"
        />
        <text x="388" y="183" fill="var(--muted-foreground)" fontFamily="monospace" fontSize="15">
          DATED + SAVED
        </text>
      </g>
      <g className="evidence-chain-card evidence-chain-card-three">
        <rect
          x="706"
          y="34"
          width="230"
          height="150"
          fill="var(--card)"
          stroke="var(--border)"
          strokeWidth="4"
        />
        <rect x="706" y="34" width="230" height="35" fill="var(--foreground)" />
        <text x="724" y="59" fill="var(--background)" fontSize="18" fontWeight="700">
          DEDUCTION
        </text>
        <path
          d="M726 96 H884 M726 121 H864"
          fill="none"
          stroke="var(--muted-foreground)"
          strokeWidth="7"
        />
        <rect
          x="746"
          y="143"
          width="150"
          height="26"
          fill="var(--primary)"
          stroke="var(--border)"
          strokeWidth="3"
        />
        <text x="760" y="162" fill="#0e0e0e" fontSize="14" fontWeight="700">
          CHECK RECORD
        </text>
      </g>
    </svg>
  );
}

function HowItWorks() {
  return (
    <section id="how" className="border-b-2 border-border">
      <div className="mx-auto max-w-6xl px-5 py-16 sm:px-8 sm:py-24">
        <div className="grid gap-12 lg:grid-cols-[0.7fr_1.3fr] lg:gap-20">
          <div className="lg:sticky lg:top-28 lg:self-start">
            <h2 className="text-balance text-[clamp(2rem,4.5vw,3.6rem)] font-extrabold leading-[0.96] tracking-[-0.04em]">
              You only get one look at an empty apartment.
            </h2>
            <p className="mt-5 max-w-lg text-pretty leading-relaxed text-muted-foreground">
              The walkthrough helps you save what you can see now, while the rooms are still clear.
            </p>
          </div>
          <ol className="landing-steps">
            {STEPS.map((step, index) => (
              <li key={step.title} className="landing-step">
                <span className="landing-step-number" aria-hidden>
                  {String(index + 1).padStart(2, '0')}
                </span>
                <step.Icon className="landing-step-icon" strokeWidth={1.75} aria-hidden />
                <div>
                  <h3 className="text-balance text-xl font-bold tracking-[-0.02em] sm:text-2xl">
                    {step.title}
                  </h3>
                  <p className="mt-2 max-w-xl text-pretty leading-relaxed text-muted-foreground">
                    {step.body}
                  </p>
                </div>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}

function LeaseChecks() {
  return (
    <section id="examples" className="border-b-2 border-border bg-accent">
      <div className="mx-auto max-w-6xl px-5 py-16 sm:px-8 sm:py-24">
        <div className="grid gap-10 lg:grid-cols-[0.72fr_1.28fr] lg:gap-16">
          <div>
            <FileSearch className="h-10 w-10 text-primary" strokeWidth={1.75} aria-hidden />
            <h2 className="mt-6 text-balance text-[clamp(2rem,4.5vw,3.6rem)] font-extrabold leading-[0.96] tracking-[-0.04em]">
              Read the part that affects you.
            </h2>
            <p className="mt-5 max-w-lg text-pretty leading-relaxed text-muted-foreground">
              LeaseLookout puts the clause next to the Connecticut rule it relates to, so you can
              read the source yourself.
            </p>
            <dl className="mt-10 border-y-2 border-border">
              {CHECKS.map(([title, description]) => (
                <div key={title} className="grid gap-1 border-b border-border py-4 last:border-b-0">
                  <dt className="font-bold">{title}</dt>
                  <dd className="text-sm leading-relaxed text-muted-foreground">{description}</dd>
                </div>
              ))}
            </dl>
          </div>

          <div className="space-y-4">
            {EXAMPLES.map((example) => (
              <article key={example.title} className="landing-clause">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <h3 className="max-w-xl text-xl font-bold tracking-[-0.02em]">{example.title}</h3>
                  <SeverityPill severity={example.severity} />
                </div>
                <blockquote className="mt-5 border-y-2 border-border py-4 text-[1.05rem] leading-relaxed">
                  {example.quote}
                </blockquote>
                <a
                  href="https://www.cga.ct.gov/current/pub/chap_830.htm"
                  target="_blank"
                  rel="noreferrer noopener"
                  className="mt-4 inline-flex min-h-11 items-center font-mono text-sm font-medium underline decoration-2 underline-offset-4 hover:text-primary"
                >
                  {example.statute}
                </a>
              </article>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

function Privacy() {
  return (
    <section id="privacy" className="border-b-2 border-border">
      <div className="mx-auto grid max-w-6xl gap-10 px-5 py-16 sm:px-8 sm:py-24 lg:grid-cols-2 lg:gap-16">
        <div>
          <Lock className="h-10 w-10 text-primary" strokeWidth={1.75} aria-hidden />
          <h2 className="mt-6 text-balance text-[clamp(2rem,4.5vw,3.6rem)] font-extrabold leading-[0.96] tracking-[-0.04em]">
            Your record is yours.
          </h2>
          <p className="mt-5 max-w-lg text-pretty leading-relaxed text-muted-foreground">
            When you compare a deduction, LeaseLookout shows you the cleaned text before it is sent.
            Your original letter and photos stay in your browser.
          </p>
        </div>
        <aside className="landing-note" aria-label="Legal information">
          <h3 className="text-xl font-bold">LeaseLookout is not a lawyer.</h3>
          <p className="mt-4 leading-relaxed text-muted-foreground">
            The lease scanner links each flag to a Connecticut statute. Read the source and talk to
            a tenant-rights attorney or legal-aid clinic about your situation.
          </p>
          <Link
            href="/privacy"
            className="mt-6 inline-flex min-h-11 items-center font-medium underline decoration-2 underline-offset-4 hover:text-primary"
          >
            Read the privacy policy
          </Link>
        </aside>
      </div>
    </section>
  );
}

function FinalCta() {
  return (
    <section className="border-b-2 border-border bg-primary text-primary-foreground">
      <div className="mx-auto grid max-w-6xl items-center gap-8 px-5 py-16 sm:px-8 sm:py-20 lg:grid-cols-[1fr_auto]">
        <div>
          <h2 className="text-balance text-[clamp(2.25rem,5vw,4.5rem)] font-extrabold leading-[0.94] tracking-[-0.045em]">
            Start before the boxes show up.
          </h2>
          <p className="mt-4 max-w-xl text-pretty leading-relaxed text-primary-foreground/75">
            Begin with one room. Finish the rest when you have time.
          </p>
        </div>
        <Link href="/walkthrough" className="landing-button landing-button-dark">
          Start the walkthrough
          <ArrowRight className="h-4 w-4" aria-hidden />
        </Link>
      </div>
    </section>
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
              { href: '/#how', label: 'How it works' },
              { href: '/#examples', label: 'Lease checks' },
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
