import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it, vi } from 'vitest';

import { Tape } from './Tape';
import { TapeLink } from './TapeButton';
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
  it('writes the word as real text with a steady tilt', () => {
    const html = renderToStaticMarkup(<Tape seed="scuff">scuff, already here</Tape>);
    expect(html).toContain('scuff, already here');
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

describe('TapeLink', () => {
  it('is a plain link on a strip of tape', () => {
    const html = renderToStaticMarkup(
      <TapeLink href="/walkthrough" className="wide">
        Start your walk
      </TapeLink>
    );
    expect(html).toContain('href="/walkthrough"');
    expect(html).toContain('tape tape-link wide');
  });
});

describe('TapeHome', () => {
  const html = renderToStaticMarkup(<TapeHome />);

  it('has one headline and one button, which starts the real walk', () => {
    expect(html.match(/<h1/g)).toHaveLength(1);
    expect(html.match(/tape-link/g)).toHaveLength(1);
    expect(html).toContain('href="/walkthrough"');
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
