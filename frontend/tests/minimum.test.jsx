import { expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import DraftForm from '../src/components/rfi/DraftForm';
import ActionPanel from '../src/components/rfi/ActionPanel';
import ChainageFields from '../src/components/rfi/ChainageFields';
import ErrorMessage from '../src/components/common/ErrorMessage';
import { ReferenceContext } from '../src/context/ReferenceContext';

const auth = vi.hoisted(() => ({ user: { id: 1, role: 'CONTRACTOR', package_ids: [1], minimum_rfi_length: 100 } }));
vi.mock('../src/context/AuthContext', () => ({ useAuth: () => auth }));
const refs = { packages: [{ id: 1, code: 'PANEL' }], layers: [{ id: 1, code: 'EMB' }] };
const row = { id: 1, package: 1, layer: 1, owner: 1, status: 'DRAFT', version: 1, start: 13000, end: 13075 };

it('displays requested length, server minimum and a short warning without blocking draft creation', async () => {
  const save = vi.fn();
  render(<ReferenceContext.Provider value={refs}><DraftForm on_save={save} on_cancel={vi.fn()} /></ReferenceContext.Provider>);
  await userEvent.type(screen.getByLabelText('Start chainage'), '13+000');
  await userEvent.type(screen.getByLabelText('End chainage'), '13+075');
  expect(screen.getByText('Requested length: 0.075 km')).toBeInTheDocument();
  expect(screen.getByText('Minimum RFI length: 100 m. Shorter requests are allowed when they fill a gap between approved stretches.')).toBeInTheDocument();
  expect(screen.getByText('This request is shorter than 100 m. It must qualify for the short-gap exception.')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Create draft' }));
  expect(save).toHaveBeenCalledWith(expect.objectContaining({ start: '13+000', end: '13+075' }));
});

it('keeps submission available for potential short-gap requests', async () => {
  render(<ActionPanel row={row} history={[]} execute={vi.fn()} reset_error={vi.fn()} />);
  expect(screen.getByRole('button', { name: 'Submit RFI' })).toBeEnabled();
  await userEvent.click(screen.getByRole('button', { name: 'Submit RFI' }));
  expect(screen.getByRole('dialog', { name: 'Submit RFI' })).toBeVisible();
});

it('does not warn at exactly the server minimum and does not restrict partial approval fields', () => {
  const { rerender } = render(<ChainageFields start="13+000" end="13+100" minimum_length={100} />);
  expect(screen.queryByText(/This request is shorter/)).not.toBeInTheDocument();
  rerender(<ChainageFields start="13+000" end="13+025" prefix="Approved " />);
  expect(screen.queryByText(/Minimum RFI length/)).not.toBeInTheDocument();
});

it('explains the short correction assumption while keeping its range fixed', () => {
  render(<ReferenceContext.Provider value={refs}><DraftForm row={{ ...row, parent: 2, revision: 1 }} on_cancel={vi.fn()} /></ReferenceContext.Provider>);
  expect(screen.getByText(/This correction may resubmit its original rejected range/)).toBeInTheDocument();
  expect(screen.getByLabelText('Start chainage')).toBeDisabled();
  expect(screen.queryByText(/must qualify for the short-gap exception/)).not.toBeInTheDocument();
});

it('displays the exact structured minimum-length backend error', () => {
  const message = 'An RFI must cover at least 100 metres unless it fills a gap between approved stretches.';
  render(<ErrorMessage error={{ response: { status: 400, data: { error: { code: 'minimum_length', details: {
    code: 'minimum_length', message, requested_length: 75, minimum_length: 100,
  } } } } }} />);
  expect(screen.getByRole('alert')).toHaveTextContent(message);
  expect(screen.getByRole('alert')).toHaveTextContent('requested length: 75');
});
