# afzouni.ir

Source for Seyed Mustafa Afzouni’s personal website. A small Python build turns Markdown entries into static HTML for GitHub Pages. The approved Persian RTL design is preserved. There is no Jekyll, Ruby, database, or admin panel.

## Publish content in GitHub

Create or edit a Markdown file in the GitHub file editor, then commit it to `master`. The build automatically discovers entries; no list or route registration is required.

```text
content/
  settings.json
  writings/
    article-slug.md
  presentations/
    presentation-slug.md
  conversations/
    conversation-slug.md
public/
  files/
    presentation-slug.pdf
```

Each entry has one Markdown file containing YAML front matter followed by its body. Filenames use lowercase English letters, numbers, and hyphens. The filename is the permanent URL slug: `content/writings/article-slug.md` becomes `/writings/article-slug/`.

### Writing

```markdown
---
title: "Article title"
status: published
kind: local
source: "Publication or author"
date: "2026-12-12"
year: 1405
topics: [technology]
description: "A brief description for search results."
order: 10
---

The article starts here. The template supplies the page title.

## A section heading

Use Markdown paragraphs, lists, links, tables, blockquotes, and fenced code blocks.
```

For a link to an externally published writing, use `kind: external` and `url: "https://…"`, leaving the body empty. These entries link directly to the original publisher. For a local republication, use `kind: local`, include the body, and optionally add `originalUrl`. The original source link appears at the end of the article; `linkLabel` can customize its label. The existing Virgool entries are local republications with their complete text and images stored in this repository.

### Presentation

```markdown
---
title: "Presentation title"
status: published
source: "Event or venue"
year: 1405
topics: [technology, business]
pdf: /files/presentation-slug.pdf
url: "https://example.com/event"
recordingUrl: "https://example.com/recording"
order: 10
---

Optional presentation notes or context.
```

Upload the actual PDF to `public/files/presentation-slug.pdf`. The front matter path starts with `/files/`, without `public`. PDF, announcement URL, recording URL, and body are all optional. A presentation always gets a page at `/presentations/presentation-slug/`. Configuring `pdf` generates one image per PDF page at build time, preserving the slide layout in the desktop viewer with previous/next controls. Separate links open and download the original PDF. On phones (600px and below), the viewer is hidden and both links remain available. Generated slide images are build artifacts; only the Markdown and optional PDF belong in the source repository.

Images and other supported attachments can also live in `public/files/`, referenced in Markdown as `![Description](/files/figure.png)`. Only files referenced by published entries are copied; the build does **not** publish the entire `public` directory.

### Metadata and drafts

| Field | Meaning |
| --- | --- |
| `title` | Required page or link title. |
| `status` | `published` or `draft`. Omitted status defaults to `draft`. |
| `source` | Required publication, author, event, or venue. |
| `topics` | Required nonempty list using the keys in `content/settings.json`. Currently `technology`, `business`, and `life`. |
| `updated` | Optional real editorial modification date, `YYYY-MM-DD`; never set automatically during a rebuild. |
| `related` | Optional list of up to three other published writing slugs for contextual links. |
| `date` | Optional Gregorian date, `YYYY-MM-DD`. Quote dates for clarity. |
| `year` | Optional integer Jalali year. Use this when only the year is known. |
| `description` | Optional search description; defaults to the title on local pages. |
| `aliases` | Optional list of previous filename slugs. Generates noindex redirects to the current page; old routes stay out of the sitemap. |
| `order` | Optional integer; lower values come first, then filename. Default: `1000`. |
| `pdf` | Optional local PDF path under `/files/`. |
| `url`, `originalUrl`, `recordingUrl` | Optional HTTPS source or recording links. |

Draft pages and their associated files are excluded from the deployment artifact. A missing draft attachment does not break the build. An attachment deliberately referenced by another published entry is public. Unreferenced files are excluded too. Source Markdown, front matter, settings, templates, and examples are never copied to the deployed site.

**This repository is public:** draft source and uploaded files remain visible in GitHub and its history. Deployment exclusion does not make repository contents private.

