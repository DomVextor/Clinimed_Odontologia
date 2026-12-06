const controls = document.querySelector('[data-blog-controls]');
const catalog = document.getElementById('lista-artigos');

if (controls && catalog) {
  const search = controls.querySelector('input[type="search"]');
  const filters = Array.from(controls.querySelectorAll('[data-blog-filter]'));
  const results = controls.querySelector('[data-blog-results]');
  const empty = document.querySelector('[data-blog-empty]');
  const reset = document.querySelector('[data-blog-reset]');
  let category = 'todos';

  function normalize(value) {
    return value.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLocaleLowerCase('pt-BR');
  }

  const articles = Array.from(catalog.querySelectorAll('[data-blog-category]'), card => ({
    card,
    category: card.dataset.blogCategory,
    searchText: normalize([
      card.querySelector('h3').textContent,
      card.querySelector('.bl-card-description').textContent,
      card.querySelector('.bl-article-meta').textContent,
      card.dataset.blogKeywords,
    ].join(' ')),
  }));

  function updateCatalog() {
    const words = normalize(search.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;

    for (const article of articles) {
      const inCategory = category === 'todos' || article.category === category;
      const matchesSearch = words.every(word => article.searchText.includes(word));
      article.card.hidden = !inCategory || !matchesSearch;
      if (!article.card.hidden) count += 1;
    }

    results.textContent = count === 1 ? '1 artigo encontrado' : count + ' artigos encontrados';
    catalog.hidden = count === 0;
    empty.hidden = count !== 0;
  }

  function selectCategory(value) {
    category = value;
    for (const filter of filters) {
      filter.setAttribute('aria-pressed', String(filter.dataset.blogFilter === value));
    }
    updateCatalog();
  }

  search.addEventListener('input', updateCatalog);
  for (const filter of filters) {
    filter.addEventListener('click', () => selectCategory(filter.dataset.blogFilter));
  }
  reset.addEventListener('click', () => {
    search.value = '';
    selectCategory('todos');
    search.focus();
  });

  controls.hidden = false;
  updateCatalog();
}
