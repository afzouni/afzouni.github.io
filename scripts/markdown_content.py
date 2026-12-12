"""Render author Markdown using the site's existing text and reading components."""
import re
import shutil
from html import escape
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

import markdown

from content import public_file

ALLOWED = {'p', 'h2', 'h3', 'h4', 'h5', 'h6', 'br', 'hr', 'strong', 'em', 'ul', 'ol', 'li', 'pre', 'code', 'blockquote', 'a', 'img', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'del', 'sup', 'div', 'span', 'dl', 'dt', 'dd', 'abbr'}
LATIN = re.compile(r'\d+(?:-\d+)+|[A-Za-z][A-Za-z0-9 .+/#-]*[A-Za-z0-9]|[A-Za-z]')


class ReadingHTML(HTMLParser):
    def __init__(self, item):
        super().__init__(convert_charrefs=False)
        self.folder = item['_source']
        self.root = item['_root']
        self.output = []
        self.assets = {}
        self.code_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'h1':
            raise ValueError(f'{self.folder}: put the page title in front matter; start subheadings with ##')
        if tag not in ALLOWED:
            raise ValueError(f'{self.folder}: unsupported HTML element <{tag}>')
        for name, value in attrs:
            if name.startswith('on') or name == 'style':
                raise ValueError(f'{self.folder}: inline styles and event handlers are not supported')
            if name not in ['href', 'src'] or value is None:
                continue
            url = urlsplit(value)
            if url.scheme and url.scheme not in ['https', 'mailto']:
                raise ValueError(f'{self.folder}: unsupported URL {value}')
            if value.startswith('//'):
                raise ValueError(f'{self.folder}: use an explicit HTTPS link')
            if tag == 'img' and url.scheme:
                raise ValueError(f'{self.folder}: images must use /files/ paths')
            if url.path.startswith('/files/'):
                source = public_file(self.root, unquote(url.path))
                self.assets[unquote(url.path)] = source
            elif url.path and not url.scheme and not value.startswith('/'):
                raise ValueError(f'{self.folder}: local files must use /files/ paths')
        if tag in ['pre', 'code']:
            self.code_depth += 1
        if tag == 'table':
            self.output.append('<div class="table-scroll">')
        self.output.append(self.get_starttag_text())

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in ['pre', 'code']:
            self.code_depth -= 1
        self.output.append(f'</{tag}>')
        if tag == 'table':
            self.output.append('</div>')

    def handle_data(self, value):
        value = escape(value, quote=False)
        if not self.code_depth:
            value = LATIN.sub(lambda match: '<bdi lang="en" dir="ltr">'+match.group()+'</bdi>', value)
        self.output.append(value)

    def handle_entityref(self, name):
        self.output.append(f'&{name};')

    def handle_charref(self, name):
        self.output.append(f'&#{name};')


def render(item, dest):
    html = markdown.markdown(item.get('markdown', ''), extensions=['fenced_code', 'tables', 'footnotes', 'sane_lists'], output_format='html')
    reader = ReadingHTML(item)
    reader.feed(html)
    reader.close()
    assets = dict(reader.assets)
    if item.get('pdf'):
        assets[item['pdf']] = public_file(item['_root'], item['pdf'])
    for relative, source in assets.items():
        target = dest.parents[1] / relative.lstrip('/')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    return ''.join(reader.output)
