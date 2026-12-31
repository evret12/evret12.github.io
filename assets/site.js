const printControl = document.querySelector('#print');
if (printControl) {
  printControl.hidden = false;
  printControl.addEventListener('click', () => window.print());
}

const gallery = document.querySelector('#gallery');
if (gallery) {
  const filters = document.querySelectorAll('[data-filter]');
  const modes = document.querySelectorAll('[data-mode]');
  const cards = [...gallery.children];
  const search = document.querySelector('#find input');
  const toggle = document.querySelector('#search-button');
  const searchable = cards.map(card => (card.textContent + ' ' + card.dataset.tags).toLowerCase());
  const params = new URLSearchParams(location.search);
  function select(category, mode, save = false) {
    const list = mode === 'list';
    gallery.classList.toggle('list', list);
    for (const button of modes) button.setAttribute('aria-pressed', button.dataset.mode === mode);
    for (const button of filters) button.setAttribute('aria-pressed', button.dataset.filter === category);
    let count = 0;
    const term = search.value.trim().toLowerCase();
    for (const [i, card] of cards.entries()) {
      card.hidden = (category !== 'all' && category !== card.dataset.category) || !searchable[i].includes(term);
      if (!card.hidden) count++;
    }
    document.querySelector('#count').textContent = count;
    document.querySelector('#empty').hidden = count > 0;
    const query = new URLSearchParams();
    if (category !== 'all') query.set('topic', category);
    if (list) query.set('view', 'list');
    const suffix = query.size ? '?' + query : '';
    if (save) history.replaceState(null, '', location.pathname + suffix + '#work');
    const lang = document.querySelector('.lang');
    lang.search = suffix;
    lang.hash = save ? '#work' : location.hash;
    return { category, mode };
  }
  let state = select(
    [...filters].find(b => b.dataset.filter === params.get('topic'))?.dataset.filter || 'all',
    params.get('view') === 'list' ? 'list' : 'grid'
  );
  for (const button of filters) button.addEventListener('click', () => {
    state = select(button.dataset.filter, state.mode, true);
  });
  for (const button of modes) button.addEventListener('click', () => {
    state = select(state.category, button.dataset.mode, true);
  });
  function toggleSearch() {
    const box = search.parentElement;
    box.hidden = !box.hidden;
    toggle.setAttribute('aria-expanded', String(!box.hidden));
    if (box.hidden) {
      search.value = '';
      select(state.category, state.mode, true);
      toggle.focus();
    } else search.focus();
  }
  search.value = '';
  toggle.addEventListener('click', toggleSearch);
  search.addEventListener('input', () => select(state.category, state.mode, true));
  search.addEventListener('keydown', e => {
    if (e.key === 'Escape') { e.preventDefault(); toggleSearch(); }
  });
  document.querySelector('.views').hidden = document.querySelector('.filters').hidden = false;
  document.querySelector('nav a').setAttribute('href', '#work');
}
