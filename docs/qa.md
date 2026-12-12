# Validation

Run `python -m unittest discover -s tests -v` and `python scripts/build.py` after installing `requirements.txt`.

The publishing tests cover automatic flat-file discovery, migrated content counts, YAML metadata validation, excluded drafts and attachments, safe attachment paths, Markdown rendering, selective asset copying, clean URLs, and preserving the previous output after a failed build.

Every build validates generated links and fragments, unique IDs, a single page title, canonical URLs, JSON-LD, stylesheet resources, sitemap coverage, and exclusion of authoring files.

The existing desktop and mobile design was reviewed before this content-format change. The publishing migration does not change the visual templates or styles.
