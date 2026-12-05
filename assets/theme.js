/* Site-wide light/dark theme toggle for Random Name List. */
(() => {
  'use strict';
  const root = document.documentElement;
  const header = document.querySelector('header .w');
  if (!header || document.getElementById('themeToggle')) return;
  const button = document.createElement('button');
  button.type = 'button';
  button.id = 'themeToggle';
  button.className = 'theme-toggle';
  button.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    try { localStorage.setItem('rnl-theme', next); } catch (_) { /* storage may be disabled */ }
    updateLabel();
  });
  function updateLabel() {
    const dark = root.dataset.theme === 'dark';
    button.textContent = dark ? '☀️ Light' : '🌙 Dark';
    button.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    button.setAttribute('aria-pressed', String(dark));
    button.title = dark ? 'Switch to light mode' : 'Switch to dark mode';
  }
  updateLabel();
  header.appendChild(button);
})();
