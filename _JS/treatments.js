(() => {
  const filters = [...document.querySelectorAll('[data-treatment-filter]')];
  const cards = [...document.querySelectorAll('[data-treatment-category]')];
  const status = document.getElementById('tx-filter-status');
  if (!filters.length || !cards.length) return;

  function applyFilter(category, announce = true) {
    let visible = 0;
    for (const card of cards) {
      const show = category === 'todos' || card.dataset.treatmentCategory.split(/\s+/).includes(category);
      card.hidden = !show;
      if (show) visible += 1;
    }
    for (const button of filters) {
      button.setAttribute('aria-pressed', String(button.dataset.treatmentFilter === category));
    }
    if (status) {
      status.textContent = `${visible} ${visible === 1 ? 'tratamento' : 'tratamentos'}`;
      if (announce) status.setAttribute('aria-live', 'polite');
    }
  }

  filters.forEach((button) => {
    button.addEventListener('click', () => applyFilter(button.dataset.treatmentFilter));
  });

  applyFilter('todos', false);

  // Links diretos para uma especialidade continuam visíveis mesmo após filtrar.
  window.addEventListener('hashchange', () => {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    const target = document.getElementById(id);
    if (target && target.matches('[data-treatment-category]') && target.hidden) {
      applyFilter('todos');
      target.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    }
  });
})();
