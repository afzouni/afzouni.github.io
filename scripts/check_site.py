"""Check the generated artifact before it can replace dist or deploy."""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.headings = []
        self.labelled = []
        self.json_script = False
        self.json_text = ''
        self.canonical = None
        self.redirect = False
        self.meta = {}
        self.title = ''
        self.in_title = False
        self.canonical_count = 0
        self.schemas = []
        self.images = []
        self.lang = None
        self.direction = None
        self.alternates = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'html':
            self.lang = values.get('lang')
            self.direction = values.get('dir')
        if tag == 'meta' and values.get('http-equiv') == 'refresh':
            self.redirect = True
        if tag == 'title':
            self.in_title = True
        if tag == 'meta':
            key = values.get('name') or values.get('property')
            if key:
                self.meta.setdefault(key, []).append(values.get('content', ''))
        if tag == 'img':
            self.images.append(values)
        if 'id' in values:
            self.ids.append(values['id'])
        if tag in ['h1','h2','h3','h4','h5','h6']:
            self.headings.append(tag)
        if values.get('aria-labelledby'):
            self.labelled.extend(values['aria-labelledby'].split())
        for attr in ['href', 'src']:
            if values.get(attr):
                self.links.append(values[attr])
        if tag == 'link' and values.get('rel') == 'canonical':
            self.canonical = values.get('href')
            self.canonical_count += 1
        if tag == 'link' and values.get('rel') == 'alternate' and values.get('hreflang'):
            language = values['hreflang']
            if language in self.alternates:
                raise ValueError(f'duplicate hreflang {language}')
            self.alternates[language] = values.get('href')
        if tag == 'script' and values.get('type') == 'application/ld+json':
            self.json_script = True
            self.json_text = ''

    def handle_data(self, value):
        if self.in_title:
            self.title += value
        if self.json_script:
            self.json_text += value

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        if tag == 'script' and self.json_script:
            schema = json.loads(self.json_text)
            self.schemas.extend(schema if isinstance(schema, list) else [schema])
            self.json_script = False


def check_site(root):
    root = Path(root).resolve()
    parsed = {}
    for path in root.rglob('*.html'):
        page = Page()
        page.feed(path.read_text())
        if page.headings.count('h1') != 1 or len(page.ids) != len(set(page.ids)):
            raise ValueError(f'{path}: expected one h1 and unique IDs')
        if page.canonical_count != 1 or not page.canonical or not page.canonical.startswith('https://'):
            raise ValueError(f'{path}: missing canonical URL')
        if page.lang not in {'fa', 'en'} or page.direction != ('rtl' if page.lang == 'fa' else 'ltr'):
            raise ValueError(f'{path}: invalid document language or direction')
        if not set(page.labelled) <= set(page.ids):
            raise ValueError(f'{path}: aria-labelledby references a missing ID')
        if not page.title.strip() or len(page.meta.get('description', [])) != 1 or not page.meta['description'][0].strip():
            raise ValueError(f'{path}: expected a title and exactly one nonempty description')
        if page.meta.get('og:url') != [page.canonical]:
            raise ValueError(f'{path}: Open Graph URL must match the canonical')
        if not page.schemas:
            raise ValueError(f'{path}: missing structured data')
        for img in page.images:
            if 'alt' not in img:
                raise ValueError(f'{path}: image needs alt text (empty for decorative images)')
            if img.get('src', '').lower().endswith(('.png','.jpg','.jpeg','.gif','.webp','.avif')) and (not img.get('width','').isdigit() or not img.get('height','').isdigit()):
                raise ValueError(f'{path}: raster image needs explicit dimensions')
        parsed[path] = page
    primary = [page for path,page in parsed.items() if path.name != '404.html' and not page.redirect]
    by_canonical = {page.canonical: page for page in primary}
    shared_entities = {}
    for page in primary:
        website = next((schema for schema in page.schemas if schema.get('@type') == 'WebSite'), None)
        expected_site_name = website.get('alternateName' if page.lang == 'en' else 'name') if website else None
        if page.meta.get('og:site_name') != [expected_site_name]:
            raise ValueError(f'{page.canonical}: Open Graph site name does not match page language')
        for schema in page.schemas:
            if schema.get('@type') not in {'Person', 'WebSite'}:
                continue
            identifier = schema.get('@id')
            previous = shared_entities.setdefault(identifier, schema)
            if previous != schema:
                raise ValueError(f'{page.canonical}: conflicting structured data for {identifier}')
        for image in page.meta.get('og:image', []):
            image_url = urlsplit(image)
            if image_url.hostname == urlsplit(page.canonical).hostname:
                image_path = root / unquote(image_url.path.lstrip('/'))
                if not image_path.is_file():
                    raise ValueError(f'{page.canonical}: missing Open Graph image {image}')
    for path, page in parsed.items():
        if not page.alternates:
            continue
        if set(page.alternates) != {'fa', 'en'} or page.alternates[page.lang] != page.canonical:
            raise ValueError(f'{path}: incomplete or mismatched language alternatives')
        for language, target in page.alternates.items():
            other = by_canonical.get(target)
            if other is None or other.lang != language or other.alternates != page.alternates:
                raise ValueError(f'{path}: language alternative is not reciprocal: {target}')
    for field,values in [('titles',[page.title for page in primary]),('descriptions',[page.meta['description'][0] for page in primary])]:
        if len(values) != len(set(values)):
            raise ValueError(f'Duplicate page {field}')
    for path, page in parsed.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme:
                if url.scheme not in ['https', 'mailto']:
                    raise ValueError(f'{path}: unsupported URL scheme: {link}')
                continue
            dest = (root / unquote(url.path.lstrip('/'))) if url.path.startswith('/') else (path.parent / unquote(url.path))
            if not url.path:
                dest = path
            elif url.path.endswith('/') or dest.is_dir():
                dest = dest / 'index.html'
            dest = dest.resolve()
            if not dest.is_relative_to(root) or not dest.is_file():
                raise ValueError(f'{path}: broken local link: {link}')
            if url.fragment and dest in parsed and unquote(url.fragment) not in parsed[dest].ids:
                raise ValueError(f'{path}: missing anchor: {link}')
    for css in root.rglob('*.css'):
        for link in re.findall(r'url\([\'"]?([^\)\'\"]+)', css.read_text()):
            if not (css.parent / link).is_file():
                raise ValueError(f'{css}: missing stylesheet asset {link}')
    sitemap = ET.parse(root/'sitemap.xml')
    locations = [entry.text for entry in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    canonical = [page.canonical for path,page in parsed.items() if path.name != '404.html' and not page.redirect]
    if set(locations) != set(canonical) or len(locations) != len(set(locations)):
        raise ValueError('sitemap.xml does not match published pages')
    if list(root.rglob('*.md')) or list(root.rglob('meta.json')) or list(root.rglob('settings.json')):
        raise ValueError('Authoring files must not be included in the deployment artifact')
    return len(parsed)


if __name__ == '__main__':
    try:
        print(f'Checked {check_site(sys.argv[1] if len(sys.argv)>1 else "dist")} HTML pages')
    except (ValueError, OSError) as exc:
        print(f'Check failed: {exc}', file=sys.stderr)
        sys.exit(1)
