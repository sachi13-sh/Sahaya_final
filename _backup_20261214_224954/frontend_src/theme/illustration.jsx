import React from 'react';

// Change this single constant to swap the scene across the entire site:
// 'together' | 'safe-door' | 'generations'
export const HERO = 'together';

const VARIANT_FILES = {
  together: '/illustrations/hero-together.svg',
  'safe-door': '/illustrations/hero-safe-door.svg',
  generations: '/illustrations/hero-generations.svg',
};

export function HeroScene({ variant = HERO, mode = 'desktop' }) {
  const src = VARIANT_FILES[variant] || VARIANT_FILES.together;
  const className = mode === 'mobile' ? 'hero-scene-mobile' : 'hero-scene-desktop';

  return (
    <div className={className} aria-hidden="true">
      <img src={src} alt="" />
    </div>
  );
}
