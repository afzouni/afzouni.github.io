# Design and content

The existing approved design is retained: Persian RTL, local Vazirmatn, black background, restrained white and gray typography, three topic filters, existing navigation and reading components. No biography or skills section has been added.

Content lives in flat Markdown files with YAML front matter under `content/writings/`, `content/presentations/`, and `content/conversations/`. Site-wide configuration remains in `content/settings.json`. Referenced attachments live under `public/files/`. Clean directory URLs are generated at build time.

The migrated collection contains 13 local writings (12 complete Virgool republications with 46 locally stored images, and one author manuscript), seven presentation pages, and one conversation. Four original presentation PDFs are connected: online gold regulation, resilience in uncertainty, cPanel to Kubernetes, and DevOps in a traditional business. Three presentations still have no PDF; no placeholders are published. When a PDF is configured, its page shows an embedded viewer on desktop and separate open/download links at all sizes. The viewer is hidden at widths of 600px and below. Original writing source links appear after the article body.
