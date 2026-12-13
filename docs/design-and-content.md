# Design and content

The existing approved design is retained: Persian RTL, local Vazirmatn, black background, restrained white and gray typography, three topic filters, existing navigation and reading components. No biography or skills section has been added.

Content lives in flat Markdown files with YAML front matter under `content/writings/`, `content/presentations/`, and `content/conversations/`. Site-wide configuration remains in `content/settings.json`. Referenced attachments live under `public/files/`. Clean directory URLs are generated at build time.

The collection contains 13 local writings (12 complete Virgool republications with 46 locally stored images, and one author manuscript), nine presentation pages, and one conversation. All nine presentations have their PDFs, including “Building for millions” (Spark, Sharif University). Document Info and XMP metadata use the correct title, author, source and explicit Solar Hijri presentation year. The page content streams and first-page rendering were verified unchanged after metadata normalization. The two added Abrha talks are “DevOps and the roadmap” (Tir 1401) and “Code, deploy… and action” (Khordad 1402), using the titles and years shown on their covers. No exact day has been invented.

A configured PDF generates per-page slide images during the build so the desktop viewer can show one faithful page at a time with previous/next controls. Separate view/download links to the original PDF remain at all sizes. The viewer is hidden at widths of 600px and below. Original writing source links remain after the article body. The home background uses a slow, low-contrast repeating circuit motif; reduced-motion preference disables movement.
