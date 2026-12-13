import * as pdfjs from './pdfjs/pdf.min.mjs';

pdfjs.GlobalWorkerOptions.workerSrc = new URL('./pdfjs/pdf.worker.min.mjs', import.meta.url).href;

for (const viewer of document.querySelectorAll('.pdf-viewer')) {
  const canvas = viewer.querySelector('canvas');
  const pageBox = viewer.querySelector('.pdf-page');
  const count = viewer.querySelector('.pdf-count');
  const previous = viewer.querySelector('[data-pdf-prev]');
  const next = viewer.querySelector('[data-pdf-next]');
  let documentPdf;
  let pageNumber = 1;
  let renderTask;
  let renderSerial = 0;

  async function showPage(number) {
    if (!documentPdf || number < 1 || number > documentPdf.numPages) return;
    pageNumber = number;
    count.textContent = `صفحهٔ ${pageNumber.toLocaleString('fa-IR')} از ${documentPdf.numPages.toLocaleString('fa-IR')}`;
    previous.disabled = pageNumber === 1;
    next.disabled = pageNumber === documentPdf.numPages;
    const serial = ++renderSerial;
    if (renderTask) {
      renderTask.cancel();
      try { await renderTask.promise; } catch (_) { /* cancelled page */ }
    }
    const page = await documentPdf.getPage(number);
    if (serial !== renderSerial) return;
    const natural = page.getViewport({ scale: 1 });
    const scale = Math.min(1, (pageBox.clientWidth - 2) / natural.width);
    const density = Math.min(window.devicePixelRatio || 1, 2);
    const display = page.getViewport({ scale });
    canvas.width = Math.ceil(display.width * density);
    canvas.height = Math.ceil(display.height * density);
    canvas.style.width = `${display.width}px`;
    canvas.style.height = `${display.height}px`;
    const context = canvas.getContext('2d', { alpha: false });
    renderTask = page.render({ canvasContext: context, viewport: page.getViewport({ scale: scale * density }) });
    try { await renderTask.promise; } catch (error) {
      if (error?.name !== 'RenderingCancelledException') throw error;
    }
  }

  previous.addEventListener('click', () => showPage(pageNumber - 1));
  next.addEventListener('click', () => showPage(pageNumber + 1));
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      showPage(pageNumber + (event.key === 'ArrowLeft' ? 1 : -1));
    }
  });

  async function load() {
    try {
      documentPdf = await pdfjs.getDocument(viewer.dataset.pdfUrl).promise;
      await showPage(1);
    } catch (error) {
      count.textContent = 'نمایش در دسترس نیست';
      viewer.querySelector('.pdf-error').hidden = false;
      console.error('PDF viewer:', error);
    }
  }

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) {
        observer.disconnect();
        load();
      }
    }, { rootMargin: '400px' });
    observer.observe(viewer);
  } else {
    load();
  }
}
