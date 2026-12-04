import { describe, expect, it } from 'vitest';
import { can_delete_draft, rfi_actions } from '../src/utils/permissions';
import { permissions } from '../src/routes/config';

const row = { id: 1, owner: 1, package: 1, revision: 0, parent: null, status: 'DRAFT', submitted_at: null, deleted_at: null };
const user = { id: 1, role: 'CONTRACTOR', package_ids: [1] };
const states = ['DRAFT', 'SUBMITTED', 'SCHEDULED', 'INSPECTED', 'APPROVED', 'REJECTED', 'PARTLY_APPROVED'];
const roles = ['CONTRACTOR', 'ENGINEER', 'MANAGER', 'ADMIN'];

describe('complete RFI action matrix', () => {
  it.each(roles.flatMap((role) => states.map((status) => [role, status])))('%s in %s', (role, status) => {
    const expected = role === 'CONTRACTOR' ? { DRAFT: ['edit', 'submit', 'delete'], REJECTED: ['resubmit'] }
      : role === 'ENGINEER' ? { SUBMITTED: ['schedule'], SCHEDULED: ['inspect'], INSPECTED: ['approve', 'reject', 'partial-approve'] } : {};
    expect(rfi_actions({ ...user, role }, { ...row, status })).toEqual(expected[status] || []);
  });
  it.each([
    [{ ...user, id: 2 }, row], [{ ...user, package_ids: [] }, row],
    [user, { ...row, revision: 1, parent: 2 }], [user, { ...row, parent: 2 }],
    [user, { ...row, submitted_at: '2026-12-01T00:00:00Z' }], [user, { ...row, deleted_at: '2026-12-03T00:00:00Z' }],
    [{ ...user, role: 'ADMIN' }, row], [{ ...user, role: 'ENGINEER' }, row], [{ ...user, role: 'MANAGER' }, row],
  ])('rejects ineligible draft deletion', (actor, record) => {
    expect(can_delete_draft(actor, record)).toBe(false);
    expect(rfi_actions(actor, record)).not.toContain('delete');
  });
  it('preserves correction editing/submission but never deletion', () => {
    expect(rfi_actions(user, { ...row, revision: 1, parent: 2 })).toEqual(['edit', 'submit']);
  });
  it('removes all operational actions on deleted records', () => {
    for (const role of roles) expect(rfi_actions({ ...user, role }, { ...row, deleted_at: '2026-12-03' })).toEqual([]);
  });
  it('requires ownership and assignment independently of status', () => {
    expect(rfi_actions({ ...user, id: 2 }, row)).toEqual([]);
    expect(rfi_actions({ ...user, package_ids: [] }, { ...row, status: 'REJECTED' })).toEqual([]);
    expect(rfi_actions({ ...user, role: 'ENGINEER', package_ids: [] }, { ...row, status: 'INSPECTED' })).toEqual([]);
  });
  it('keeps creation and administration routes limited to the matrix roles', () => {
    expect(permissions['/rfis/new']).toEqual(['CONTRACTOR']);
    expect(permissions['/plans']).toEqual(['MANAGER']);
    for (const path of ['/admin/users', '/admin/companies', '/admin/packages', '/admin/layers', '/admin/memberships']) {
      expect(permissions[path]).toEqual(['ADMIN']);
    }
  });
});
