import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it, vi } from 'vitest';

import { Tape } from './Tape';
import { TapeButton, TapeLink } from './TapeButton';
import { TapeHome } from './TapeHome';

vi.mock('next/link', () => ({
  default: ({ href, children, ...rest }: { href: string; children: React.ReactNode }) => (
    <a href={href} {...rest}>
      {children}
    </a>
  ),
}));

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn() }) }));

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

describe('TapeHome', () => {
  const html = renderToStaticMarkup(<TapeHome />);

  it('has one headline and one button, which starts the real walk', () => {
    expect(html.match(/<h1/g)).toHaveLength(1);
    expect(html.match(/tape-btn /g)).toHaveLength(1);
    expect(html).toMatch(
      /class="tape-btn[^"]*"[^>]*href="\/walkthrough"|href="\/walkthrough"[^>]*class="tape-btn/
    );
  });

  it('starts with the scuff taped and two flaws left to tape', () => {
    expect(html.match(/aria-pressed="true"/g)).toHaveLength(1);
    expect(html.match(/aria-pressed="false"/g)).toHaveLength(2);
    expect(html).toContain('aria-label="Tape the stain on the floor"');
  });

  it('keeps the lease check invite and the legal note', () => {
    expect(html).toContain('id="invite-email"');
    expect(html).toContain('not legal advice');
    expect(html).toContain('href="/privacy"');
  });
});
