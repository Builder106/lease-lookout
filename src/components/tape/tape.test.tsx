import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it, vi } from 'vitest';

import { ROOMS } from '@/lib/tape';

import { RoomStrip } from './RoomStrip';
import { Tape } from './Tape';
import { TapeButton, TapeLink } from './TapeButton';

vi.mock('next/link', () => ({
  default: ({ href, children, ...rest }: { href: string; children: React.ReactNode }) => (
    <a href={href} {...rest}>
      {children}
    </a>
  ),
}));

describe('Tape', () => {
  it('writes the note as real text and hides the strip from assistive tech', () => {
    const html = renderToStaticMarkup(<Tape seed="scuff">scuff, already here</Tape>);
    expect(html).toContain('scuff, already here');
    expect(html).toContain('aria-hidden="true"');
    expect(html).toContain('--tape-angle');
  });

  it('adds a class name when given one', () => {
    expect(
      renderToStaticMarkup(
        <Tape seed="a" className="big">
          x
        </Tape>
      )
    ).toContain('tape big');
  });
});

describe('TapeLink and TapeButton', () => {
  it('renders a pink link by default and a plain one on request', () => {
    expect(
      renderToStaticMarkup(<TapeLink href="/walkthrough">Start your walk</TapeLink>)
    ).toContain('tape-btn--pink');
    expect(
      renderToStaticMarkup(
        <TapeLink href="/x" look="plain" className="wide">
          Back
        </TapeLink>
      )
    ).toContain('tape-btn--plain wide');
  });

  it('renders a button that does not submit forms unless asked', () => {
    expect(renderToStaticMarkup(<TapeButton>Add tape</TapeButton>)).toContain('type="button"');
    expect(renderToStaticMarkup(<TapeButton type="submit">Send</TapeButton>)).toContain(
      'type="submit"'
    );
  });
});

describe('RoomStrip', () => {
  it('links every room and marks only the current one', () => {
    const html = renderToStaticMarkup(<RoomStrip current="kitchen" />);
    for (const room of ROOMS) {
      expect(html).toContain(`href="${room.href}"`);
    }
    expect(html.match(/aria-current="page"/g)).toHaveLength(1);
    expect(html).toContain('aria-label="Rooms"');
  });

  it('marks no room when none is current', () => {
    expect(renderToStaticMarkup(<RoomStrip />)).not.toContain('aria-current');
  });
});
