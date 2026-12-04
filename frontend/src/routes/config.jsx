import { ClipboardCheck, ClipboardList, FilePlus2, Gauge, Layers3, CalendarRange, Route, Users, Building2, Link2, ShieldCheck, AlertTriangle, Clock3 } from 'lucide-react';

export const navigation = {
  CONTRACTOR: [['Dashboard', '/dashboard', Gauge], ['My RFIs', '/rfis', ClipboardList], ['Create RFI', '/rfis/new', FilePlus2]],
  ENGINEER: [['Dashboard', '/dashboard', Gauge], ['Inspection Queue', '/inspections', ClipboardCheck],
    ['RFI Register', '/rfis', ClipboardList], ['Overdue Inspections', '/overdue', Clock3]],
  MANAGER: [['Dashboard', '/dashboard', Gauge], ['Progress Monitoring', '/progress', Gauge], ['Chainage Strip', '/strip', Route],
    ['Monthly Plans', '/plans', CalendarRange], ['Stuck Stretches', '/alerts', AlertTriangle]],
  ADMIN: [['Dashboard', '/dashboard', Gauge], ['Users', '/admin/users', Users], ['Companies', '/admin/companies', Building2],
    ['Packages', '/admin/packages', Route], ['Layers', '/admin/layers', Layers3],
    ['Package Assignments', '/admin/memberships', Link2], ['Archived demos', '/admin/archives', ClipboardList], ['Audit Logs', '/admin/audit', ShieldCheck]],
};

export const permissions = {
  '/dashboard': ['CONTRACTOR', 'ENGINEER', 'MANAGER', 'ADMIN'],
  '/rfis': ['CONTRACTOR', 'ENGINEER', 'MANAGER', 'ADMIN'],
  '/rfis/new': ['CONTRACTOR'],
  '/rfis/:id': ['CONTRACTOR', 'ENGINEER', 'MANAGER', 'ADMIN'],
  '/inspections': ['ENGINEER'], '/overdue': ['ENGINEER'],
  '/progress': ['MANAGER'], '/strip': ['MANAGER'], '/plans': ['MANAGER'], '/alerts': ['MANAGER'],
  '/admin/users': ['ADMIN'], '/admin/companies': ['ADMIN'], '/admin/packages': ['ADMIN'],
  '/admin/layers': ['ADMIN'], '/admin/memberships': ['ADMIN'], '/admin/audit': ['ADMIN'],
  '/admin/archives': ['ADMIN'], '/admin/archives/:id': ['ADMIN'], '/admin/archives/:id/rfis/:revision_id': ['ADMIN'],
};
