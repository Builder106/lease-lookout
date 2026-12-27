import Link from 'next/link';

import { InviteForm } from '@/components/InviteForm';
import { SAMPLE_FLAWS } from '@/lib/sample-room';

import { TapeLink } from './TapeButton';
import { TapePhoto } from './TapePhoto';
import { TapeWordmark } from './TapeWordmark';

const SOURCE_URL = 'https://github.com/Builder106/lease-lookout';

/** The logged-out home page: one sample room to try the tape on, then the renter's own walk. */
export function TapeHome() {
  return (
    <div className="tape-home">
      <header className="tape-home__top">
        <Link href="/" aria-label="LeaseLookout home">
          <TapeWordmark />
        </Link>
        <Link href="/login">Sign in</Link>
      </header>
      <main className="tape-home__body">
        <div className="tape-home__text">
          <h1 className="tape-display">Tape every scuff before your boxes come in.</h1>
          <p>
            Take a dated photo of whatever is already worn or broken. If your landlord bills you for
            it when you leave, you can show it was there first.
          </p>
          <TapeLink href="/walkthrough">Start in your own place</TapeLink>
          <p className="tape-home__fine">No account needed. We never store your photos.</p>
        </div>
        <TapePhoto
          src="/tour/parlor-4x5"
          alt="Drawing of an empty living room with a fireplace, a bay window and a radiator. The wall has a scuff, the floor has a stain and one outlet has no cover."
          flaws={SAMPLE_FLAWS}
          pretaped="parlor-scuff"
        />
      </main>
      <footer className="tape-home__foot">
        <details>
          <summary>Have a Connecticut lease to check?</summary>
          <p>The lease check is invite-only for now. Leave your email to ask for access.</p>
          <InviteForm />
        </details>
        <p>LeaseLookout is not a law firm, and this is not legal advice.</p>
        <ul>
          <li>
            <Link href="/privacy">Privacy</Link>
          </li>
          <li>
            <a href={SOURCE_URL}>Source code</a>
          </li>
        </ul>
      </footer>
    </div>
  );
}
