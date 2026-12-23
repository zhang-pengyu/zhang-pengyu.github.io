/* Presentation-only filters. All papers are already present in the HTML. */
document.querySelectorAll('.publication-browser').forEach(browser => {
  const controls = browser.querySelector('.publication-filters');
  if (!controls) return;
  const papers = Array.from(browser.querySelectorAll('.paper'));
  const groups = Array.from(browser.querySelectorAll('.publication-year-group'));
  const status = browser.querySelector('.filter-count');
  controls.hidden = false;
  controls.addEventListener('click', event => {
    const button = event.target.closest('button[data-filter]');
    if (!button || !controls.contains(button)) return;
    const topic = button.dataset.filter;
    let count = 0;
    papers.forEach(paper => {
      const tags = (paper.dataset.topics || '').split(' ');
      const matches = topic === 'all' || tags.includes(topic);
      paper.hidden = !matches;
      if (matches) count++;
    });
    groups.forEach(group => { group.hidden = !Array.from(group.querySelectorAll('.paper')).some(paper => !paper.hidden); });
    controls.querySelectorAll('button').forEach(option => option.setAttribute('aria-pressed', String(option === button)));
    status.textContent = `${count} ${count === 1 ? 'paper' : 'papers'} · newest first`;
    const empty = browser.querySelector('.publication-empty');
    if (empty) {
      empty.hidden = count !== 0;
      empty.textContent = topic === 'preprints' ? 'No preprints yet.' : 'No publications in this category yet.';
    }
  });
});

// Show published updates in one scrollable list.
const newsToday = new Date();
const newsCurrentMonth = newsToday.getFullYear() * 12 + newsToday.getMonth();
const recentNews = document.querySelector('.recent-news .dated-list');
const earlierNews = document.querySelector('#news .older-news');
if (recentNews && earlierNews) {
  const view = recentNews.parentElement;
  const heading = document.querySelector('#news h2');
  const hint = document.createElement('span');
  hint.className = 'updates-hint';
  hint.textContent = 'Scroll for more ↓';
  heading.append(hint);
  const items = Array.from(document.querySelectorAll('#news [data-news-month]'))
    .filter(item => Number(item.dataset.newsMonth) <= newsCurrentMonth)
    .sort((a, b) => Number(b.dataset.newsMonth) - Number(a.dataset.newsMonth));
  recentNews.replaceChildren(...items);
  earlierNews.hidden = true;
  view.tabIndex = 0;
  view.setAttribute('role', 'region');
  view.setAttribute('aria-label', 'News');
  function updateHint() {
    hint.hidden = view.scrollTop + view.clientHeight >= view.scrollHeight - 1;
  }
  view.addEventListener('scroll', updateHint, {passive:true});
  new ResizeObserver(updateHint).observe(recentNews);
  updateHint();
}

// Native dialog keeps enlarged figures keyboard-accessible; links work without JS.
const figureLinks = document.querySelectorAll('.figure-link');
if (figureLinks.length && typeof HTMLDialogElement !== 'undefined') {
  const viewer = document.createElement('dialog');
  viewer.className = 'figure-viewer';
  viewer.setAttribute('aria-labelledby', 'figure-viewer-title');
  const header = document.createElement('div');
  header.className = 'figure-viewer-header';
  const title = document.createElement('h2');
  title.id = 'figure-viewer-title';
  const close = document.createElement('button');
  close.type = 'button';
  close.className = 'figure-viewer-close';
  close.textContent = '×';
  close.setAttribute('aria-label', 'Close enlarged figure');
  const image = document.createElement('img');
  image.className = 'figure-viewer-image';
  const original = document.createElement('a');
  original.className = 'figure-viewer-original';
  original.textContent = 'Open original image ↗';
  original.target = '_blank';
  original.rel = 'noopener';
  header.append(title, close);
  viewer.append(header, image, original);
  document.body.append(viewer);
  let opener;
  figureLinks.forEach(link => link.addEventListener('click', event => {
    if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    opener = link;
    title.textContent = link.dataset.figureTitle;
    image.src = link.href;
    image.alt = link.querySelector('img').alt;
    original.href = link.href;
    document.documentElement.classList.add('figure-viewer-open');
    viewer.showModal();
    close.focus();
  }));
  close.addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', event => {
    if (event.target === viewer) viewer.close();
  });
  viewer.addEventListener('close', () => {
    document.documentElement.classList.remove('figure-viewer-open');
    image.removeAttribute('src');
    opener?.focus({preventScroll: true});
  });
}
