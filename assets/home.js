/* Homepage country search */
(() => {
  'use strict';
  const input = document.getElementById('cs');
  const cards = Array.from(document.querySelectorAll('#cg .card'));
  const message = document.getElementById('cn');
  if (!input || !message) return;
  cards.forEach((card) => {
    card.addEventListener('click', () => {
      if (Array.isArray(window.dataLayer)) {
        window.dataLayer.push({ event: 'country_open', country: card.querySelector('b')?.textContent?.trim() || '' });
      }
    });
  });
  input.addEventListener('input', () => {
    const term = input.value.trim().toLocaleLowerCase();
    let visible = 0;
    cards.forEach((card) => {
      const matches = card.textContent.toLocaleLowerCase().includes(term);
      card.hidden = !matches;
      if (matches) visible += 1;
    });
    message.hidden = visible > 0;
    message.textContent = visible ? `${visible} ${visible === 1 ? 'country' : 'countries'} found.` : 'No country found. Try another spelling.';
  });
})();
