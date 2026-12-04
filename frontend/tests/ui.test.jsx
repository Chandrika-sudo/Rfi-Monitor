import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import ErrorMessage from '../src/components/common/ErrorMessage';
import PartialPreview from '../src/components/rfi/PartialPreview';
import Login from '../src/pages/auth/Login';
import { conflict_message } from '../src/utils/status';

const auth = vi.hoisted(() => ({ user: null, login: vi.fn() }));
vi.mock('../src/context/AuthContext', () => ({ useAuth: () => auth }));

describe('clear workflow feedback', () => {
  it('shows exact server coverage errors and individual missing stretches', () => {
    render(<ErrorMessage error={{ response: { data: { error: { details: {
      message: 'GSB not approved on 10+500 to 10+700.',
      missing_ranges: [{ start: 10500, end: 10700, start_display: '10+500', end_display: '10+700' }],
    } } } } }} />);
    expect(screen.getByRole('alert')).toHaveTextContent('GSB not approved on 10+500 to 10+700.');
    expect(screen.getByRole('list', { name: 'Missing stretches' })).toHaveTextContent('10+500 to 10+700');
  });
  it('shows the required concurrency message', () => {
    render(<ErrorMessage error={new Error('Conflict')} conflict />);
    expect(screen.getByRole('alert')).toHaveTextContent(conflict_message);
  });
  it('previews both rejected portions and exact approved contribution', () => {
    render(<PartialPreview row={{ start: 10000, end: 10500 }} start="10+100" end="10+400" />);
    expect(screen.getByText('0.300 km')).toBeInTheDocument();
    expect(screen.getByText(/Rejected portions/)).toHaveTextContent('10+000 to 10+100; 10+400 to 10+500');
  });
  it('submits the login form and displays backend failures', async () => {
    auth.login.mockRejectedValueOnce(new Error('Invalid credentials.'));
    render(<MemoryRouter><Login /></MemoryRouter>);
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('Username'), 'engineer1');
    await user.type(screen.getByLabelText('Password'), 'wrong');
    await user.click(screen.getByRole('button', { name: 'Sign in' }));
    expect(auth.login).toHaveBeenCalledWith({ username: 'engineer1', password: 'wrong' });
    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid credentials.');
  });
});
