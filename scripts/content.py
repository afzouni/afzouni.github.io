"""Read flat Markdown entries with YAML front matter; never copy authoring files to the site."""
import json
import re
import yaml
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
    candidate = folder / name
    path = candidate.resolve()
    if not path.is_relative_to(folder.resolve()) or candidate.is_symlink() or not path.is_file():
        raise ValueError(f'{folder}: attachment missing or outside its folder: {name}')
    if path.suffix.lower() not in ASSET_TYPES:
        raise ValueError(f'{folder}: unsupported attachment: {name}')
    return path


def validate_item(item, folder, topics):
    for field in ['title', 'source']:
        if not isinstance(item.get(field), str) or not item[field].strip():
            raise ValueError(f'{folder}: {field} is required')
    for field in ['date', 'updated']:
        if item.get(field):
            try:
                date.fromisoformat(item[field])
            except (ValueError, TypeError) as exc:
                raise ValueError(f'{folder}: {field} must be YYYY-MM-DD') from exc
    if item.get('date') and item.get('updated') and item['updated'] < item['date']:
        raise ValueError(f'{folder}: updated cannot precede publication')
    if 'description' in item and (not isinstance(item['description'], str) or not item['description'].strip()):
        raise ValueError(f'{folder}: description must be nonempty text')
    if item.get('year') is not None and (type(item['year']) is not int or not 1200 <= item['year'] <= 1600):
        raise ValueError(f'{folder}: year must be a Jalali year')
    selected = item.get('topics')
    if not isinstance(selected, list) or not selected or not all(isinstance(key, str) for key in selected) or len(set(selected)) != len(selected) or not set(selected) <= set(topics):
        raise ValueError(f'{folder}: select topics from {list(topics)}')
    if type(item.get('order', 1000)) is not int:
        raise ValueError(f'{folder}: order must be an integer')
    for field in ['url', 'originalUrl', 'recordingUrl']:
        if item.get(field):
            if not isinstance(item[field], str):
                raise ValueError(f'{folder}: {field} must be an HTTPS URL')
            parsed = urlsplit(item[field])
            if parsed.scheme != 'https' or not parsed.netloc:
                raise ValueError(f'{folder}: {field} must be an HTTPS URL')
    if item.get('pdf'):
        pdf = public_file(item['_root'], item['pdf'])
        if pdf.suffix.lower() != '.pdf' or not pdf.read_bytes().startswith(b'%PDF-'):
            raise ValueError(f'{folder}: pdf must point to a PDF file')


def read_markdown(path):
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != '---':
        raise ValueError(f'{path}: missing YAML front matter')
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == '---'), None)
    if end is None:
        raise ValueError(f'{path}: unclosed YAML front matter')
    try:
        meta = yaml.safe_load(''.join(lines[1:end]))
    except yaml.YAMLError as exc:
        raise ValueError(f'{path}: invalid YAML: {exc}') from exc
    if not isinstance(meta, dict):
        raise ValueError(f'{path}: front matter must be a mapping')
    # YAML parses unquoted ISO dates into date objects.
    for field in ['date', 'updated']:
        if isinstance(meta.get(field), date):
            meta[field] = meta[field].isoformat()
    return meta, ''.join(lines[end+1:]).lstrip('\n')


def public_file(root, name):
    if not isinstance(name, str) or not name.startswith('/files/'):
        raise ValueError('attachment must use /files/filename under public/files/')
    return local_file(root / 'public/files', name[len('/files/'):])


def collection(root, name, topics):
    result = []
    base = root / 'content' / name
    if not base.exists():
        return result
    for source in sorted(base.glob('*.md')):
        if source.is_symlink() or not SLUG.fullmatch(source.stem):
            raise ValueError(f'{source}: filename must be a lowercase permanent URL slug')
        item, body = read_markdown(source)
        status = item.get('status', 'draft')
        if status not in ['draft', 'published']:
            raise ValueError(f'{source}: status must be draft or published')
        if status == 'draft':
            continue
        item['_root'] = root
        validate_item(item, source, topics)
        item['slug'] = source.stem
        item['_source'] = source
        item['markdown'] = body
        if name == 'writings':
            kind = item.get('kind', 'local')
            if kind not in ['local', 'external']:
                raise ValueError(f'{source}: writing kind must be local or external')
            if kind == 'local' and not body.strip():
                raise ValueError(f'{source}: published local writing needs Markdown body')
            if kind == 'external' and (not item.get('url') or body.strip()):
                raise ValueError(f'{source}: external writing needs url and no body; use originalUrl for a local republication')
            item['_local'] = kind == 'local'
        elif name == 'presentations':
            item['_local'] = True
        else:
            if not item.get('url'):
                raise ValueError(f'{source}: conversation needs an external url')
            item['_local'] = False
        if item['_local'] and not item.get('description'):
            item['description'] = item['title']
        result.append(item)
    local_slugs = {item['slug'] for item in result if item['_local']}
    for item in result:
        related = item.get('related', [])
        if not isinstance(related, list) or len(related) > 3 or not all(isinstance(slug,str) for slug in related) or len(set(related)) != len(related) or not set(related) <= local_slugs or item['slug'] in related:
            raise ValueError(f"{item['_source']}: related must reference up to three other published local entries")
    routes = {item['slug'] for item in result}
    for item in result:
        aliases = item.get('aliases', [])
        if not isinstance(aliases, list):
            raise ValueError(f"{item['_source']}: aliases must be a list of old slugs")
        for alias in aliases:
            if not isinstance(alias, str) or not SLUG.fullmatch(alias) or alias in routes:
                raise ValueError(f"{item['_source']}: invalid or conflicting alias {alias!r}")
            routes.add(alias)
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
