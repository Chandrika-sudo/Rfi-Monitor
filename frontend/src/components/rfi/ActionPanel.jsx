import { useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { chainage } from '../../utils/format';
import { rfi_actions } from '../../utils/permissions';
import Button from '../common/Button';
import Modal from '../common/Modal';
import ConfirmDialog from '../common/ConfirmDialog';
import DraftForm from './DraftForm';
import PartialForm from './PartialForm';
import InspectionForm from './InspectionForm';

const labels = { edit: 'Edit draft', submit: 'Submit RFI', resubmit: 'Create correction draft', schedule: 'Schedule inspection',
  inspect: 'Record inspection', approve: 'Approve RFI', reject: 'Reject RFI', 'partial-approve': 'Partially approve', delete: 'Delete Draft' };

export default function ActionPanel({ row, history, execute, busy, error, reset_error }) {
  const { user } = useAuth();
  const [selected, set_selected] = useState(null);
  const action = selected?.action;
  const snapshot = selected?.row || row;
  const actions = rfi_actions(user, row, history);
  async function save(values = {}) {
    if (await execute(action, { ...values, version: snapshot.version })) set_selected(null);
  }
  function open(value) {
    reset_error();
    set_selected({ action: value, row });
  }
  const close = () => set_selected(null);
  const simple = ['approve', 'submit', 'resubmit', 'delete'].includes(action);
  return <><div className="flex flex-wrap gap-2">{actions.map((item) => <Button key={item} disabled={busy}
    variant={item === 'delete' ? 'danger-outline' : item === 'reject' ? 'danger' : item === 'edit' ? 'secondary' : 'primary'} onClick={() => open(item)}>{labels[item]}</Button>)}</div>
    {action && simple && <ConfirmDialog title={action === 'delete' ? 'Delete draft?' : labels[action]} on_close={close} on_confirm={() => save()} busy={busy}
      error={error} confirm_label={labels[action]} confirm_variant={action === 'delete' ? 'danger' : 'primary'}>
      {action === 'delete' ? <p>Are you sure you want to delete this RFI draft? It will be removed from your workspace and cannot be restored through the application.</p>
        : <p>{action === 'approve' ? 'Permanently approve' : action === 'submit' ? 'Submit for inspection' : 'Create a new correction draft for'} {chainage(snapshot.start)} to {chainage(snapshot.end)}?</p>}
    </ConfirmDialog>}
    {action && !simple && <Modal title={labels[action]} on_close={close} busy={busy}>
      {action === 'edit' ? <DraftForm row={snapshot} on_save={save} on_cancel={close} busy={busy} error={error} />
        : action === 'partial-approve' ? <PartialForm row={snapshot} on_save={save} on_cancel={close} busy={busy} error={error} />
          : <InspectionForm action={action} on_save={save} on_cancel={close} busy={busy} error={error} />}
    </Modal>}
  </>;
}