Start from [templates/writing.md](templates/writing.md), [templates/external-writing.md](templates/external-writing.md), or [templates/presentation.md](templates/presentation.md). The optional local helper creates a draft without overwriting an existing file:

```sh
.venv/bin/python scripts/new_content.py writing article-slug
.venv/bin/python scripts/new_content.py presentation presentation-slug
```

## Site settings

Edit `content/settings.json` for the name, social links, career history, category labels, and domain settings. Keep `siteUrl` and `customDomain` consistent. The current canonical URL is `https://afzouni.ir`.

Four English pages live at `/en/`, `/en/contact/`, `/en/work/`, and `/en/galton/`. Edit `content/en/settings.json` for their descriptions and career text, and `content/pages/en/galton.md` for the English Galton article. Each page links to its Persian counterpart beside the site address, and the build emits reciprocal `hreflang` metadata. Writings and presentations remain in Persian; the English homepage labels those links accordingly.

## Local development

Requires Python 3.9 or newer.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/build.py
.venv/bin/python -m http.server 8080 --directory dist
```

Open `http://localhost:8080/`. The generated `dist/` directory is ignored by Git. Each build validates metadata, Markdown, attachments, generated internal links, and the sitemap before replacing the previous output.

Optional examples use `.venv/bin/python scripts/build.py --demo`, generating a separate, non-indexable `dist-demo/`. Examples are never included in production.

## GitHub Pages

1. In **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**. Do not choose “Deploy from a branch.”
2. Commit source changes to `master`.
3. The **Build and publish website** workflow installs pinned dependencies, runs the tests, builds the site, uploads only `dist/`, and deploys it to GitHub Pages. Pull requests run validation without deployment. On `master`, a separate job also rebuilds the checked site and publishes it to the Arvan S3 bucket for testing at `https://s3.afzouni.ir`.
4. Set the custom domain to `afzouni.ir` and enable HTTPS when available.

GitHub Actions is the automated build-and-publish mechanism for this repository. GitHub Pages itself serves static HTML; it does not run this Python build. You could build and upload HTML manually instead, but that is unnecessary with this workflow.

The Arvan job uses repository secrets `S3_ACCESS_KEY` and `S3_SECRET_KEY`, endpoint `https://s3.ir-central1.arvanstorage.ir`, and bucket `afzouni`. It uploads public files with their correct MIME type and cache headers, skips unchanged files, and removes previously managed files that disappear from the build (including withdrawn drafts). Its private `.site-manifest.json` tracks managed objects. `CNAME` and `.nojekyll` are specific to GitHub Pages and are not uploaded to S3. The canonical site remains `https://afzouni.ir`; the S3 domain is a test copy. A failure in the Arvan job does not block GitHub Pages deployment.

All legacy Jekyll theme files and workflows have been removed. `.nojekyll` is included in the deployment output. If an old “pages build and deployment” workflow still runs, the repository is still configured to deploy from a branch: change Source to GitHub Actions. Deleting source files cannot change that repository setting.

For the apex domain, an ANAME/ALIAS pointing to `afzouni.github.io` or the GitHub Pages A records can be used. See [GitHub’s custom-domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site). DNS changes are managed at the DNS provider, outside this repository.

## SEO

The build generates unique page descriptions, author/article/site structured data, breadcrumb data, social cards, and an image sitemap. It validates metadata and internal links before publication. Images retain their originals with explicit dimensions and progressive loading. See [the SEO audit and account-level follow-up](docs/seo.md).

## PDF document properties

PDF document Info and XMP should agree with the presentation Markdown. The optional maintenance helper updates titles, author, source, document URL, and an explicit Solar Hijri year, while verifying that slide content streams are unchanged. It removes unknown old creation dates rather than inventing event days. The PDF metadata modification timestamp records the actual maintenance operation. Correct original authoring-software information is retained.

```sh
.venv/bin/python -m pip install -r requirements-maintenance.txt
.venv/bin/python scripts/update_pdf_metadata.py
```

Commit the updated PDFs along with the Markdown. This helper is not required for the ordinary site build. PDF links include a content version so browsers fetch the replacement after its metadata changes.
