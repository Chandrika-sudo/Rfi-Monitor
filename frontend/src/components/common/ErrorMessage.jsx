import { error_info } from '../../utils/errors';
import { conflict_message } from '../../utils/status';

export default function ErrorMessage({ error, conflict = false, retry }) {
  if (!error) return null;
  const info = error_info(error);
  return <div className="error-box" role="alert">
    {conflict ? <p>{conflict_message}</p> : info.messages.map((text) => <p key={text}>{text}</p>)}
    {info.missing.length > 0 && <ul aria-label="Missing stretches">{info.missing.map((range) =>
      <li key={range.start}>{range.start_display} to {range.end_display}</li>)}</ul>}
    {retry && <button className="text-link" onClick={retry}>Try again</button>}
  </div>;
}
