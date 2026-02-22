import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { BookOpen, BarChart2, List, LogOut } from 'lucide-react';
import '../styles/global.css';

const Navbar = () => {
  const { user, logout } = useAuth();
  const location = useLocation();

  if (!user) return null;

  const isActive = (path) => location.pathname === path;

  return (
    <nav className="navbar">
      <div className="container flex justify-between items-center" style={{ height: 'var(--header-height)' }}>
        <Link to="/" className="flex items-center gap-2" style={{ color: 'var(--color-primary)', fontWeight: 'bold', fontSize: '1.25rem' }}>
          <BookOpen size={24} />
          <span>Woordjes</span>
        </Link>

        <div className="flex items-center gap-4">
          <Link 
            to="/" 
            className={`nav-link ${isActive('/') ? 'active' : ''}`}
          >
            Dashboard
          </Link>
          <Link 
            to="/study" 
            className={`nav-link ${isActive('/study') ? 'active' : ''}`}
          >
            Study
          </Link>
          <Link 
            to="/words" 
            className={`nav-link ${isActive('/words') ? 'active' : ''}`}
          >
            Word List
          </Link>
        </div>

        <div className="flex items-center gap-4">
          <span className="text-sm font-medium">{user.username}</span>
          <button 
            onClick={logout} 
            className="flex items-center gap-2 text-sm text-muted hover:text-primary"
            title="Logout"
          >
            <LogOut size={18} />
          </button>
        </div>
      </div>
      <style>{`
        .navbar {
          background-color: var(--color-surface);
          border-bottom: 1px solid var(--color-border);
          position: sticky;
          top: 0;
          z-index: 10;
        }
        .nav-link {
          color: var(--color-text-muted);
          font-weight: 500;
          padding: 0.5rem 0.75rem;
          border-radius: var(--radius-md);
          transition: all 0.2s;
        }
        .nav-link:hover {
          color: var(--color-primary);
          background-color: var(--color-background);
        }
        .nav-link.active {
          color: var(--color-primary);
          background-color: rgba(255, 107, 0, 0.1);
        }
      `}</style>
    </nav>
  );
};

export default Navbar;
