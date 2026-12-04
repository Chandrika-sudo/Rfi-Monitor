import { useAuth } from '../context/AuthContext';
import WorkDashboard from './WorkDashboard';
import ManagerDashboard from './manager/ManagerDashboard';
import AdminDashboard from './admin/AdminDashboard';

export default function Dashboard() {
  const { user } = useAuth();
  if (user.role === 'MANAGER') return <ManagerDashboard />;
  if (user.role === 'ADMIN') return <AdminDashboard />;
  return <WorkDashboard />;
}
