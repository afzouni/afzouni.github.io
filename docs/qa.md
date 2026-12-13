# Validation

Run `python -m unittest discover -s tests -v` and `python scripts/build.py` after installing `requirements.txt`.

The publishing tests cover automatic flat-file discovery, migrated content counts, YAML metadata validation, excluded drafts and attachments, safe attachment paths, Markdown rendering, selective asset copying, clean URLs, and preserving the previous output after a failed build.

Every build validates generated links and fragments, unique IDs, a single page title, canonical URLs, JSON-LD, stylesheet resources, sitemap coverage, and exclusion of authoring files.

The existing desktop and mobile design was reviewed before this content-format change. The publishing migration does not change the visual templates or styles.

The Virgool import was compared against each source article: all 12 bodies retain their text (ignoring whitespace), all 46 image occurrences are present, and highlighted code retains its line structure. Images were downloaded from the original source and are published as local assets. The full-build test checks that a PDF page image is generated, the single-page viewer markup and download link exist, source links follow article text, and draft assets are excluded. A browser check of the earlier PDF.js viewer found its glyph rendering unsuitable for these presentation files, so the viewer now uses rasterized PDF pages.

Readable English filenames replace the original Virgool hashes. Previous writing URLs redirect to the new routes, with noindex and the new canonical URL. Tests cover redirects, sitemap exclusion, and alias conflicts. The Shargh source link was verified against its article title and author.

All nine presentation PDFs now have synchronized Info and XMP title/author/source/Solar Hijri year fields. All 523 page content streams and page dimensions were checked unchanged, and the nine first-page raster renders were pixel-identical before and after metadata replacement. See pdf-metadata-audit.json. Original files outside the repository were not modified.
