const printControl = document.querySelector('#print');
if (printControl) {
  printControl.hidden = false;
  printControl.addEventListener('click', () => window.print());
}

function readState() {
  const params = new URLSearchParams(location.search);
  return {
    topic: params.get('topic') || 'all',
    view: params.get('view') === 'list' ? 'list' : 'grid',
    q: params.get('q') || '',
  };
}

function writeState({ topic, view, q }, params = new URLSearchParams()) {
  for (const [key, value] of [['topic', topic === 'all' ? '' : topic],
                             ['view', view === 'grid' ? '' : view], ['q', q.trim()]]) {
    if (value) params.set(key, value);
    else params.delete(key);
  }
  return params.toString();
}

function connectBackLink(back) {
  const suffix = writeState(readState());
  const referrer = document.referrer && new URL(document.referrer);
  const home = new URL(back.href);
  const fromHome = referrer && referrer.origin === location.origin && referrer.pathname === home.pathname;
  if (!suffix && !fromHome) return;

  const slug = location.pathname.split('/work/')[1].split('/')[0];
  home.search = suffix;
  home.hash = 'project-' + slug;
  back.href = home;
  const label = document.documentElement.lang === 'en' ? 'Back to work' : '返回项目列表';
  back.replaceChildren(back.querySelector('svg'), label);
  document.querySelector('.lang').search = suffix;
}

function normalize(value) {
  return value.normalize('NFKC').toLowerCase().trim().replace(/\s+/g, ' ');
}

function setupGallery(gallery) {
  const filters = [...document.querySelectorAll('[data-filter]')];
  const modes = document.querySelectorAll('[data-mode]');
  const search = document.querySelector('#find input');
  const toggle = document.querySelector('#search-button');
  const count = document.querySelector('#count');
  const empty = document.querySelector('#empty');
  const lang = document.querySelector('.lang');
  const cards = [...gallery.children].map(card => ({
    card,
    tools: card.querySelector('.tools'),
    text: normalize(card.textContent + ' ' + card.dataset.alternate),
  }));
  let state;

  function render() {
    const { topic, view, q } = state;
    gallery.classList.toggle('list', view === 'list');
    for (const button of modes) button.setAttribute('aria-pressed', button.dataset.mode === view);
    for (const button of filters) button.setAttribute('aria-pressed', button.dataset.filter === topic);

    const suffix = writeState(state);
    const term = normalize(q);
    let matches = 0;
    for (const { card, text, tools } of cards) {
      card.hidden = (topic !== 'all' && topic !== card.dataset.category) || !text.includes(term);
      if (card.hidden) continue;
      matches++;
      tools.hidden = !term;
      card.search = suffix;
    }
    count.textContent = matches;
    empty.hidden = matches > 0;
    lang.search = suffix;
    lang.hash = location.hash;
  }

  function showSearch(open) {
    search.parentElement.hidden = !open;
    toggle.setAttribute('aria-expanded', open);
  }

  function restore() {
    state = readState();
    if (!filters.some(button => button.dataset.filter === state.topic)) state.topic = 'all';
    search.value = state.q;
    showSearch(Boolean(state.q));
    render();
  }

  function update(changes) {
    state = { ...state, ...changes };
    const url = new URL(location.href);
    writeState(state, url.searchParams);
    url.hash = '#work';
    history.replaceState(history.state, '', url);
    render();
  }

  for (const button of filters) {
    button.addEventListener('click', () => update({ topic: button.dataset.filter }));
  }
  for (const button of modes) {
    button.addEventListener('click', () => update({ view: button.dataset.mode }));
  }
  function toggleSearch() {
    const opening = search.parentElement.hidden;
    showSearch(opening);
    if (opening) {
      search.focus();
    } else {
      search.value = '';
      update({ q: '' });
      toggle.focus();
    }
  }
  toggle.addEventListener('click', toggleSearch);
  search.addEventListener('input', event => {
    if (!event.isComposing) update({ q: search.value });
  });
  search.addEventListener('compositionend', () => update({ q: search.value }));
  search.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !event.isComposing) {
      event.preventDefault();
      toggleSearch();
    }
  });
  document.querySelector('#reset').addEventListener('click', () => {
    search.value = '';
    update({ topic: 'all', q: '' });
    search.focus();
  });
  window.addEventListener('popstate', restore);
  window.addEventListener('hashchange', () => { lang.hash = location.hash; });
  document.querySelector('.views').hidden = document.querySelector('.filters').hidden = false;
  document.querySelector('nav a[href$="#work"]').setAttribute('href', '#work');
  restore();
}

const gallery = document.querySelector('#gallery');
if (gallery) setupGallery(gallery);
const back = document.querySelector('.detail .back');
if (back) connectBackLink(back);
