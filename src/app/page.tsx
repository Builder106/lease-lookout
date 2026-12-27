import { Analyzer } from '@/components/Analyzer';
import { TapeHome } from '@/components/tape/TapeHome';
import { TapeShell } from '@/components/tape/TapeShell';
import { UserBar } from '@/components/UserBar';
import { createClient } from '@/lib/supabase/server';

export default async function Home() {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const claims = data?.claims;

  // Logged out -> the sample room. Logged in -> the analyzer.
  if (!claims) {
    return (
      <TapeShell>
        <TapeHome />
      </TapeShell>
    );
  }

  return (
    <>
      <UserBar email={(claims.email as string) ?? ''} />
      <Analyzer userId={(claims.sub as string) ?? ''} />
    </>
  );
}
