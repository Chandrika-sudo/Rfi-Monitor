import { Navigate, Outlet, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute({ roles, children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) return <div className="panel p-6" role="alert">
    <h1>Access restricted</h1><p>Your role does not have access to this page.</p><Link className="text-link" to="/dashboard">Return to dashboard</Link>
  </div>;
  return children || <Outlet />;
}
