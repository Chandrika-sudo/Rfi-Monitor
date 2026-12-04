import { roles } from '../../utils/status';

export const admin_config = {
  users: { title: 'Users', singular: 'user', fields: [
    { key: 'username', label: 'Username', required: true, maxLength: 150 },
    { key: 'first_name', label: 'First name', maxLength: 150 },
    { key: 'last_name', label: 'Last name', maxLength: 150 },
    { key: 'email', label: 'Email', type: 'email' },
    { key: 'role', label: 'Role', type: 'select', options: Object.entries(roles).map(([id, label]) => ({ id, label })), required: true },
    { key: 'company', label: 'Contractor company', type: 'select', resource: 'companies', nullable: true },
    { key: 'password', label: 'Password', type: 'password' },
    { key: 'is_active', label: 'Active account', type: 'checkbox' },
  ], columns: ['username', 'email', 'role', 'company', 'is_active'] },
  companies: { title: 'Companies', singular: 'company', fields: [
    { key: 'name', label: 'Company name', required: true, maxLength: 150 },
  ], columns: ['name'] },
  packages: { title: 'Packages', singular: 'package', fields: [
    { key: 'code', label: 'Package code', required: true, maxLength: 32 },
    { key: 'name', label: 'Package name', required: true, maxLength: 150 },
  ], columns: ['code', 'name', 'start', 'end'] },
  layers: { title: 'Layers', singular: 'layer', fields: [
    { key: 'code', label: 'Layer code', required: true, maxLength: 16 },
    { key: 'name', label: 'Layer name', required: true, maxLength: 100 },
    { key: 'position', label: 'Sequence position', type: 'number', required: true, min: 1 },
  ], columns: ['code', 'name', 'position'] },
  memberships: { title: 'Package assignments', singular: 'assignment', fields: [
    { key: 'package', label: 'Package', type: 'select', resource: 'packages', required: true },
    { key: 'user', label: 'User', type: 'select', resource: 'users', required: true },
  ], columns: ['package', 'user'] },
};

export function reference_label(resource, row) {
  return resource === 'users' ? row.username : resource === 'companies' ? row.name : row.code;
}
