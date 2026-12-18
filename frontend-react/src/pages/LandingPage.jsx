import React from 'react';
import { Link } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { AppShell } from '../components/AppShell';
import { HeroScene, HERO } from '../theme/illustration';

export function LandingPage() {
  const { t, session } = useApp();
  const headline = t.heroHeadlines[HERO] || t.heroHeadlines.together;
  const isAuthenticated = Boolean(session?.token && session?.user);

  return (
    <AppShell showHeroScene>
      <section className="landing-grid step-fade">
        <h1 className="type-hero">{headline}</h1>

        <p style={{ color: 'var(--ink)', maxWidth: 520 }}>{t.heroBody}</p>

        <div className="landing-actions">
          <Link to={isAuthenticated ? '/finder' : '/login'} className="btn-primary">
            {isAuthenticated ? t.heroBegin : 'Sign in / Register to Get Support'}
          </Link>
          <Link to={isAuthenticated ? '/directory' : '/login'} className="btn-secondary">
            {isAuthenticated ? t.heroDirectory : 'Sign in to Browse Directory'}
          </Link>
          <Link to={isAuthenticated ? '/chat' : '/login'} className="btn-ghost">
            {t.navChat}
          </Link>
        </div>

        <HeroScene variant={HERO} mode="mobile" />

        <div className="landing-bottom-danger">
          <a href="tel:112">{t.dangerCall112}</a>
        </div>
      </section>
    </AppShell>
  );
}
