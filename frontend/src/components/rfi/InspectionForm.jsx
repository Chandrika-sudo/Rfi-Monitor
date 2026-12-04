import { useState } from 'react';
import { Input, Textarea } from '../common/Fields';
import ErrorMessage from '../common/ErrorMessage';
import Button from '../common/Button';

export default function InspectionForm({ action, on_save, on_cancel, busy, error }) {
  const [value, set_value] = useState('');
  const schedule = action === 'schedule';
  const reject = action === 'reject';
  function submit(event) {
    event.preventDefault();
    on_save(schedule ? { scheduled_at: new Date(value).toISOString() } : { [reject ? 'reason' : 'notes']: value });
  }
  return <form className="stack" onSubmit={submit}><fieldset className="stack" disabled={busy}>
    {schedule ? <Input label="Inspection date and time" type="datetime-local" value={value} required onChange={(event) => set_value(event.target.value)} />
      : <Textarea label={reject ? 'Rejection reason' : 'Inspection observations'} value={value} required={reject} maxLength={reject ? 2000 : 5000}
        onChange={(event) => set_value(event.target.value)} />}
    {reject && <p>This rejects the inspected range and releases it for correction in a new revision.</p>}
    <ErrorMessage error={error} /><div className="form-actions"><Button variant="secondary" onClick={on_cancel}>Cancel</Button>
      <Button type="submit" variant={reject ? 'danger' : 'primary'}>{busy ? 'Saving…' : schedule ? 'Schedule inspection' : reject ? 'Confirm rejection' : 'Mark as inspected'}</Button></div>
  </fieldset></form>;
}
