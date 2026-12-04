import { beforeEach, expect, it, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ActionPanel from '../src/components/rfi/ActionPanel';

const auth = vi.hoisted(() => ({ user: null }));
vi.mock('../src/context/AuthContext', () => ({ useAuth: () => auth }));
const row = { id: 1, owner: 1, package: 1, revision: 0, parent: null, status: 'DRAFT', version: 1,
  start: 0, end: 500, submitted_at: null, deleted_at: null };
const props = { row, history: [], reset_error: vi.fn(), busy: false };
beforeEach(() => { auth.user = { id: 1, role: 'CONTRACTOR', package_ids: [1] }; });

it.each(['ENGINEER', 'MANAGER', 'ADMIN'])('does not expose Delete Draft to %s', (role) => {
  auth.user.role = role;
  render(<ActionPanel {...props} execute={vi.fn()} />);
  expect(screen.queryByRole('button', { name: 'Delete Draft' })).not.toBeInTheDocument();
});

it('confirms the exact deletion message and supports cancellation without an API call', async () => {
  const execute = vi.fn();
  render(<ActionPanel {...props} execute={execute} />);
  await userEvent.click(screen.getByRole('button', { name: 'Delete Draft' }));
  const dialog = screen.getByRole('dialog', { name: 'Delete draft?' });
  expect(dialog).toHaveTextContent('Are you sure you want to delete this RFI draft? It will be removed from your workspace and cannot be restored through the application.');
  await userEvent.click(within(dialog).getByRole('button', { name: 'Cancel' }));
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  expect(execute).not.toHaveBeenCalled();
});

it('submits the observed version and closes the confirmation after success', async () => {
  const execute = vi.fn().mockResolvedValue(true);
  render(<ActionPanel {...props} execute={execute} />);
  await userEvent.click(screen.getByRole('button', { name: 'Delete Draft' }));
  await userEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Delete Draft' }));
  expect(execute).toHaveBeenCalledWith('delete', { version: 1 });
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
});

it('disables deletion controls while pending and preserves backend errors for retry', async () => {
  const execute = vi.fn().mockResolvedValue(false);
  const { rerender } = render(<ActionPanel {...props} execute={execute} />);
  await userEvent.click(screen.getByRole('button', { name: 'Delete Draft' }));
  rerender(<ActionPanel {...props} execute={execute} busy />);
  expect(within(screen.getByRole('dialog')).getByRole('button', { name: 'Saving…' })).toBeDisabled();
  expect(screen.getByRole('button', { name: 'Delete Draft' })).toBeDisabled();
  const error = { response: { status: 403, data: { error: { details: { detail: 'Package access revoked.' } } } } };
  rerender(<ActionPanel {...props} execute={execute} error={error} />);
  expect(within(screen.getByRole('dialog')).getByRole('alert')).toHaveTextContent('Package access revoked.');
  await userEvent.click(within(screen.getByRole('dialog')).getByRole('button', { name: 'Delete Draft' }));
  expect(screen.getByRole('dialog')).toBeInTheDocument();
});
