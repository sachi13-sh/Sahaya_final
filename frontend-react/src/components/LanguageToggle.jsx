import React from 'react';
import { useApp } from '../context/AppContext';

const OPTIONS = [
  { code: 'en', label: 'English', aria: 'English' },
  { code: 'hi', label: 'हिन्दी', aria: 'Hindi' },
  { code: 'kn', label: 'ಕನ್ನಡ', aria: 'Kannada' },
];

export function LanguageToggle() {
  const { lang, setLang } = useApp();

  return (
    <div className="lang-toggle" role="group" aria-label="Language">
      {OPTIONS.map((opt, idx) => (
        <React.Fragment key={opt.code}>
          {idx > 0 && <span aria-hidden="true" style={{ color: 'var(--line)' }}>|</span>}
          <button
            type="button"
            className={`lang-btn ${lang === opt.code ? 'active' : ''}`}
            aria-pressed={lang === opt.code}
            aria-label={opt.aria}
            onClick={() => setLang(opt.code)}
          >
            {opt.label}
          </button>
        </React.Fragment>
      ))}
    </div>
  );
}
