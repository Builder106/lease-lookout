import { Tape } from './Tape';

/** The name, with "Lookout" written on a strip of the renter's tape. */
export function TapeWordmark() {
  return (
    <span className="tape-wordmark">
      Lease<Tape seed="leaselookout">Lookout</Tape>
    </span>
  );
}
