const form = document.querySelector('[data-filter-form]');

if (form) {
  const grid = document.querySelector('[data-grid]');
  const status = document.querySelector('#catalog-status');
  const empty = document.querySelector('[data-empty]');
  const reset = document.querySelector('[data-reset]');
  const clear = document.querySelector('[data-clear]');
  const query = form.elements.q;
  const order = form.elements.sort;
  const sdk = form.elements.sdk;
  const sim = form.elements.sim;
  const chips = [...form.querySelectorAll('[data-category-filter]')];
  const categories = new Set(chips.map(chip => chip.dataset.categoryFilter));
  const collator = new Intl.Collator(['zh-CN', 'en'], { numeric: true, sensitivity: 'base' });
  const normalize = value => value.normalize('NFKC').toLocaleLowerCase().trim();
  const robots = [...grid.querySelectorAll('[data-robot]')].map(element => {
    const { category, date, name, search, kinds } = element.dataset;
    return { element, category, date, name, search: normalize(search), kinds: kinds.split(' ') };
  });
  let category = '';
  let currentSort = '';
  let statusTimer;

  function readUrl() {
    const url = new URL(location.href);
    const requested = url.searchParams.get('category');
    category = categories.has(requested) ? requested : '';
    query.value = url.searchParams.get('q') || '';
    order.value = ['new', 'name'].includes(url.searchParams.get('sort')) ? url.searchParams.get('sort') : '';
    sdk.checked = url.searchParams.get('sdk') === '1';
    sim.checked = url.searchParams.get('sim') === '1';
  }

  function writeUrl(replace) {
    const url = new URL(location.href);
    const filters = {
      category, q: query.value.trim(), sort: order.value,
      sdk: sdk.checked ? '1' : '', sim: sim.checked ? '1' : '',
    };
    for (const [key, value] of Object.entries(filters)) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    if (url.href === location.href) return;
    if (replace) history.replaceState(null, '', url);
    else history.pushState(null, '', url);
  }

  function render(delayedAnnouncement = false) {
    const words = normalize(query.value).split(/\s+/).filter(Boolean);
    const filterSet = Boolean(category || words.length || sdk.checked || sim.checked || order.value);
    let count = 0;
    for (const chip of chips) {
      chip.setAttribute('aria-pressed', String(chip.dataset.categoryFilter === category));
    }
    for (const robot of robots) {
      const matches = (!category || robot.category === category)
        && words.every(word => robot.search.includes(word))
        && (!sdk.checked || robot.kinds.includes('SDK'))
        && (!sim.checked || robot.kinds.includes('仿真'));
      robot.element.hidden = !matches;
      if (matches) count++;
    }

    if (currentSort !== order.value) {
      const arranged = [...robots];
      if (order.value === 'new') {
        arranged.sort((a, b) => b.date.localeCompare(a.date) || collator.compare(a.name, b.name));
      } else if (order.value === 'name') {
        arranged.sort((a, b) => collator.compare(a.name, b.name));
      }
      grid.append(...arranged.map(robot => robot.element));
      currentSort = order.value;
    }

    clearTimeout(statusTimer);
    const announce = () => {
      status.textContent = filterSet ? '显示 ' + count + ' / ' + robots.length + ' 个平台' : '共 ' + robots.length + ' 个平台';
    };
    if (delayedAnnouncement) statusTimer = setTimeout(announce, 180);
    else announce();
    reset.hidden = !filterSet;
    empty.hidden = count > 0;
  }

  function resetFilters() {
    form.reset();
    category = '';
    writeUrl(false);
    render();
    query.focus();
  }

  for (const chip of chips) {
    chip.addEventListener('click', () => {
      category = chip.dataset.categoryFilter;
      writeUrl(false);
      render();
    });
  }

  query.addEventListener('input', () => {
    writeUrl(true);
    render(true);
  });
  for (const control of [order, sdk, sim]) {
    control.addEventListener('change', () => {
      writeUrl(false);
      render();
    });
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    writeUrl(false);
    render();
  });
  for (const button of [reset, clear]) button.addEventListener('click', resetFilters);
  addEventListener('popstate', () => { readUrl(); render(); });
  readUrl();
  render();
}

const modelSection = document.querySelector('[data-model-specs]');
const modelSelect = modelSection?.querySelector('[data-model-select]');

if (modelSelect) {
  const panels = new Map([...modelSection.querySelectorAll('[data-model-panel]')]
    .map(panel => [panel.dataset.modelPanel, panel]));
  const firstModel = modelSelect.options[0].value;

  function showModel(value) {
    const current = panels.has(value) ? value : firstModel;
    modelSelect.value = current;
    for (const [key, panel] of panels) {
      panel.hidden = key !== current;
    }
  }

  function showModelFromUrl() {
    showModel(new URL(location.href).searchParams.get('model'));
  }

  modelSelect.addEventListener('change', () => {
    const url = new URL(location.href);
    if (modelSelect.value === firstModel) url.searchParams.delete('model');
    else url.searchParams.set('model', modelSelect.value);
    history.replaceState(history.state, '', url);
    showModel(modelSelect.value);
  });
  addEventListener('popstate', showModelFromUrl);
  showModelFromUrl();
  modelSection.querySelector('[data-model-controls]').hidden = false;
}
