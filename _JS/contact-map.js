const optionalMap = document.querySelector('[data-optional-map]');

if (optionalMap) {
  const choice = optionalMap.querySelector('[data-map-choice]');
  const content = optionalMap.querySelector('[data-map-content]');
  const loadMap = optionalMap.querySelector('[data-map-load]');

  loadMap.addEventListener('click', () => {
    const removeMap = document.createElement('button');
    removeMap.type = 'button';
    removeMap.className = 'ct-underlink';
    removeMap.textContent = 'Remover mapa';

    const frame = document.createElement('iframe');
    frame.title = 'Mapa da Clinimed Odontologia em Votuporanga';
    frame.referrerPolicy = 'no-referrer';
    frame.src = optionalMap.dataset.mapUrl;

    removeMap.addEventListener('click', () => {
      content.replaceChildren();
      content.hidden = true;
      choice.hidden = false;
      loadMap.setAttribute('aria-expanded', 'false');
      loadMap.focus();
    });

    content.replaceChildren(removeMap, frame);
    content.hidden = false;
    choice.hidden = true;
    loadMap.setAttribute('aria-expanded', 'true');
    removeMap.focus();
  });

  loadMap.hidden = false;
}
