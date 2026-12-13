for (const viewer of document.querySelectorAll('.pdf-viewer')) {
  const slide = viewer.querySelector('.pdf-page img');
  const zoom = viewer.querySelector('.pdf-zoom');
  const count = viewer.querySelector('.pdf-count');
  const previous = viewer.querySelector('[data-pdf-prev]');
  const next = viewer.querySelector('[data-pdf-next]');
  const total = Number(viewer.dataset.pageCount);
  let page = 1;

  function show(number) {
    if (number < 1 || number > total) return;
    page = number;
    const imageUrl = `${viewer.dataset.slidePath}${number}.webp`;
    slide.src = imageUrl;
    zoom.href = imageUrl;
    zoom.setAttribute('aria-label', `باز کردن اسلاید ${number.toLocaleString('fa-IR')} برای بزرگ‌نمایی`);
    slide.alt = `اسلاید ${number.toLocaleString('fa-IR')}: ${viewer.dataset.slideTitle}`;
    count.textContent = `صفحهٔ ${number.toLocaleString('fa-IR')} از ${total.toLocaleString('fa-IR')}`;
    previous.disabled = number === 1;
    next.disabled = number === total;
    if (number < total) {
      const upcoming = new Image();
      upcoming.src = `${viewer.dataset.slidePath}${number + 1}.webp`;
    }
  }

  previous.addEventListener('click', () => show(page - 1));
  next.addEventListener('click', () => show(page + 1));
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      show(page + (event.key === 'ArrowLeft' ? 1 : -1));
    }
  });
  slide.addEventListener('error', () => { viewer.querySelector('.pdf-error').hidden = false; });
}
