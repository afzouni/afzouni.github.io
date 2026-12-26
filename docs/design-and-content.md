# Design and content

The existing approved design is retained: Persian RTL, local Vazirmatn, black background, restrained white and gray typography, three topic filters, existing navigation and reading components. No biography or skills section has been added.

Content lives in flat Markdown files with YAML front matter under `content/writings/`, `content/presentations/`, and `content/conversations/`. Site-wide configuration remains in `content/settings.json`. Referenced attachments live under `public/files/`. Clean directory URLs are generated at build time.

The collection contains 14 local writings (12 complete Virgool republications with 46 locally stored images, and two author manuscripts), nine presentation pages, and one conversation. All nine presentations have their PDFs, including “Building for millions” (Spark, Sharif University). Document Info and XMP metadata use the correct title, author, source and explicit Solar Hijri presentation year. The page content streams and first-page rendering were verified unchanged after metadata normalization. The two added Abrha talks are “DevOps and the roadmap” (Tir 1401) and “Code, deploy… and action” (Khordad 1402), using the titles and years shown on their covers. No exact day has been invented.

A configured PDF generates per-page slide images during the build so the desktop viewer can show one faithful page at a time with previous/next controls. Separate view/download links to the original PDF remain at all sizes. The viewer is hidden at widths of 600px and below. Original writing source links remain after the article body. Every page has the slow, low-contrast circuit motif; its motion follows one coordinate axis at a time, and reduced-motion preference disables movement. Every external website link opens in a new tab with `nofollow noopener noreferrer`.

The shared background uses one 2D canvas with a capped Galton walk: independent equal-probability left/right decisions, sparse mathematical symbols, and a bounded fading dot accumulation. Configuration is at the top of assets/ambient.js. Rendering is capped at 24 fps and pixel ratio 1.5; mobile limits are lower. Visibility, reduced motion, removal and page lifecycle stop and clean up the loop.

The ambient canvas uses the Galton walk with 80% dots, 20% math/electrical symbols, and bounded fading dot accumulation. Particles are seeded along their paths on entry so the background is visible immediately. The same rendering, accessibility, visibility and cleanup limits apply.

The Galton animation now uses only the configured mathematical/electrical characters, including accumulation. Fixed lifetime sizes are 16–22px on desktop and 14–18px on mobile. Deposits occupy non-overlapping 26px grid cells with at most three rows, fade out, and retain strict desktop/mobile limits. No dots are drawn.

Galton deposits now retain full subtle opacity for 140 seconds before a 100–130 second fade. Independent landing decisions fill a centered histogram, capped at six rows / 72 characters on desktop and four rows / 32 on mobile. Brightness increased 10%; travel duration is divided by 1.3 for 30% faster movement.

Galton state persists within the browser tab via sessionStorage across full-page navigation. Landings target the top of the occupied column and interpolate into the final cell before arrival; falling glyphs sway within ±10 degrees.
