import { Input } from '../common/Fields';
import { length_km } from '../../utils/format';

export default function ChainageFields({ start, end, on_start, on_end, disabled = false, prefix = '', minimum_length, correction = false }) {
  const length = Number(length_km(start, end)) * 1000;
  return <div className="stack"><div className="form-grid">
    <Input label={`${prefix}Start chainage`} value={start} onChange={(event) => on_start(event.target.value)}
      placeholder="10+000" pattern="[0-9]+\+[0-9]{3}" required disabled={disabled} />
    <Input label={`${prefix}End chainage`} value={end} onChange={(event) => on_end(event.target.value)}
      placeholder="10+500" pattern="[0-9]+\+[0-9]{3}" required disabled={disabled} />
  </div><p className="text-sm text-slate-600">Requested length: {length_km(start, end)} km</p>
    {minimum_length && <p className="text-sm text-slate-600">Minimum RFI length: {minimum_length} m. Shorter requests are allowed when they fill a gap between approved stretches.</p>}
    {minimum_length && length > 0 && length < minimum_length && <p className="text-sm text-amber-800">
      {correction ? 'This correction may resubmit its original rejected range, including portions below the minimum length.'
        : `This request is shorter than ${minimum_length} m. It must qualify for the short-gap exception.`}</p>}
  </div>;
}
