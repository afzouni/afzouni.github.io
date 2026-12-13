# SEO implementation and remaining account-level work

Reviewed on 2026-12-13 (Asia/Tehran). The approved design and author’s article text are preserved. This is an implementation audit, not a ranking guarantee or a Search Console indexation report.

## Implemented

- Unique titles and page-specific descriptions across 32 canonical pages, including four English counterparts for the home, contact, professional work, and Galton pages. All 13 writings and nine presentations have explicit descriptions in their Markdown front matter. Archive and career descriptions identify their actual content.
- Stable HTTPS canonical URLs. Topic query parameters consolidate to their archive URL. Twelve old writing URLs keep immediate redirects and canonical targets, with noindex; they are excluded from the sitemap.
- Consistent author identity and public social profiles using Person, ProfilePage, and WebSite structured data. The shared Person entity now has identical properties on Persian and English pages. Articles include author name and profile URL, publication dates when known, description, original source, and relevant images. Collections expose their entries through ItemList. BreadcrumbList matches the existing page navigation.
- The Galton explainer has a crawlable HTML link from every shared footer, its own canonical URL, Article and WebPage structured data, and a two-level breadcrumb. No publication date was invented.
- Open Graph and Twitter cards, with relevant article images and image dimensions where available. Each presentation with a PDF uses its actual first slide as its share image. Pages without a relevant image do not advertise a fabricated cover.
- All 46 embedded article images have explicit intrinsic dimensions. The first image loads eagerly; subsequent images load lazily with asynchronous decoding. Added descriptive alternatives for instructional screenshots that previously lacked them. Decorative photographs can retain empty alt text.
- Image sitemap entries for all 46 article image occurrences and the first slide of each of the nine PDF presentations, robots.txt pointing to the sitemap, noindex on 404 and demo pages, and separate non-production examples.
- Heading levels normalized during rendering, preserving heading text and hierarchy while avoiding initial skipped levels. Related writings provide contextual internal links in the same restrained reading layout.
- Removed Virgool tracking wrappers where they contained an explicit HTTPS destination; the original destination and anchor text are preserved.
- Build checks reject duplicate titles/descriptions, missing metadata, canonical/Open Graph mismatches, inconsistent shared Person or WebSite entities across languages, missing Open Graph images, missing raster image dimensions, broken internal links, invalid JSON-LD, and sitemap mismatches. Related entries must reference other published local writings.

Dates are not refreshed merely because the site is rebuilt. An optional `updated` front-matter field supplies a real editorial modification date; it must not precede publication. No synthetic ratings, FAQ, event details, or presentation transcripts were added.

## Verified and remaining

- The apex domain responds over HTTPS. HTTP redirects to HTTPS. Public robots.txt and sitemap endpoints were checked. A nonexistent URL returns an actual 404.
- `www.afzouni.ir` did not resolve during the initial audit; the owner subsequently confirmed its redirect was configured. At the DNS provider, add `www` as a CNAME to `afzouni.github.io`, then verify the redirect and HTTPS certificate. No DNS-provider session is connected here, so this record was not changed.
- GitHub Pages should use **GitHub Actions** as its publishing source. The older branch deployment was still observed in earlier runs; deleting theme files does not change that repository setting. Avoid parallel source/artifact deployments.
- The owner subsequently confirmed Google Search Console setup was complete. Submit `https://afzouni.ir/sitemap.xml`, and inspect the homepage plus representative writings. Search Console, real-user Core Web Vitals, and actual Google-selected canonicals were not accessible in this session. Local schema checks are not Google's Rich Results Test.
- These are the author’s republications of writings also available on Virgool/Shargh. They retain a self-canonical and a clear original-source link. Google may still choose another version in a duplicate cluster; no blanket external canonical or noindex was applied to the author’s archive.
- All nine presentation pages now have their PDFs with corrected document Info and XMP metadata; detailed notes remain limited. Attach the original PDFs and authentic summaries when available; no filler text was added to make those pages appear substantive.
- Historical technical articles keep their original publication dates. Their technical instructions were not recertified against current software versions in this SEO task.

## Maintaining metadata

Use a factual `description` in each Markdown entry. Optional `related: [another-writing-slug]` adds up to three links to other published writings; omitted means no related-links section. Set `updated: "YYYY-MM-DD"` only after an actual editorial update. Keep original-source URLs in `originalUrl`.

## Primary references

- [Google: useful, page-specific descriptions](https://developers.google.com/search/docs/appearance/snippet)
- [Google: Article structured data and author identity](https://developers.google.com/search/docs/appearance/structured-data/article)
- [Google: image SEO](https://developers.google.com/search/docs/appearance/google-images)
- [Google: canonical consolidation](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
- [GitHub: configuring the publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [GitHub: custom domains and www](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
