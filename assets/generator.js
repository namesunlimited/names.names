/* Shared generator interactions for Random Name List */
(() => {
  'use strict';
  const list = document.getElementById('list');
  if (!list) return;

  const originalItems = Array.from(list.children);
  const query = document.getElementById('q');
  const count = document.getElementById('count');
  const pick = document.getElementById('pick');
  const message = document.getElementById('msg');
  const countButtons = Array.from(document.querySelectorAll('.cnt button'));
  const letterButtons = Array.from(document.querySelectorAll('.az button'));
  const customCount = document.getElementById('customCount');
  const applyCount = document.getElementById('applyCount');
  const batchCount = document.getElementById('batchCount');
  const batchButton = document.getElementById('batch');
  const noRepeat = document.getElementById('noRepeat');
  const favToggle = document.getElementById('favToggle');
  const historyToggle = document.getElementById('historyToggle');
  const favPanel = document.getElementById('favPanel');
  const historyPanel = document.getElementById('historyPanel');
  const maxNames = originalItems.length;
  const storageKey = (kind) => `rnl:${kind}:${location.pathname}`;
  let selectedLetter = '';
  let limit = maxNames > 100 ? 100 : Infinity;
  let order = [...originalItems];
  let recentlyUsed = new Set();

  const getName = (item) => item.querySelector('b')?.textContent?.trim() || '';
  const getFilteredItems = () => {
    const search = (query?.value || '').trim().toLocaleLowerCase();
    return order.filter((item) => {
      const value = (item.dataset.n || getName(item)).toLocaleLowerCase();
      return value.includes(search) && (!selectedLetter || value.startsWith(selectedLetter));
    });
  };
  const readStorage = (kind) => {
    try {
      const value = JSON.parse(localStorage.getItem(storageKey(kind)) || '[]');
      return Array.isArray(value) ? value.filter((name) => typeof name === 'string') : [];
    } catch (_) {
      return [];
    }
  };
  const writeStorage = (kind, value) => {
    try { localStorage.setItem(storageKey(kind), JSON.stringify(value)); } catch (_) { /* storage can be unavailable */ }
  };
  let favorites = readStorage('favorites');
  let history = readStorage('history');

  const track = (eventName, details = {}) => {
    const payload = { event: eventName, ...details };
    if (Array.isArray(window.dataLayer)) window.dataLayer.push(payload);
    window.dispatchEvent(new CustomEvent('rnl:interaction', { detail: payload }));
  };
  const say = (text) => {
    if (!message) return;
    message.textContent = text;
  };
  const copyText = async (text, successText) => {
    const fallbackCopy = () => {
      const area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.position = 'absolute';
      area.style.left = '-9999px';
      document.body.appendChild(area);
      area.select();
      const copied = document.execCommand('copy');
      area.remove();
      if (!copied) throw new Error('Copy was not available');
    };
    try {
      if (navigator.clipboard && window.isSecureContext) {
        try { await navigator.clipboard.writeText(text); }
        catch (_) { fallbackCopy(); }
      } else {
        fallbackCopy();
      }
      say(successText || 'Copied');
    } catch (_) {
      say('Copy was unavailable in this browser. Select the name and copy it manually.');
    }
  };
  const downloadFile = (filename, content, type) => {
    const url = URL.createObjectURL(new Blob([content], { type }));
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  const currentVisibleNames = () => order.filter((item) => !item.hidden).map(getName);
  const setLimit = (value) => {
    limit = value === Infinity ? maxNames : Math.max(1, Math.min(maxNames, value));
    if (customCount) customCount.value = String(limit);
    countButtons.forEach((button) => {
      const buttonValue = button.dataset.n === 'all' ? maxNames : Number(button.dataset.n);
      button.setAttribute('aria-pressed', String(buttonValue === limit));
    });
    updateList();
  };
  const updateList = () => {
    const matching = getFilteredItems();
    const visibleSet = new Set(matching.slice(0, limit));
    originalItems.forEach((item) => { item.hidden = !visibleSet.has(item); });
    // Keep the list's visual order in sync with Shuffle and A-Z actions.
    order.forEach((item) => list.appendChild(item));
    const visibleCount = Math.min(matching.length, limit);
    if (count) {
      count.textContent = `Showing ${visibleCount.toLocaleString()} of ${matching.length.toLocaleString()} matching names. Select a name to copy it or save it to Favorites.`;
    }
    markSavedRows();
  };
  const markSavedRows = () => {
    list.querySelectorAll('.save-name').forEach((button) => {
      const name = getName(button.closest('li'));
      const saved = favorites.includes(name);
      button.setAttribute('aria-pressed', String(saved));
      button.setAttribute('aria-label', `${saved ? 'Remove' : 'Save'} ${name} ${saved ? 'from' : 'to'} Favorites`);
      button.textContent = saved ? '★ Saved' : '☆ Save';
    });
    if (favToggle) favToggle.textContent = `Favorites (${favorites.length})`;
    if (historyToggle) historyToggle.textContent = `Recent picks (${history.length})`;
  };
  const renderPanel = (panel, names, emptyText) => {
    if (!panel) return;
    panel.replaceChildren();
    if (!names.length) {
      const empty = document.createElement('span');
      empty.className = 'panel-empty';
      empty.textContent = emptyText;
      panel.appendChild(empty);
      return;
    }
    names.forEach((name) => {
      const item = document.createElement('span');
      item.className = 'panel-item';
      const label = document.createElement('span');
      label.textContent = name;
      const copy = document.createElement('button');
      copy.type = 'button';
      copy.textContent = 'Copy';
      copy.setAttribute('aria-label', `Copy ${name}`);
      copy.addEventListener('click', () => copyText(name, `Copied ${name}`));
      item.append(label, copy);
      if (panel === favPanel) {
        const remove = document.createElement('button');
        remove.type = 'button';
        remove.textContent = 'Remove';
        remove.setAttribute('aria-label', `Remove ${name} from Favorites`);
        remove.addEventListener('click', () => {
          favorites = favorites.filter((entry) => entry !== name);
          writeStorage('favorites', favorites);
          renderSavedPanels();
        });
        item.appendChild(remove);
      }
      panel.appendChild(item);
    });
  };
  const renderSavedPanels = () => {
    renderPanel(favPanel, favorites, 'No saved names yet.');
    renderPanel(historyPanel, history, 'No recent picks yet.');
    markSavedRows();
  };
  const toggleFavorite = (name) => {
    if (favorites.includes(name)) {
      favorites = favorites.filter((entry) => entry !== name);
      say(`Removed ${name} from Favorites`);
    } else {
      favorites = [name, ...favorites.filter((entry) => entry !== name)].slice(0, 200);
      say(`Saved ${name} to Favorites`);
    }
    writeStorage('favorites', favorites);
    renderSavedPanels();
    track('save_favorite', { list_path: location.pathname });
  };
  const rememberPick = (name) => {
    history = [name, ...history.filter((entry) => entry !== name)].slice(0, 10);
    writeStorage('history', history);
    if (noRepeat?.checked) recentlyUsed.add(name);
    renderSavedPanels();
  };
  const addPickActions = (container, name) => {
    const actions = document.createElement('span');
    actions.className = 'result-actions';
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.textContent = 'Copy';
    copy.setAttribute('aria-label', `Copy ${name}`);
    copy.addEventListener('click', () => copyText(name, `Copied ${name}`));
    const save = document.createElement('button');
    save.type = 'button';
    save.textContent = favorites.includes(name) ? '★ Saved' : '☆ Save';
    save.setAttribute('aria-pressed', String(favorites.includes(name)));
    save.setAttribute('aria-label', `${favorites.includes(name) ? 'Remove' : 'Save'} ${name} ${favorites.includes(name) ? 'from' : 'to'} Favorites`);
    save.addEventListener('click', () => {
      toggleFavorite(name);
      save.textContent = favorites.includes(name) ? '★ Saved' : '☆ Save';
      save.setAttribute('aria-pressed', String(favorites.includes(name)));
      save.setAttribute('aria-label', `${favorites.includes(name) ? 'Remove' : 'Save'} ${name} ${favorites.includes(name) ? 'from' : 'to'} Favorites`);
    });
    actions.append(copy, save);
    container.appendChild(actions);
  };
  const showPicks = (names, title) => {
    if (!pick) return;
    pick.replaceChildren();
    pick.style.display = 'block';
    const heading = document.createElement('small');
    heading.textContent = title;
    pick.appendChild(heading);
    if (names.length === 1) {
      const row = document.createElement('div');
      row.className = 'pick-result';
      const strong = document.createElement('strong');
      strong.textContent = names[0];
      row.appendChild(strong);
      addPickActions(row, names[0]);
      pick.appendChild(row);
      return;
    }
    const ordered = document.createElement('ol');
    ordered.className = 'batch-results';
    names.forEach((name) => {
      const li = document.createElement('li');
      li.append(document.createTextNode(name));
      addPickActions(li, name);
      ordered.appendChild(li);
    });
    pick.appendChild(ordered);
  };
  const chooseRandom = (pool) => {
    if (!pool.length) return null;
    let candidates = pool;
    if (noRepeat?.checked) {
      candidates = pool.filter((item) => !recentlyUsed.has(getName(item)));
      if (!candidates.length) {
        recentlyUsed.clear();
        candidates = pool;
        say('All matching names were used. The no-repeat cycle has restarted.');
      }
    }
    const chosen = candidates[Math.floor(Math.random() * candidates.length)];
    const name = getName(chosen);
    rememberPick(name);
    return name;
  };

  query?.addEventListener('input', () => {
    updateList();
    track('name_search', { list_path: location.pathname, has_query: Boolean(query.value.trim()) });
  });
  countButtons.forEach((button) => {
    button.addEventListener('click', () => {
      setLimit(button.dataset.n === 'all' ? Infinity : Number(button.dataset.n));
    });
  });
  letterButtons.forEach((button) => {
    button.addEventListener('click', () => {
      const alreadySelected = button.getAttribute('aria-pressed') === 'true';
      letterButtons.forEach((other) => other.setAttribute('aria-pressed', 'false'));
      selectedLetter = alreadySelected ? '' : button.dataset.l;
      button.setAttribute('aria-pressed', String(!alreadySelected));
      updateList();
      track('letter_filter', { list_path: location.pathname, letter: selectedLetter || 'all' });
    });
  });
  applyCount?.addEventListener('click', () => {
    const value = Number.parseInt(customCount?.value || '', 10);
    if (!Number.isFinite(value) || value < 1) {
      say('Enter a number greater than zero.');
      customCount?.focus();
      return;
    }
    setLimit(Math.min(value, maxNames));
    say(`Showing up to ${Math.min(value, maxNames).toLocaleString()} names`);
  });
  customCount?.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') applyCount?.click();
  });
  document.getElementById('shuf')?.addEventListener('click', () => {
    for (let i = order.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }
    updateList();
    track('shuffle_names', { list_path: location.pathname });
  });
  document.getElementById('srt')?.addEventListener('click', () => {
    order = [...originalItems].sort((a, b) => getName(a).localeCompare(getName(b)));
    updateList();
  });
  document.getElementById('cp')?.addEventListener('click', () => {
    const names = currentVisibleNames();
    if (!names.length) { say('No matching names to copy.'); return; }
    copyText(names.join('\n'), `Copied ${names.length.toLocaleString()} names`);
    track('copy_names', { list_path: location.pathname, count: names.length });
  });
  const txt = document.getElementById('dl');
  txt?.addEventListener('click', () => {
    const names = currentVisibleNames();
    if (!names.length) { say('No matching names to download.'); return; }
    downloadFile('random-name-list.txt', names.join('\n'), 'text/plain;charset=utf-8');
    say(`Downloaded ${names.length.toLocaleString()} names as TXT`);
    track('download_names', { list_path: location.pathname, format: 'txt', count: names.length });
  });
  document.getElementById('csv')?.addEventListener('click', () => {
    const names = currentVisibleNames();
    if (!names.length) { say('No matching names to download.'); return; }
    const csv = ['Name', ...names].map((value) => `"${String(value).replace(/"/g, '""')}"`).join('\r\n');
    downloadFile('random-name-list.csv', '\uFEFF' + csv, 'text/csv;charset=utf-8');
    say(`Downloaded ${names.length.toLocaleString()} names as CSV`);
    track('download_names', { list_path: location.pathname, format: 'csv', count: names.length });
  });
  document.getElementById('json')?.addEventListener('click', () => {
    const names = currentVisibleNames();
    if (!names.length) { say('No matching names to download.'); return; }
    downloadFile('random-name-list.json', JSON.stringify(names, null, 2), 'application/json;charset=utf-8');
    say(`Downloaded ${names.length.toLocaleString()} names as JSON`);
    track('download_names', { list_path: location.pathname, format: 'json', count: names.length });
  });
  document.getElementById('rnd')?.addEventListener('click', () => {
    const pool = getFilteredItems();
    if (!pool.length) {
      if (pick) {
        pick.replaceChildren();
        pick.style.display = 'block';
        const empty = document.createElement('div');
        empty.className = 'empty';
        empty.textContent = 'No matching names found. Change your search or letter filter and try again.';
        pick.appendChild(empty);
      }
      say('No matching names found.');
      track('random_pick_empty', { list_path: location.pathname });
      return;
    }
    const name = chooseRandom(pool);
    if (!name) return;
    showPicks([name], 'Your random name');
    track('random_pick', { list_path: location.pathname });
  });
  batchButton?.addEventListener('click', () => {
    const pool = getFilteredItems();
    if (!pool.length) {
      say('No matching names found. Change your search or letter filter.');
      return;
    }
    const requested = Math.max(1, Math.min(20, Number.parseInt(batchCount?.value || '5', 10) || 5));
    let candidates = [...pool];
    if (noRepeat?.checked) {
      candidates = candidates.filter((item) => !recentlyUsed.has(getName(item)));
      if (!candidates.length) recentlyUsed.clear();
      candidates = candidates.filter((item) => !recentlyUsed.has(getName(item)));
    }
    for (let i = candidates.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [candidates[i], candidates[j]] = [candidates[j], candidates[i]];
    }
    const selected = candidates.slice(0, Math.min(requested, candidates.length)).map(getName);
    selected.forEach(rememberPick);
    showPicks(selected, `Your ${selected.length} random name${selected.length === 1 ? '' : 's'}`);
    say(`Generated ${selected.length} unique names`);
    track('random_batch', { list_path: location.pathname, count: selected.length });
  });
  list.addEventListener('click', (event) => {
    const saveButton = event.target.closest('.save-name');
    if (saveButton) {
      const row = saveButton.closest('li');
      if (row) toggleFavorite(getName(row));
      return;
    }
    const copyButton = event.target.closest('.name-copy');
    if (copyButton) {
      const row = copyButton.closest('li');
      if (!row) return;
      const name = getName(row);
      copyText(name, `Copied ${name}`);
      track('copy_name', { list_path: location.pathname });
    }
  });
  favToggle?.addEventListener('click', () => {
    if (favPanel) favPanel.hidden = !favPanel.hidden;
    if (favPanel) favToggle.setAttribute('aria-expanded', String(!favPanel.hidden));
  });
  historyToggle?.addEventListener('click', () => {
    if (historyPanel) historyPanel.hidden = !historyPanel.hidden;
    if (historyPanel) historyToggle.setAttribute('aria-expanded', String(!historyPanel.hidden));
  });

  markSavedRows();
  renderSavedPanels();
  setLimit(limit);
})();
