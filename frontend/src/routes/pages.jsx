import Dashboard from '../pages/Dashboard';
import RfiRegister from '../pages/RfiRegister';
import RfiDetails from '../pages/RfiDetails';
import CreateRfi from '../pages/contractor/CreateRfi';
import Progress from '../pages/manager/Progress';
import Strip from '../pages/manager/Strip';
import Plans from '../pages/manager/Plans';
import Monitoring from '../pages/Monitoring';
import AdminPage from '../pages/admin/AdminPage';
import Audit from '../pages/admin/Audit';
import Archives from '../pages/admin/Archives';
import ArchivePackage from '../pages/admin/ArchivePackage';
import ArchiveRfi from '../pages/admin/ArchiveRfi';
import { admin_config } from '../pages/admin/config';

export const pages = [
  ['/dashboard', <Dashboard key="dashboard" />],
  ['/rfis', <RfiRegister key="rfis" />],
  ['/rfis/new', <CreateRfi key="create" />],
  ['/rfis/:id', <RfiDetails key="detail" />],
  ['/inspections', <RfiRegister key="queue" queue />],
  ['/overdue', <Monitoring key="overdue" overdue_only />],
  ['/progress', <Progress key="progress" />],
  ['/strip', <Strip key="strip" />],
  ['/plans', <Plans key="plans" />],
  ['/alerts', <Monitoring key="alerts" />],
  ...Object.keys(admin_config).map((kind) => [`/admin/${kind}`, <AdminPage key={kind} kind={kind} />]),
  ['/admin/audit', <Audit key="audit" />],
  ['/admin/archives', <Archives key="archives" />],
  ['/admin/archives/:id', <ArchivePackage key="archive_package" />],
  ['/admin/archives/:id/rfis/:revision_id', <ArchiveRfi key="archive_rfi" />],
];
