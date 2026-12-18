import React, { createContext, useContext, useEffect, useState, useCallback, useRef } from 'react';
import { TRANSLATIONS } from '../i18n/translations';
import { getStoredSession, saveStoredSession, clearStoredSession } from '../api/client';

const LANG_KEY = 'Sahaya_lang';
const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [lang, setLangState] = useState(() => {
    const saved = localStorage.getItem(LANG_KEY);
    return saved && ['en', 'hi', 'kn'].includes(saved) ? saved : 'en';
  });
  const [session, setSession] = useState(() => getStoredSession());
  const [toastMessage, setToastMessage] = useState('');
  const lastEscRef = useRef(0);

  const setLang = useCallback((nextLang) => {
    if (!['en', 'hi', 'kn'].includes(nextLang)) return;
    setLangState(nextLang);
    localStorage.setItem(LANG_KEY, nextLang);
  }, []);

  useEffect(() => {
    document.documentElement.lang = lang;
    document.title = 'Sahaya';
  }, [lang]);

  const triggerSafeExit = useCallback(() => {
    const preservedLang = localStorage.getItem(LANG_KEY);
    clearStoredSession();
    sessionStorage.clear();
    Object.keys(localStorage).forEach((k) => {
      if (k !== LANG_KEY) localStorage.removeItem(k);
    });
    if (preservedLang) localStorage.setItem(LANG_KEY, preservedLang);
    setSession(null);
    window.location.replace('https://www.google.com');
  }, []);

  // Escape pressed twice triggers Safe Exit
  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.key === 'Escape') {
        const now = Date.now();
        if (now - lastEscRef.current < 700) {
          triggerSafeExit();
        }
        lastEscRef.current = now;
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [triggerSafeExit]);

  const loginSession = useCallback((token, user) => {
    saveStoredSession(token, user);
    setSession({ token, user });
  }, []);

  const logoutSession = useCallback(() => {
    clearStoredSession();
    setSession(null);
  }, []);

  const showToast = useCallback((msg) => {
    setToastMessage(msg);
  }, []);

  useEffect(() => {
    if (!toastMessage) return;
    const timer = setTimeout(() => setToastMessage(''), 3200);
    return () => clearTimeout(timer);
  }, [toastMessage]);

  const t = TRANSLATIONS[lang] || TRANSLATIONS.en;

  return (
    <AppContext.Provider
      value={{
        lang,
        setLang,
        t,
        session,
        loginSession,
        logoutSession,
        triggerSafeExit,
        toastMessage,
        showToast,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
