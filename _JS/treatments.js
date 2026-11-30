(() => {

  // Normaliza a área efetivamente visível dos PNGs, sem modificar os originais.
  // A caixa CSS permanece uniforme mesmo sem JavaScript ou se a leitura falhar.
  function normalizeTreatmentIcon(img) {
    if (!img.naturalWidth || !img.naturalHeight || img.dataset.iconNormalized) return;
    try {
      const ratio = Math.min(1, 256 / Math.max(img.naturalWidth, img.naturalHeight));
      const width = Math.max(1, Math.round(img.naturalWidth * ratio));
      const height = Math.max(1, Math.round(img.naturalHeight * ratio));
      const canvas = document.createElement('canvas');
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      if (!ctx) return;
      ctx.drawImage(img, 0, 0, width, height);
      const pixels = ctx.getImageData(0, 0, width, height).data;
      let left = width, right = -1, top = height, bottom = -1;
      for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
          if (pixels[(y * width + x) * 4 + 3] <= 24) continue;
          if (x < left) left = x;
          if (x > right) right = x;
          if (y < top) top = y;
          if (y > bottom) bottom = y;
        }
      }
      if (right < left || bottom < top) return;
      const boundW = (right - left + 1) / width * img.naturalWidth;
      const boundH = (bottom - top + 1) / height * img.naturalHeight;
      const centerX = (left + right + 1) / (2 * width) * img.naturalWidth;
      const centerY = (top + bottom + 1) / (2 * height) * img.naturalHeight;
      const scale = 0.90 / Math.max(boundW, boundH);
      img.style.width = (100 * img.naturalWidth * scale) + '%';
      img.style.height = (100 * img.naturalHeight * scale) + '%';
      img.style.left = (50 + 100 * (img.naturalWidth / 2 - centerX) * scale) + '%';
      img.style.top = (50 + 100 * (img.naturalHeight / 2 - centerY) * scale) + '%';
      img.dataset.iconNormalized = 'true';
    } catch {
      // Mantém a imagem original centralizada em caso de falha.
    }
  }
  document.querySelectorAll('.tx-hub .tx-treatment-icon').forEach((img) => {
    if (img.complete && img.naturalWidth) normalizeTreatmentIcon(img);
    else img.addEventListener('load', () => normalizeTreatmentIcon(img), { once: true });
  });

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
