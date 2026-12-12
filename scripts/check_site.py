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

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'meta' and values.get('http-equiv') == 'refresh':
            self.redirect = True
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
        if tag == 'script' and values.get('type') == 'application/ld+json':
            self.json_script = True
            self.json_text = ''

    def handle_data(self, value):
        if self.json_script:
            self.json_text += value

    def handle_endtag(self, tag):
        if tag == 'script' and self.json_script:
            json.loads(self.json_text)
            self.json_script = False


def check_site(root):
    root = Path(root).resolve()
    parsed = {}
    for path in root.rglob('*.html'):
        page = Page()
        page.feed(path.read_text())
        if page.headings.count('h1') != 1 or len(page.ids) != len(set(page.ids)):
            raise ValueError(f'{path}: expected one h1 and unique IDs')
        if not page.canonical or not page.canonical.startswith('https://'):
            raise ValueError(f'{path}: missing canonical URL')
        if not set(page.labelled) <= set(page.ids):
            raise ValueError(f'{path}: aria-labelledby references a missing ID')
        parsed[path] = page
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
