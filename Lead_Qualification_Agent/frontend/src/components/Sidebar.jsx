/**
 * Sidebar.jsx — Main navigation sidebar for the admin panel.
 */
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Users, MessageSquare, TrendingUp,
  Zap, BarChart3
} from 'lucide-react';

const navItems = [
  { to: '/', icon: <LayoutDashboard size={17} />, label: 'Dashboard', end: true },
  { to: '/leads', icon: <Users size={17} />, label: 'All Leads' },
  { to: '/escalations', icon: <Zap size={17} />, label: 'Escalations' },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon">DU</div>
        <div className="sidebar-logo-text">
          <div className="sidebar-logo-title">DigitalUdaan</div>
          <div className="sidebar-logo-subtitle">Lead Nurturing Agent</div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="sidebar-nav">
        <div className="sidebar-section-label">Navigation</div>
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              `sidebar-nav-item ${isActive ? 'active' : ''}`
            }
          >
            {item.icon}
            {item.label}
          </NavLink>
        ))}

        <div className="sidebar-section-label" style={{ marginTop: '16px' }}>
          System
        </div>
        <div className="sidebar-nav-item" style={{ cursor: 'default', opacity: 0.5 }}>
          <BarChart3 size={17} />
          Analytics (Soon)
        </div>
      </nav>

      {/* Footer */}
      <div className="sidebar-footer">
        <div className="sidebar-footer-avatar">A</div>
        <div className="sidebar-footer-info">
          <div className="sidebar-footer-name">Admin Panel</div>
          <div className="sidebar-footer-role">Admission Manager</div>
        </div>
      </div>
    </aside>
  );
}
