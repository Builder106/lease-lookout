import Link from 'next/link';

import { InviteForm } from '@/components/InviteForm';
import { SAMPLE_FLAWS } from '@/lib/sample-room';

import { TapeLink } from './TapeButton';
import { TapePhoto } from './TapePhoto';
import { TapeWordmark } from './TapeWordmark';

const SOURCE_URL = 'https://github.com/Builder106/lease-lookout';

/** The logged-out home page: a worn room, a headline on its bare wall, one button. */
export function TapeHome() {
  return (
    <div className="tape-home">
      <main className="room">
        <TapePhoto
          alt="An empty living room with green walls, an old oak floor and a radiator under the window. The wall has a scuff, an outlet has no cover and the floor has a dark water stain."
          flaws={SAMPLE_FLAWS}
          pretaped="scuff"
        />
        <header className="room__top">
          <Link href="/" aria-label="LeaseLookout home">
            <TapeWordmark />
          </Link>
          <Link href="/login">Sign in</Link>
        </header>
        <div className="room__text">
          <h1>Tape every scuff before your boxes come in.</h1>
          <p>
            Take a dated photo of what&apos;s already worn or broken. If your landlord bills you for
            it later, you can show it was there first.
          </p>
          <TapeLink href="/walkthrough">Start in your own place</TapeLink>
        </div>
      </main>
      <footer className="tape-home__foot">
        <p className="tape-home__promise">No account needed. We never store your photos.</p>
        <details>
          <summary>Have a Connecticut lease to check?</summary>
          <p>The lease check is invite-only for now. Leave your email to ask for access.</p>
          <InviteForm />
        </details>
        <div className="tape-home__fine">
          <p>LeaseLookout is not a law firm, and this is not legal advice.</p>
          <Link href="/privacy">Privacy</Link>
          <a href={SOURCE_URL}>Source code</a>
        </div>
      </footer>
    </div>
  );
}
