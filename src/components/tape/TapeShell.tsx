import './tape.css';

import { Archivo, Shantell_Sans } from 'next/font/google';

// Archivo carries the reading and the headlines (its width axis does the wide capitals);
// Shantell Sans is only ever the renter's marker writing on tape.
const archivo = Archivo({
  subsets: ['latin'],
  variable: '--font-archivo',
  axes: ['wdth'],
  display: 'swap',
});
const marker = Shantell_Sans({
  subsets: ['latin'],
  weight: '600',
  variable: '--font-marker',
  display: 'swap',
});

/** Fonts, colors and ground for every page in the tape design. */
export function TapeShell({ children }: { children: React.ReactNode }) {
  return <div className={`tape-page ${archivo.variable} ${marker.variable}`}>{children}</div>;
}
