'use strict';

(function () {
  const root = document.documentElement;
  const body = document.body;

  const menuBtn = document.getElementById('menu-toggle');
  const nav = document.getElementById('primary-nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', String(open));
    });
    nav.addEventListener('click', (e) => {
      if (e.target.matches('a')) {
        nav.classList.remove('open');
        menuBtn.setAttribute('aria-expanded', 'false');
      }
    });
  }

  let size = parseInt(getComputedStyle(root).getPropertyValue('--base'), 10) || 16;
  const setFont = (delta) => {
    size = Math.max(14, Math.min(22, size + delta));
    root.style.setProperty('--base', `${size}px`);
    localStorage.setItem('bc-font', String(size));
  };
  document.getElementById('font-plus')?.addEventListener('click', () => setFont(1));
  document.getElementById('font-minus')?.addEventListener('click', () => setFont(-1));
  const savedFont = localStorage.getItem('bc-font');
  if (savedFont) {
    size = Number(savedFont);
    root.style.setProperty('--base', `${size}px`);
  }

  const contrastBtn = document.getElementById('contrast-toggle');
  const applyContrast = (on) => {
    body.classList.toggle('high-contrast', on);
    contrastBtn?.setAttribute('aria-pressed', String(on));
    localStorage.setItem('bc-contrast', on ? '1' : '0');
  };
  contrastBtn?.addEventListener('click', () => applyContrast(!body.classList.contains('high-contrast')));
  if (localStorage.getItem('bc-contrast') === '1') applyContrast(true);

  const motionBtn = document.getElementById('motion-toggle');
  const applyMotion = (on) => {
    body.classList.toggle('reduce-motion', on);
    motionBtn?.setAttribute('aria-pressed', String(on));
    localStorage.setItem('bc-motion', on ? '1' : '0');
  };
  motionBtn?.addEventListener('click', () => applyMotion(!body.classList.contains('reduce-motion')));
  if (
    localStorage.getItem('bc-motion') === '1' ||
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  ) {
    applyMotion(true);
  }
})();
