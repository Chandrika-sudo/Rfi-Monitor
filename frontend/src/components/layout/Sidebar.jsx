import { NavLink } from 'react-router-dom';
import { Route } from 'lucide-react';
import { navigation } from '../../routes/config';
import { useAuth } from '../../context/AuthContext';

export default function Sidebar({ open, on_close }) {
  const { user } = useAuth();
  return <>
    {open && <button className="sidebar-scrim" aria-label="Close navigation" onClick={on_close} />}
    <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>
      <div className="brand"><Route size={24} /><div><strong>InfraTrack</strong><span>Road construction monitoring</span></div></div>
      <p className="nav-label">Workspace</p>
      <nav aria-label="Main navigation">{navigation[user.role].map(([label, path, Icon]) =>
        <NavLink key={path} to={path} end onClick={on_close} className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
          <Icon size={18} aria-hidden="true" /><span>{label}</span>
        </NavLink>)}</nav>
      <div className="sidebar-footer">Inspection records & approved progress</div>
    </aside>
  </>;
}
