import { Navigate, Route, Routes } from 'react-router-dom';
import AppLayout from './components/layout/AppLayout';
import Login from './pages/auth/Login';
import NotFound from './pages/NotFound';
import ProtectedRoute from './routes/ProtectedRoute';
import { permissions } from './routes/config';
import { pages } from './routes/pages';

export default function App() {
  return <Routes><Route path="/login" element={<Login />} />
    <Route element={<ProtectedRoute />}><Route element={<AppLayout />}>
      <Route index element={<Navigate to="/dashboard" replace />} />
      {pages.map(([path, element]) => <Route key={path} path={path} element={<ProtectedRoute roles={permissions[path]}>{element}</ProtectedRoute>} />)}
      <Route path="*" element={<NotFound />} />
    </Route></Route>
  </Routes>;
}
