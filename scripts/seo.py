"""Small, deterministic SEO helpers; no network calls or invented content."""
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image, UnidentifiedImageError


def image_size(path):
    if Path(path).suffix.lower() == '.svg':
        return None
    try:
        with Image.open(path) as image:
            return image.size
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError(f'{path}: invalid image') from exc


class ArticleImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            item = dict(attrs)
            if item.get('src', '').startswith('/files/'):
                self.images.append(item)


def article_images(html, base):
    reader = ArticleImages()
    reader.feed(html)
    return [{'url': base+item['src'], 'alt': item.get('alt', ''),
             **({key:int(item[key]) for key in ['width','height']} if item.get('width') and item.get('height') else {})}
            for item in reader.images]


def breadcrumbs(base, section, section_title, title=None, path=None):
    items = [{'@type':'ListItem','position':1,'name':'صفحهٔ اصلی','item':base+'/'},
             {'@type':'ListItem','position':2,'name':section_title,'item':base+section}]
    if title:
        items.append({'@type':'ListItem','position':3,'name':title,'item':base+path})
    return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':items}
