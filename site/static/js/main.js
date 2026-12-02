'use strict';

(function () {
  const root = document.documentElement;
  const body = document.body;

  const langSelect = document.querySelector('[data-lang-switch]');
  if (langSelect) {
    langSelect.addEventListener('change', () => {
      const lang = langSelect.value;
      const next = langSelect.getAttribute('data-next') || window.location.pathname;
      window.location.href = `/idioma/${encodeURIComponent(lang)}/?next=${encodeURIComponent(next)}`;
    });
  }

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

  const BRAILLE_PATTERNS = {
    inicio: [1, 0, 0, 0, 0, 0],
    acordar: [1, 0, 0, 0, 0, 1],
    vestir: [1, 1, 0, 0, 0, 0],
    cafe: [1, 0, 0, 1, 0, 0],
    escola: [1, 0, 1, 0, 0, 0],
    se: [0, 1, 1, 0, 1, 0],
    a: [1, 0, 0, 0, 0, 0],
    b: [1, 1, 0, 0, 0, 0],
    c: [1, 0, 0, 1, 0, 0],
    print: [1, 1, 1, 0, 0, 0],
    equal: [0, 0, 1, 0, 0, 1],
  };

  document.querySelectorAll('.bc-cell[data-pattern]').forEach((cell) => {
    if (cell.dataset.ready) return;
    const bits = BRAILLE_PATTERNS[cell.dataset.pattern] || [0, 0, 0, 0, 0, 0];
    cell.innerHTML = bits
      .map((on, i) => `<span class="bc-dot${on ? ' is-on' : ''}" data-dot="${i + 1}"></span>`)
      .join('');
    cell.dataset.ready = '1';
  });

  const onlyDigits = (value) => String(value || '').replace(/\D/g, '');

  const applyMask = (input) => {
    const type = input.getAttribute('data-mask');
    if (!type) return;
    if (type === 'digits') {
      input.value = onlyDigits(input.value).slice(0, 6);
    }
  };

  document.querySelectorAll('[data-mask]').forEach((input) => {
    applyMask(input);
    input.addEventListener('input', () => applyMask(input));
    input.addEventListener('blur', () => applyMask(input));
  });
})();
