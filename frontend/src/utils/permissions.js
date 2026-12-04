function has_package(user, row) {
  return user.package_ids?.includes(row.package);
}

export function owns_rfi(user, row) {
  return user.role === 'CONTRACTOR' && row.owner === user.id && has_package(user, row);
}

export function can_delete_draft(user, row) {
  return Boolean(owns_rfi(user, row) && row.status === 'DRAFT' && row.revision === 0
    && row.parent == null && row.submitted_at == null && row.deleted_at == null);
}

export function rfi_actions(user, row, history = []) {
  if (row.deleted_at != null) return [];
  if (owns_rfi(user, row)) {
    if (row.status === 'DRAFT') return ['edit', 'submit', ...(can_delete_draft(user, row) ? ['delete'] : [])];
    if (row.status === 'REJECTED' && !history.some((item) => item.parent === row.id)) return ['resubmit'];
  }
  if (user.role === 'ENGINEER' && has_package(user, row)) {
    return { SUBMITTED: ['schedule'], SCHEDULED: ['inspect'], INSPECTED: ['approve', 'reject', 'partial-approve'] }[row.status] || [];
  }
  return [];
}
