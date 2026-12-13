"""Render published PDF pages as faithful, browser-independent slide images."""
from pathlib import Path

import fitz
from PIL import Image


def render_slides(pdf_path: Path, destination: Path):
    destination.mkdir(parents=True, exist_ok=True)
    with fitz.open(pdf_path) as pdf:
        if not pdf.page_count:
            raise ValueError(f'{pdf_path}: PDF has no pages')
        first_size = None
        for number, page in enumerate(pdf, 1):
            scale = min(2, 1440 / page.rect.width)
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
            if first_size is None:
                first_size = (pix.width, pix.height)
            image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            image.save(destination / f'{number}.webp', 'WEBP', quality=88, method=4)
        return pdf.page_count, first_size
