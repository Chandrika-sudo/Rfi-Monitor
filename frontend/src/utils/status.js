export const statuses = {
  DELETED: { label: 'Deleted draft', color: 'bg-slate-100 text-slate-700' },
  DRAFT: { label: 'Draft', color: 'bg-slate-100 text-slate-700' },
  SUBMITTED: { label: 'Submitted', color: 'bg-amber-50 text-amber-900' },
  SCHEDULED: { label: 'Scheduled', color: 'bg-amber-50 text-amber-900' },
  INSPECTED: { label: 'Inspected', color: 'bg-amber-50 text-amber-900' },
  APPROVED: { label: 'Approved', color: 'bg-emerald-50 text-emerald-800' },
  REJECTED: { label: 'Rejected', color: 'bg-red-50 text-red-800' },
  PARTLY_APPROVED: { label: 'Partly approved', color: 'bg-orange-50 text-orange-900' },
};
export const roles = { CONTRACTOR: 'Contractor', ENGINEER: 'Engineer', MANAGER: 'Project Manager', ADMIN: 'Admin' };
export const active_statuses = ['SUBMITTED', 'SCHEDULED', 'INSPECTED'];
export const conflict_message = 'This RFI has already been updated by another engineer. The latest details have been loaded.';
