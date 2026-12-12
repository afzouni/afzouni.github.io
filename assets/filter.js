(() => {
  'use strict';
  const ui = document.querySelector('[data-filter-ui]');
  if (!ui) return;
  const entries = [...document.querySelectorAll('.entry[data-topics]')];
  const links = [...document.querySelectorAll('[data-topic-select]')];
  const reset = document.querySelector('.filter-reset');
  const status = document.querySelector('[data-filter-status]');
  const empty = document.querySelector('[data-filter-empty]');
  const names = Object.fromEntries([...ui.querySelectorAll('a[data-topic-select]')].filter(link => link.dataset.topicSelect !== 'all').map(link => [link.dataset.topicSelect, link.textContent.trim()]));
  const digits = new Intl.NumberFormat('fa-IR');
  function apply(topic, announce = true) {
    if (!names[topic]) topic = 'all';
    let count = 0;
    for (const entry of entries) {
      entry.hidden = topic !== 'all' && !entry.dataset.topics.split(' ').includes(topic);
      if (!entry.hidden) count++;
    }
    for (const link of links) {
      const active = topic !== 'all' && link.dataset.topicSelect === topic;
      if (active) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    for (const section of document.querySelectorAll('.collection > section')) {
      section.hidden = ![...section.querySelectorAll('.entry')].some(entry => !entry.hidden);
    }
    reset.hidden = topic === 'all';
    empty.hidden = count !== 0;
    status.textContent = announce ? `${digits.format(count)} مطلب${topic === 'all' ? '' : ` دربارهٔ ${names[topic]}`}` : '';
  }
  function fromUrl(announce) {
    apply(new URL(location.href).searchParams.get('topic') || 'all', announce);
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a[data-topic-select]');
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const topic = link.dataset.topicSelect;
    const url = new URL(location.href);
    if (topic === 'all') url.searchParams.delete('topic');
    else url.searchParams.set('topic', topic);
    const wasInEntry = !!link.closest('.entry');
    history.pushState({}, '', url);
    apply(topic);
    if (wasInEntry) {
      const selected = ui.querySelector(`[data-topic-select="${topic}"]`);
      selected?.focus({preventScroll: true});
      ui.scrollIntoView({block: 'start', behavior: 'auto'});
    }
  });
  window.addEventListener('popstate', () => fromUrl(true));
  ui.hidden = false;
  fromUrl(false);
})();
