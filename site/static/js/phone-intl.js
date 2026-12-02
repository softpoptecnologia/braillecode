'use strict';

/**
 * Telefone internacional com bandeira + máscara por país.
 * Preenche o input name=phone com E.164 (+DDI + dígitos nacionais).
 */
(function () {
  const COUNTRIES = [
    { iso: 'BR', dial: '55', flag: '🇧🇷', name: 'Brasil', mask: '(##) #####-####', altMask: '(##) ####-####', len: [10, 11] },
    { iso: 'US', dial: '1', flag: '🇺🇸', name: 'United States', mask: '(###) ###-####', len: [10] },
    { iso: 'CA', dial: '1', flag: '🇨🇦', name: 'Canada', mask: '(###) ###-####', len: [10] },
    { iso: 'MX', dial: '52', flag: '🇲🇽', name: 'México', mask: '## #### ####', len: [10, 11] },
    { iso: 'AR', dial: '54', flag: '🇦🇷', name: 'Argentina', mask: '## ####-####', len: [10, 11] },
    { iso: 'CL', dial: '56', flag: '🇨🇱', name: 'Chile', mask: '# #### ####', len: [9] },
    { iso: 'CO', dial: '57', flag: '🇨🇴', name: 'Colombia', mask: '### ### ####', len: [10] },
    { iso: 'PE', dial: '51', flag: '🇵🇪', name: 'Perú', mask: '### ### ###', len: [9] },
    { iso: 'UY', dial: '598', flag: '🇺🇾', name: 'Uruguay', mask: '#### ####', len: [8] },
    { iso: 'PY', dial: '595', flag: '🇵🇾', name: 'Paraguay', mask: '### ######', len: [9] },
    { iso: 'BO', dial: '591', flag: '🇧🇴', name: 'Bolivia', mask: '# ### ####', len: [8] },
    { iso: 'PT', dial: '351', flag: '🇵🇹', name: 'Portugal', mask: '### ### ###', len: [9] },
    { iso: 'ES', dial: '34', flag: '🇪🇸', name: 'España', mask: '### ## ## ##', len: [9] },
    { iso: 'FR', dial: '33', flag: '🇫🇷', name: 'France', mask: '# ## ## ## ##', len: [9] },
    { iso: 'GB', dial: '44', flag: '🇬🇧', name: 'United Kingdom', mask: '#### ######', len: [10, 11] },
    { iso: 'DE', dial: '49', flag: '🇩🇪', name: 'Deutschland', mask: '#### #######', len: [10, 11] },
    { iso: 'IT', dial: '39', flag: '🇮🇹', name: 'Italia', mask: '### #######', len: [9, 10] },
    { iso: 'RU', dial: '7', flag: '🇷🇺', name: 'Россия', mask: '(###) ###-##-##', len: [10] },
    { iso: 'CN', dial: '86', flag: '🇨🇳', name: '中国', mask: '### #### ####', len: [11] },
    { iso: 'JP', dial: '81', flag: '🇯🇵', name: '日本', mask: '##-####-####', len: [10] },
    { iso: 'IN', dial: '91', flag: '🇮🇳', name: 'India', mask: '##### #####', len: [10] },
    { iso: 'AU', dial: '61', flag: '🇦🇺', name: 'Australia', mask: '### ### ###', len: [9] },
    { iso: 'AO', dial: '244', flag: '🇦🇴', name: 'Angola', mask: '### ### ###', len: [9] },
    { iso: 'MZ', dial: '258', flag: '🇲🇿', name: 'Moçambique', mask: '## ### ####', len: [9] },
    { iso: 'CV', dial: '238', flag: '🇨🇻', name: 'Cabo Verde', mask: '### ## ##', len: [7] },
    { iso: 'ZA', dial: '27', flag: '🇿🇦', name: 'South Africa', mask: '## ### ####', len: [9] },
  ];

  const LANG_DEFAULT = {
    'pt-br': 'BR',
    pt: 'BR',
    en: 'US',
    es: 'ES',
    fr: 'FR',
    ru: 'RU',
    'zh-hans': 'CN',
    zh: 'CN',
    yrl: 'BR',
  };

  const digitsOnly = (value) => String(value || '').replace(/\D/g, '');

  const applyPattern = (digits, pattern) => {
    let i = 0;
    let out = '';
    for (const ch of pattern) {
      if (i >= digits.length) break;
      if (ch === '#') {
        out += digits[i];
        i += 1;
      } else {
        out += ch;
      }
    }
    if (i < digits.length) out += digits.slice(i);
    return out;
  };

  const formatNational = (country, rawDigits) => {
    const max = Math.max(...country.len);
    let digits = digitsOnly(rawDigits).slice(0, max);
    // Brasil: celular 11 dígitos usa máscara longa; fixo 10 usa curta
    if (country.iso === 'BR' && country.altMask && digits.length <= 10) {
      return applyPattern(digits, country.altMask);
    }
    return applyPattern(digits, country.mask);
  };

  const placeholderFromMask = (country) => {
    if (country.iso === 'BR') return '(00) 00000-0000';
    return country.mask.replace(/#/g, '0');
  };

  const findCountry = (iso) => COUNTRIES.find((c) => c.iso === iso) || COUNTRIES[0];

  const defaultIso = () => {
    const lang = (document.documentElement.lang || 'pt-br').toLowerCase();
    return LANG_DEFAULT[lang] || LANG_DEFAULT[lang.split('-')[0]] || 'BR';
  };

  const parseExisting = (value) => {
    const raw = digitsOnly(value);
    if (!raw) return { iso: defaultIso(), national: '' };
    // Tenta casar DDI do maior para o menor
    const sorted = [...COUNTRIES].sort((a, b) => b.dial.length - a.dial.length);
    for (const c of sorted) {
      if (raw.startsWith(c.dial)) {
        const national = raw.slice(c.dial.length);
        if (national.length >= Math.min(...c.len) - 1) {
          return { iso: c.iso, national };
        }
      }
    }
    return { iso: defaultIso(), national: raw };
  };

  const initWidget = (wrap) => {
    const hidden = wrap.querySelector('input[type="hidden"][name="phone"]');
    const visible = wrap.querySelector('.phone-intl__number');
    const select = wrap.querySelector('.phone-intl__country');
    const flagEl = wrap.querySelector('.phone-intl__flag');
    if (!hidden || !visible || !select) return;

    COUNTRIES.forEach((c) => {
      const opt = document.createElement('option');
      opt.value = c.iso;
      opt.textContent = `${c.flag} +${c.dial} ${c.name}`;
      opt.dataset.dial = c.dial;
      select.appendChild(opt);
    });

    const parsed = parseExisting(hidden.value || visible.value);
    select.value = parsed.iso;
    let country = findCountry(select.value);

    const sync = () => {
      country = findCountry(select.value);
      if (flagEl) flagEl.textContent = country.flag;
      visible.placeholder = placeholderFromMask(country);
      visible.value = formatNational(country, visible.value);
      const national = digitsOnly(visible.value);
      hidden.value = national ? `+${country.dial}${national}` : '';
      select.setAttribute('aria-label', `${country.flag} +${country.dial}`);
    };

    visible.value = formatNational(country, parsed.national);
    sync();

    select.addEventListener('change', () => {
      visible.value = '';
      sync();
      visible.focus();
    });
    visible.addEventListener('input', sync);
    visible.addEventListener('blur', sync);

    const form = wrap.closest('form');
    form?.addEventListener('submit', sync);
  };

  document.querySelectorAll('[data-phone-intl]').forEach(initWidget);
})();
