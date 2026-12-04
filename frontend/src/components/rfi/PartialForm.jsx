import { useState } from 'react';
import { chainage } from '../../utils/format';
import ChainageFields from './ChainageFields';
import PartialPreview from './PartialPreview';
import { Textarea } from '../common/Fields';
import Button from '../common/Button';
import ErrorMessage from '../common/ErrorMessage';

export default function PartialForm({ row, on_save, on_cancel, busy, error }) {
  const [start, set_start] = useState(chainage(row.start));
  const [end, set_end] = useState(chainage(row.end));
  const [reason, set_reason] = useState('');
  function submit(event) {
    event.preventDefault();
    on_save({ start, end, reason });
  }
  return <form className="stack" onSubmit={submit}><fieldset className="stack" disabled={busy}>
    <p>Original: <strong>{chainage(row.start)} to {chainage(row.end)}</strong></p>
    <ChainageFields prefix="Approved " start={start} end={end} on_start={set_start} on_end={set_end} />
    <PartialPreview row={row} start={start} end={end} />
    <Textarea label="Reason for rejecting remaining portions" value={reason} onChange={(event) => set_reason(event.target.value)} required maxLength={2000} />
    <ErrorMessage error={error} /><div className="form-actions"><Button variant="secondary" onClick={on_cancel}>Cancel</Button>
      <Button type="submit">{busy ? 'Saving…' : 'Confirm partial approval'}</Button></div>
  </fieldset></form>;
}
