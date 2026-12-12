"""Read published Markdown + JSON folders; never copy authoring files to the site."""
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
ASSET_TYPES = {'.pdf', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.avif'}


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError(f'{path}: {exc}') from exc
    if not isinstance(value, dict):
        raise ValueError(f'{path}: expected a JSON object')
    return value


def local_file(folder, name):
    if not isinstance(name, str) or not name or '\\' in name:
        raise ValueError(f'{folder}: invalid attachment path {name!r}')
    path = (folder / name).resolve()
    if not path.is_relative_to(folder.resolve()) or path.is_symlink() or not path.is_file():
        raise ValueError(f'{folder}: attachment missing or outside its folder: {name}')
    if path.suffix.lower() not in ASSET_TYPES:
        raise ValueError(f'{folder}: unsupported attachment: {name}')
    return path


def validate_item(item, folder, topics):
    for field in ['title', 'source']:
        if not isinstance(item.get(field), str) or not item[field].strip():
            raise ValueError(f'{folder}/meta.json: {field} is required')
    if item.get('date'):
        try:
            date.fromisoformat(item['date'])
        except (ValueError, TypeError) as exc:
            raise ValueError(f'{folder}/meta.json: date must be YYYY-MM-DD') from exc
    if item.get('year') is not None and (type(item['year']) is not int or not 1200 <= item['year'] <= 1600):
        raise ValueError(f'{folder}/meta.json: year must be a Jalali year')
    selected = item.get('topics')
    if not isinstance(selected, list) or not selected or not all(isinstance(key, str) for key in selected) or len(set(selected)) != len(selected) or not set(selected) <= set(topics):
        raise ValueError(f'{folder}/meta.json: select topics from {list(topics)}')
    if type(item.get('order', 1000)) is not int:
        raise ValueError(f'{folder}/meta.json: order must be an integer')
    for field in ['url', 'originalUrl', 'recordingUrl']:
        if item.get(field):
            if not isinstance(item[field], str):
                raise ValueError(f'{folder}/meta.json: {field} must be an HTTPS URL')
            parsed = urlsplit(item[field])
            if parsed.scheme != 'https' or not parsed.netloc:
                raise ValueError(f'{folder}/meta.json: {field} must be an HTTPS URL')
    if item.get('pdf'):
        pdf = local_file(folder, item['pdf'])
        if pdf.suffix.lower() != '.pdf' or not pdf.read_bytes().startswith(b'%PDF-'):
            raise ValueError(f'{folder}: pdf must point to a PDF file')


def collection(root, name, topics):
    result = []
    base = root / 'content' / name
    if not base.exists():
        return result
    for folder in sorted(base.iterdir()):
        if not folder.is_dir():
            continue
        if folder.is_symlink() or not SLUG.fullmatch(folder.name):
            raise ValueError(f'{folder}: folder name must be a lowercase permanent URL slug')
        meta = folder / 'meta.json'
        if not meta.is_file():
            raise ValueError(f'{folder}: missing meta.json')
        item = read_json(meta)
        status = item.get('status', 'draft')
        if status not in ['draft', 'published']:
            raise ValueError(f'{meta}: status must be draft or published')
        if status == 'draft':
            continue
        validate_item(item, folder, topics)
        item['slug'] = folder.name
        item['_folder'] = folder
        body = folder / 'index.md'
        item['markdown'] = body.read_text(encoding='utf-8') if body.is_file() else ''
        if name == 'writings':
            kind = item.get('kind', 'local')
            if kind not in ['local', 'external']:
                raise ValueError(f'{meta}: writing kind must be local or external')
            if kind == 'local' and not item['markdown'].strip():
                raise ValueError(f'{folder}: published local writing needs index.md')
            if kind == 'external' and (not item.get('url') or item['markdown'].strip()):
                raise ValueError(f'{folder}: external writing needs url and no index.md; use originalUrl for a local republication')
            item['_local'] = kind == 'local'
        elif name == 'presentations':
            item['_local'] = True
        else:
            if not item.get('url'):
                raise ValueError(f'{meta}: conversation needs an external url')
            item['_local'] = False
        if item['_local'] and not item.get('description'):
            item['description'] = item['title']
        result.append(item)
    return sorted(result, key=lambda item: (item.get('order', 1000), item['slug']))


def load_content(root):
    data = read_json(root / 'content/settings.json')
    topics = data.get('topics', {})
    if not isinstance(topics, dict) or not 1 <= len(topics) <= 3:
        raise ValueError('settings.json: topics must contain one to three categories')
    for key, title in topics.items():
        if not SLUG.fullmatch(key) or not isinstance(title, str) or not title.strip():
            raise ValueError('settings.json: invalid topic key or label')
    for field in ['name', 'englishName', 'description', 'email', 'linkedin', 'siteUrl']:
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f'settings.json: {field} is required')
    site = urlsplit(data['siteUrl'])
    if site.scheme != 'https' or not site.netloc or site.path not in ['', '/'] or site.query or site.fragment:
        raise ValueError('settings.json: siteUrl must be the HTTPS domain root')
    for name in ['writings', 'presentations', 'conversations']:
        data[name] = collection(root, name, topics)
    return data
