import React from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { LanguageToggle } from './LanguageToggle';
import { SafeExit } from './SafeExit';
import { HeroScene, HERO } from '../theme/illustration';

export function AppShell({ children, showHeroScene = false }) {
  const { t, session, logoutSession, toastMessage } = useApp();
  const location = useLocation();
  const navigate = useNavigate();

  const handleSignOut = () => {
    logoutSession();
    navigate('/');
  };

  return (
    <div className="app-shell">
      <header className="sc-header">
        <div className="sc-header-inner">
          <Link to="/" className="sc-wordmark" aria-label="Sahaya Home">
            {t.brand}
          </Link>

          <div className="sc-nav-group">
            <nav className="sc-nav-links" aria-label="Primary">
              <NavLink to="/finder" className={({ isActive }) => (isActive ? 'active' : '')}>
                {t.navFinder}
              </NavLink>
              <NavLink to="/chat" className={({ isActive }) => (isActive ? 'active' : '')}>
                {t.navChat}
              </NavLink>
              <NavLink to="/directory" className={({ isActive }) => (isActive ? 'active' : '')}>
                {t.navDirectory}
              </NavLink>
              {session?.user ? (
                <>
                  {session.user.role === 'admin' && (
                    <NavLink to="/admin" className={({ isActive }) => (isActive ? 'active' : '')}>
                      {t.navAdmin}
                    </NavLink>
                  )}
                  <button type="button" className="btn-ghost" onClick={handleSignOut}>
                    {t.navLogout}
                  </button>
                </>
              ) : (
                location.pathname !== '/' && (
                  <NavLink to="/login" className={({ isActive }) => (isActive ? 'active' : '')}>
                    {t.navLogin}
                  </NavLink>
                )
              )}
            </nav>

            <LanguageToggle />
            <SafeExit />
          </div>
        </div>
      </header>

      <main className="app-main">{children}</main>

      {showHeroScene && <HeroScene variant={HERO} mode="desktop" />}

      {toastMessage && (
        <div className="sc-toast" role="status" aria-live="polite">
          {toastMessage}
        </div>
      )}

      <footer className="sc-footer">
        <div style={{ maxWidth: 1200, margin: '0 auto' }}>
          <p>{t.footerNote}</p>
        </div>
      </footer>
    </div>
  );
}
