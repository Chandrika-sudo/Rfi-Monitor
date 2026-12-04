import { expect, it, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ActionPanel from '../src/components/rfi/ActionPanel';

vi.mock('../src/context/AuthContext', () => ({ useAuth: () => ({ user: { role: 'ENGINEER', package_ids: [1] } }) }));

it('submits the version observed when the dialog opened after a background refresh', async () => {
  const execute = vi.fn().mockResolvedValue(true);
  const props = { history: [], execute, reset_error: vi.fn(), busy: false };
  const row = { id: 1, package: 1, start: 10000, end: 10500, status: 'INSPECTED', version: 4 };
  const { rerender } = render(<ActionPanel {...props} row={row} />);
  await userEvent.click(screen.getByRole('button', { name: 'Approve RFI', exact: true }));
  rerender(<ActionPanel {...props} row={{ ...row, status: 'APPROVED', version: 5 }} />);
  await userEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Approve RFI', exact: true }));
  expect(execute).toHaveBeenCalledWith('approve', { version: 4 });
});
