import Button from './Button';
import Modal from './Modal';
import ErrorMessage from './ErrorMessage';

export default function ConfirmDialog({ title, children, on_close, on_confirm, busy, error, confirm_label = 'Confirm', confirm_variant = 'primary' }) {
  return <Modal title={title} on_close={on_close} busy={busy}>
    <div className="stack">{children}<ErrorMessage error={error} />
      <div className="form-actions"><Button variant="secondary" onClick={on_close} disabled={busy}>Cancel</Button>
        <Button variant={confirm_variant} onClick={on_confirm} disabled={busy}>{busy ? 'Saving…' : confirm_label}</Button></div>
    </div>
  </Modal>;
}
