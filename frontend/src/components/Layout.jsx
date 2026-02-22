import { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { BookOpen, LayoutDashboard, Library, LogOut, Menu, X } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import styles from './Layout.module.css';

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const closeMenu = () => setIsMenuOpen(false);

  return (
    <div>
      <nav className={styles.navbar}>
        <div className={`container ${styles.navContainer}`}>
          <NavLink to="/" className={styles.logo} onClick={closeMenu}>
            <BookOpen size={24} />
            <span>Woordjes</span>
          </NavLink>

          <button 
            className={styles.mobileMenuBtn} 
            onClick={() => setIsMenuOpen(!isMenuOpen)}
            aria-label="Toggle menu"
          >
            {isMenuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>

          <div className={`${styles.navLinks} ${isMenuOpen ? styles.open : ''}`}>
            <NavLink 
              to="/" 
              className={({ isActive }) => `${styles.link} ${isActive ? styles.activeLink : ''}`}
              onClick={closeMenu}
              end
            >
              <LayoutDashboard size={18} />
              Dashboard
            </NavLink>
            <NavLink 
              to="/study" 
              className={({ isActive }) => `${styles.link} ${isActive ? styles.activeLink : ''}`}
              onClick={closeMenu}
            >
              <BookOpen size={18} />
              Study
            </NavLink>
            <NavLink 
              to="/words" 
              className={({ isActive }) => `${styles.link} ${isActive ? styles.activeLink : ''}`}
              onClick={closeMenu}
            >
              <Library size={18} />
              Words
            </NavLink>

            <div className={styles.userSectionMobile}>
               <button onClick={handleLogout} className={styles.logoutBtn}>
                <LogOut size={18} />
                Logout
              </button>
            </div>
          </div>

          <div className={styles.userSection}>
            <span className={styles.username}>Hi, {user?.username}</span>
            <button onClick={handleLogout} className={styles.logoutBtn} title="Logout">
              <LogOut size={20} />
            </button>
          </div>
        </div>
      </nav>

      <main className={`container ${styles.main}`}>
        <Outlet />
      </main>
    </div>
  );
}
