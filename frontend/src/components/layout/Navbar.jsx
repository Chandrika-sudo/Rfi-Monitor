import { LogOut, Menu } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { roles } from '../../utils/status';
import Button from '../common/Button';

export default function Navbar({ on_menu }) {
  const { user, logout } = useAuth();
  return <header className="navbar"><div className="flex items-center gap-3">
    <button className="menu-toggle" aria-label="Open navigation" onClick={on_menu}><Menu size={22} /></button>
    <span className="workspace-title">Inspection & progress workspace</span></div>
    <div className="user-controls"><div><strong>{user.username}</strong><span>{roles[user.role]}</span></div>
      <Button variant="secondary" onClick={logout}><LogOut size={16} /><span>Logout</span></Button></div>
  </header>;
}
