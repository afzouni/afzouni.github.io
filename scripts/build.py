#!/usr/bin/env python3
"""Build the approved design from content/settings.json and flat Markdown entries."""
import json
from hashlib import sha256
import re
import shutil
import sys
from pathlib import Path
from html import escape as e
from datetime import date
from urllib.parse import quote, urlsplit

from content import load_content
from markdown_content import render as render_markdown
from seo import article_images, breadcrumbs
from slide_images import render_slides

ROOT = Path(__file__).resolve().parent.parent
DEMO = '--demo' in sys.argv
TARGET = ROOT / ('dist-demo' if DEMO else 'dist')
OUT = ROOT / '.build-output'
BASE = 'https://afzouni.ir'
SITE_NAME = 'سید مصطفی افزونی'
SITE_ENGLISH = 'Seyed Mustafa Afzouni'
CSS_VERSION = sha256((ROOT/'assets/style.css').read_bytes()).hexdigest()[:10]
DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
MONTHS = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور', 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند']
LANG_PAIRS = {'/': '/en/', '/contact/': '/en/contact/', '/work/': '/en/work/', '/galton/': '/en/galton/'}
LANG_PAIRS.update({english: persian for persian, english in list(LANG_PAIRS.items())})

def jalali(iso):
    # Gregorian to Jalali, based on the standard 33-year cycle algorithm.
    gy, gm, gd = map(int, iso.split('-'))
    gdm = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = 355666 + 365 * gy + (gy2 + 3)//4 - (gy2 + 99)//100 + (gy2 + 399)//400 + gd + gdm[gm-1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1)//365
        days = (days - 1)%365
    jm = 1 + days//31 if days < 186 else 7 + (days-186)//30
    jd = 1 + days%31 if days < 186 else 1 + (days-186)%30
    return f'{jd} {MONTHS[jm-1]} {jy}'.translate(DIGITS)

def jsonld(data):
    return json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')

def external_link_policy(html):
    site_host = urlsplit(BASE).hostname.removeprefix('www.')
    def update(match):
        tag = match.group()
        href = re.search(r'\bhref\s*=\s*(["\'])(.*?)\1', tag, re.I | re.S)
        if not href:
            return tag
        url = urlsplit(href.group(2).replace('&amp;', '&'))
        if url.scheme not in ('http', 'https') or not url.hostname or url.hostname.removeprefix('www.').lower() == site_host.lower():
            return tag
        tag = re.sub(r'\s(?:target|rel)\s*=\s*(["\']).*?\1', '', tag, flags=re.I | re.S)
        return tag[:-1] + ' target="_blank" rel="nofollow noopener noreferrer">'
    return re.sub(r'<a\b[^>]*>', update, html, flags=re.I)

def language_tools(path, lang):
    other = LANG_PAIRS[path]
    switch = ('<a href="'+other+'" hreflang="en" lang="en">English</a><span aria-hidden="true"> / </span><span lang="fa">فارسی</span>'
              if lang == 'fa' else
              '<span lang="en">English</span><span aria-hidden="true"> / </span><a href="'+other+'" hreflang="fa" lang="fa">فارسی</a>')
    return '<div class="site-tools"><span class="language-switch" aria-label="'+('زبان' if lang == 'fa' else 'Language')+'">'+switch+'</span><span class="site-address" lang="en" dir="ltr">'+e(urlsplit(BASE).netloc)+'</span></div>'


def page_top(path, lang, home_label):
    return '<div class="page-top"><a class="back" href="'+('/en/' if lang == 'en' else '/')+'">'+e(home_label)+'</a>'+language_tools(path, lang)+'</div>'


def shell(title, description, path, body, schema, prefix='./', image=None, og_type=None, lang='fa'):
    graph = list(schema) if isinstance(schema, list) else [schema]
    graph.append({'@context':'https://schema.org','@type':'WebSite','@id':BASE+'/#website','url':BASE+'/',
                  'name':SITE_NAME,'alternateName':SITE_ENGLISH,'inLanguage':['fa', 'en'], 'publisher':{'@id':BASE+'/#person'}})
    alternates = ''
    if path in LANG_PAIRS:
        fa_path = path if lang == 'fa' else LANG_PAIRS[path]
        en_path = LANG_PAIRS[path] if lang == 'fa' else path
        alternates = f'<link rel="alternate" hreflang="fa" href="{BASE}{fa_path}">\n  <link rel="alternate" hreflang="en" href="{BASE}{en_path}">'
    image_tags = ''
    if image:
        image_tags = f'<meta property="og:image" content="{e(image["url"], quote=True)}">'
        image_tags += f'<meta property="og:image:alt" content="{e(image.get("alt") or title, quote=True)}">'
        image_tags += f'<meta name="twitter:image" content="{e(image["url"], quote=True)}">'
        image_tags += f'<meta name="twitter:image:alt" content="{e(image.get("alt") or title, quote=True)}">'
        for key in ['width','height']:
            if image.get(key):
                image_tags += f'<meta property="og:image:{key}" content="{image[key]}">'
    return external_link_policy(f'''<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'fa' else 'ltr'}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description, quote=True)}">
  <link rel="canonical" href="{BASE}{path}">
  {alternates}
  <meta property="og:type" content="{og_type or ('article' if path.startswith('/writings/') and path != '/writings/' else 'website')}">
  <meta property="og:locale" content="{'fa_IR' if lang == 'fa' else 'en_US'}">
  <meta property="og:site_name" content="{e(SITE_ENGLISH if lang == 'en' else SITE_NAME, quote=True)}">
  <meta property="og:title" content="{e(title, quote=True)}">
  <meta property="og:description" content="{e(description, quote=True)}">
  <meta property="og:url" content="{BASE}{path}">
  <meta name="twitter:card" content="{'summary_large_image' if image else 'summary'}">
  <meta name="twitter:site" content="@afzouni">
  <meta name="twitter:title" content="{e(title, quote=True)}">
  <meta name="twitter:description" content="{e(description, quote=True)}">
  <meta name="robots" content="max-image-preview:large">
  {image_tags}
  <meta name="theme-color" content="#000000">
  <link rel="preload" href="{prefix}assets/fonts/Vazirmatn.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{prefix}assets/style.css?v={CSS_VERSION}">
  <script type="application/ld+json">{jsonld(graph)}</script>
</head>
<body>
  <a class="skip" href="#content">{'رفتن به محتوا' if lang == 'fa' else 'Skip to content'}</a>
  <canvas class="ambient" aria-hidden="true"></canvas>
  {body}
  <footer class="site-footer"><a href="{'/galton/' if lang == 'fa' else '/en/galton/'}">{'دربارهٔ این بارش' if lang == 'fa' else 'About this falling pattern'}</a></footer>
  <script src="{prefix}assets/ambient.js?v={sha256((ROOT/"assets/ambient.js").read_bytes()).hexdigest()[:10]}" defer></script>
</body>
</html>
''')

def validate(items):
    slugs = set()
    for item in items:
        if item.get('date'):
            date.fromisoformat(item['date'])
        if item.get('body'):
            slug = item['slug']
            if not slug or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in slug) or slug in slugs:
                raise ValueError('Local writing needs a unique lowercase ASCII slug')
            slugs.add(slug)
        elif item.get('url') and not item['url'].startswith('https://'):
            raise ValueError('External links need an HTTPS URL')

def text(value):
    # Isolate Latin runs without accepting HTML from content.
    return re.sub(r'\d+(?:-\d+)+|[A-Za-z][A-Za-z0-9 .+/#-]*[A-Za-z0-9]|[A-Za-z]',
                  lambda m: '<bdi lang="en" dir="ltr">'+m.group()+'</bdi>', e(value))

def when(item):
    if item.get('date'):
        return f'<time datetime="{e(item["date"])}">{jalali(item["date"])}</time>'
    if item.get('year'):
        return f'<span>{str(item["year"]).translate(DIGITS)}</span>'
    return ''

def prose(blocks):
    return ''.join('<h2>'+text(b['text'])+'</h2>' if isinstance(b, dict) and b['type']=='heading'
                   else '<p>'+text(b)+'</p>' for b in blocks)

TOPICS = {'technology': 'فناوری', 'business': 'کسب‌وکار', 'life': 'زندگی'}

def entries(items, writing_prefix='./writings/', title_tag='h3'):
    result = []
    for item in items:
        href = f"{writing_prefix}{item['slug']}/" if item.get('_local') else item.get('url')
        label = f" aria-label=\"{e(item['title'] + ' — ' + item['linkLabel'], quote=True)}\"" if item.get('linkLabel') and not item.get('_local') else ''
        title = f'<a href="{e(href, quote=True)}"{label}>{text(item["title"])}</a>' if href else text(item['title'])
        topics = item.get('topics', [])
        tags = ''.join(f'<a class="topic-link" href="?topic={key}" data-topic-select="{key}">{TOPICS[key]}</a>' for key in topics)
        result.append(f'''<li class="entry" data-topics="{' '.join(topics)}">
          <{title_tag} class="entry-title">{title}</{title_tag}>
          <div class="meta"><span>{e(item['source'])}</span>{when(item)}{tags}</div>
        </li>''')
    return '\n'.join(result)

def icon(name):
    if name == 'linkedin':
        return '<svg class="icon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.35V9h3.414v1.561h.049c.476-.9 1.637-1.85 3.37-1.85 3.601 0 4.264 2.37 4.264 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.124 2.062 2.062 0 0 1 0 4.124zM7.119 20.452H3.554V9h3.565v11.452z"/></svg>'
    paths = {
        'writing': '<path d="M5 3h11l3 3v15H5z"/><path d="M15 3v4h4M9 11h6M9 15h6"/>',
        'presentation': '<path d="M3 4h18M5 4v12h14V4M12 16v5M8 21l4-3 4 3"/><path d="m8 12 3-3 3 2 3-4"/>',
        'work': '<rect x="3" y="7" width="18" height="14" rx="1"/><path d="M8 7V3h8v4M3 12c6 4 12 4 18 0M10 14h4"/>',
        'mail': '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 6 9 7 9-7"/>',
        'twitter': '<path d="m4 3 12 18h4L8 3H4ZM4 21l7-8M20 3l-7 8"/>',
        'instagram': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5v.1"/>',
        'telegram': '<path d="m3 10 18-7-4 18-6-7-4 3 1-5 13-9M8 12l3 2"/>'
    }
    return '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'+paths[name]+'</svg>'

def build():
    global BASE, TOPICS, SITE_NAME, SITE_ENGLISH
    data = load_content(ROOT)
    BASE = data['siteUrl'].rstrip('/')
    SITE_NAME, SITE_ENGLISH = data['name'], data['englishName']
    TOPICS = data['topics']
    if DEMO:
        from content import collection
        data['writings'] += collection(ROOT / 'examples', 'writings', TOPICS)
        data['presentations'] += collection(ROOT / 'examples', 'presentations', TOPICS)
    all_items = data['writings'] + data['presentations'] + data['conversations']
    validate(all_items)
    # Stage a complete build before replacing the working preview or deployable output.
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT/'assets', OUT/'assets')
    (OUT/'.nojekyll').touch()
    person = {'@context':'https://schema.org', '@type':'Person', '@id':BASE+'/#person', 'name': data['name'], 'alternateName':[data['name'],'مصطفی افزونی','Mustafa Afzouni',data['englishName']], 'url':BASE+'/', 'sameAs':[data['linkedin']] + [link['url'] for link in data.get('socialLinks', [])], 'description':data['description']}
    person['mainEntityOfPage'] = {'@id':BASE+'/#profile'}
    intro = ''.join(f'<p>{text(p)}</p>' for p in data['intro'])
    for work in data.get('workLinks', []):
        intro = intro.replace(work['title'], f'<a href="{e(work["url"], quote=True)}">{e(work["title"])}</a>', 1)
    if DEMO:
        intro = '<p><strong>نسخهٔ آزمایشی طراحی — یادداشت نمونه، نوشتهٔ واقعی صاحب سایت نیست.</strong></p>' + intro
    social_icons = {'توییتر':'twitter', 'اینستاگرام':'instagram', 'تلگرام':'telegram'}
    socials = ''.join(f'<a href="{e(link["url"], quote=True)}">{icon(social_icons[link["title"]])}<span>{e(link["title"])}</span></a>' for link in data.get('socialLinks', []))
    body = f'''<main id="content" class="home">
    <header class="identity"><div><h1>{e(data['name'])}</h1><p class="english" lang="en" dir="ltr">{e(data['englishName'])}</p></div>{language_tools('/', 'fa')}</header>
    {('<div class="intro">'+intro+'</div>') if intro else ''}
    <nav class="home-index" aria-label="بخش‌های سایت">
      <a href="./writings/">{icon("writing")}<span class="nav-title">یادداشت‌ها</span><span class="nav-caption">متن‌ها و نوشته‌های منتشرشده</span></a>
      <a href="./presentations/">{icon("presentation")}<span class="nav-title">ارائه‌ها</span><span class="nav-caption">سخنرانی‌ها و گفت‌وگوها</span></a>
      <a href="./work/">{icon("work")}<span class="nav-title">فعالیت‌های شغلی</span><span class="nav-caption">مسئولیت‌ها و مسیر حرفه‌ای</span></a>
    </nav>
    <section class="contact" aria-labelledby="contact"><h2 id="contact"><a href="./contact/">ارتباط</a></h2>
      <div class="contact-links"><a href="mailto:{e(data['email'], quote=True)}">{icon("mail")}<bdi dir="ltr" lang="en">{e(data['email'])}</bdi></a><a href="{e(data['linkedin'], quote=True)}">{icon("linkedin")}<span>لینکدین</span></a>{socials}</div>
    </section>
    <footer class="personal-footer"><p lang="en" dir="ltr"><abbr title="Excel Engineer">EE</abbr><span>Excel Engineer :)</span></p><span class="handwritten-name" role="img" aria-label="دست‌خط سید مصطفی افزونی"></span></footer>
  </main>
'''
    (OUT/'index.html').write_text(shell(data['name']+' | '+data['englishName'], data['description'], '/', body, [person, {'@context':'https://schema.org','@type':'ProfilePage','@id':BASE+'/#profile','url':BASE+'/', 'name':data['name'], 'mainEntity':{'@id':BASE+'/#person'},'isPartOf':{'@id':BASE+'/#website'}}]))
    urls = ['/', '/writings/', '/presentations/', '/work/', '/contact/']
    page_images = {}
    def index_page(path, title, description, content):
        dest = OUT/path.strip('/')
        dest.mkdir(parents=True, exist_ok=True)
        filters = ''
        if path in ['/writings/', '/presentations/']:
            selected = data['writings'] if path == '/writings/' else data['presentations'] + data['conversations']
            keys = [key for key in TOPICS if any(key in item.get('topics', []) for item in selected)]
            choices = []
            for i,key in enumerate(keys):
                separator = ' یا ' if i == len(keys)-1 and i else '، ' if i else ''
                choices.append(separator+f'<a href="?topic={key}" data-topic-select="{key}">{TOPICS[key]}</a>')
            filters = '<div class="filter-sentence" data-filter-ui hidden><span>از دریچهٔ '+''.join(choices)+'</span><a class="filter-reset" href="?" data-topic-select="all" hidden>همه را ببین</a></div><p class="filter-status" role="status" aria-live="polite" data-filter-status></p><p class="filter-empty" data-filter-empty hidden>در این موضوع هنوز مطلبی ثبت نشده است.</p>'
        top = page_top(path, 'fa', data['name']) if path == '/work/' else '<a class="back" href="../">'+e(data['name'])+'</a>'
        page_body = f'''<main id="content" class="collection">{top}
        <header class="collection-header">{icon({"/writings/":"writing", "/presentations/":"presentation", "/work/":"work"}[path])}<h1>{title}</h1></header>{filters}{content}
        </main>'''
        schema = {'@context':'https://schema.org', '@type':'CollectionPage', '@id':BASE+path+'#page', 'name':title, 'description':description, 'url':BASE+path, 'inLanguage':'fa', 'isPartOf':{'@id':BASE+'/#website'}}
        if path in ['/writings/', '/presentations/']:
            schema['mainEntity'] = {'@type':'ItemList','itemListElement':[
                {'@type':'ListItem','position':i+1,'name':entry['title'],
                 'url':BASE+path+entry['slug']+'/' if entry.get('_local') else entry['url']}
                for i,entry in enumerate(selected)]}
        html = shell(title+' | '+data['name'], description, path, page_body, [person,schema,breadcrumbs(BASE,path,title)], '../')
        if filters:
            html = html.replace('</body>', f'<script src="../assets/filter.js?v={sha256((ROOT/"assets/filter.js").read_bytes()).hexdigest()[:10]}" defer></script>\n</body>')
        (dest/'index.html').write_text(html)
    index_page('/writings/', 'یادداشت‌ها', 'یادداشت‌های سید مصطفی افزونی دربارهٔ فناوری، اقتصاد و کسب‌وکار.',
               '<ul>'+entries(data['writings'], './', 'h2')+'</ul>')
    talks = '<ul>'+entries(data['presentations'], './', title_tag='h2')+'</ul>'
    if data['conversations']:
        talks += '<section aria-labelledby="conversations"><h2 id="conversations">گفت‌وگوها</h2><ul>'+entries(data['conversations'])+'</ul></section>'
    index_page('/presentations/', 'ارائه‌ها', 'ارائه‌ها و گفت‌وگوهای سید مصطفی افزونی دربارهٔ زیرساخت، محصول، تاب‌آوری کسب‌وکار و بازار طلای آنلاین؛ همراه با اطلاعات رویدادها و فایل‌های موجود.', talks)
    work_entries = []
    for work in data.get('work', []):
        legal = '<p class="work-legal">'+e(work['legalName'])+'</p>' if work.get('legalName') else ''
        roles = ''.join('<li><span>'+e(role['title'])+'</span><span class="work-period">'+e(role['period'])+'</span></li>' for role in work['roles'])
        work_entries.append(f'''<li class="work-entry"><h2 class="work-name"><a href="{e(work['url'], quote=True)}">{e(work['title'])}</a></h2>{legal}<ul class="work-roles">{roles}</ul></li>''')
    index_page('/work/', 'فعالیت‌های شغلی', 'فعالیت‌های شغلی سید مصطفی افزونی؛ مدیرعامل لاین و هم‌بنیان‌گذار و رئیس هیئت‌مدیرهٔ طلاین، همراه با سوابق توسعهٔ نرم‌افزار و زیرساخت.', '<ul>'+''.join(work_entries)+'</ul>')
    contact_path = '/contact/'
    contact_description = 'راه‌های ارتباط با سید مصطفی افزونی: ایمیل، لینکدین، توییتر، اینستاگرام و تلگرام.'
    contact_body = f'''<main id="content" class="collection contact-page">{page_top(contact_path, 'fa', data['name'])}
      <header class="collection-header">{icon('mail')}<h1>ارتباط</h1></header>
      <div class="contact-links"><a href="mailto:{e(data['email'], quote=True)}">{icon('mail')}<bdi dir="ltr" lang="en">{e(data['email'])}</bdi></a><a href="{e(data['linkedin'], quote=True)}">{icon('linkedin')}<span>لینکدین</span></a>{socials}</div>
    </main>'''
    contact_schema = {'@context':'https://schema.org', '@type':'ContactPage', '@id':BASE+contact_path+'#page', 'name':'ارتباط', 'description':contact_description, 'url':BASE+contact_path, 'inLanguage':'fa', 'isPartOf':{'@id':BASE+'/#website'}, 'about':{'@id':BASE+'/#person'}}
    contact_dest = OUT/'contact'
    contact_dest.mkdir(parents=True)
    (contact_dest/'index.html').write_text(shell('ارتباط | '+data['name'], contact_description, contact_path, contact_body, [person, contact_schema, breadcrumbs(BASE,contact_path,'ارتباط')], '../'))
    for kind, heading in [('writings', 'یادداشت‌ها'), ('presentations', 'ارائه‌ها')]:
        for item in data[kind]:
            if not item.get('_local'):
                continue
            path = f"/{kind}/{item['slug']}/"
            dest = OUT/kind/item['slug']
            dest.mkdir(parents=True)
            content = render_markdown(item, dest)
            images = article_images(content, BASE)
            resource_links = []
            pdf_viewer = ''
            source_footer = ''
            if item.get('pdf'):
                pdf_version = sha256((OUT/item['pdf'].lstrip('/')).read_bytes()).hexdigest()[:12]
                pdf_url = quote(item['pdf'], safe='/')+'?v='+pdf_version
                resource_links.append(f'<a href="{pdf_url}" type="application/pdf" target="_blank" rel="noopener">مشاهدهٔ PDF</a>')
                resource_links.append(f'<a href="{pdf_url}" type="application/pdf" download>دانلود PDF</a>')
                slide_path = f'/files/slides/{item["slug"]}-{pdf_version}/'
                slide_count, (slide_width, slide_height) = render_slides(OUT/item['pdf'].lstrip('/'), OUT/slide_path.lstrip('/'))
                images.insert(0, {'url': BASE+slide_path+'1.webp', 'alt': 'اسلاید نخست: '+item['title'],
                                  'width': slide_width, 'height': slide_height})
                pdf_viewer = f'''<section class="pdf-viewer" data-slide-path="{slide_path}" data-page-count="{slide_count}" data-slide-title="{e(item['title'], quote=True)}" aria-label="{e('نمایش صفحه‌به‌صفحهٔ PDF: '+item['title'], quote=True)}">
                  <div class="pdf-page"><a class="pdf-zoom" href="{slide_path}1.webp" target="_blank" rel="noopener" aria-label="باز کردن اسلاید ۱ برای بزرگ‌نمایی"><img src="{slide_path}1.webp" width="{slide_width}" height="{slide_height}" alt="اسلاید ۱: {e(item['title'], quote=True)}" decoding="async"></a></div>
                  <nav class="pdf-controls" aria-label="ورق‌زدن ارائه">
                    <button type="button" data-pdf-prev disabled aria-label="صفحهٔ قبل">→</button>
                    <span class="pdf-count" role="status" aria-live="polite">صفحهٔ ۱ از {str(slide_count).translate(DIGITS)}</span>
                    <button type="button" data-pdf-next{' disabled' if slide_count == 1 else ''} aria-label="صفحهٔ بعد">←</button>
                  </nav>
                  <p class="pdf-zoom-hint">برای بزرگ‌نمایی، روی اسلاید بزنید.</p>
                  <p class="pdf-error" hidden>نمایش اسلاید ممکن نشد. از پیوند «مشاهدهٔ PDF» استفاده کنید.</p>
                </section>'''
            page_images[path] = images
            original = item.get('originalUrl') or item.get('url')
            if original:
                label = item.get('linkLabel') or ('نسخهٔ منتشرشده' if kind == 'writings' else 'معرفی رویداد')
                source_link = f'<a href="{e(original, quote=True)}">{e(label)}</a>'
                if kind == 'writings':
                    source_footer = '<footer class="article-source">'+source_link+'</footer>'
                else:
                    resource_links.append(source_link)
            if item.get('recordingUrl'):
                resource_links.append(f'<a href="{e(item["recordingUrl"], quote=True)}">تماشای ارائه</a>')
            resources = '<div class="content-resources">'+''.join(resource_links)+'</div>' if resource_links else ''
            related_html = ''
            if kind == 'writings' and item.get('related'):
                by_slug = {entry['slug']:entry for entry in data['writings'] if entry.get('_local')}
                links = ''.join(f'<li><a href="/writings/{slug}/">{text(by_slug[slug]["title"])}</a></li>' for slug in item['related'])
                related_html = '<section class="related-writings" aria-labelledby="related-heading"><h2 id="related-heading">یادداشت‌های مرتبط</h2><ul>'+links+'</ul></section>'
            topics = ''.join(f'<a class="topic-link" href="../?topic={key}">{TOPICS[key]}</a>' for key in item.get('topics', []))
            body = f'''<main id="content" class="article"><nav class="article-nav" aria-label="مسیر صفحه"><a class="back" href="../../">{e(data['name'])}</a><a class="back" href="../">{heading}</a></nav>
            <article><header><h1>{text(item['title'])}</h1><div class="meta"><span>{e(data['name'])}</span><span>{e(item['source'])}</span>{when(item)}{topics}</div></header>
            {resources}{pdf_viewer}<div class="prose">{content}</div>{source_footer}</article>{related_html}</main>'''
            schema = {'@context':'https://schema.org', '@type':'Article' if kind == 'writings' else 'CreativeWork', 'headline':item['title'],'name':item['title'], '@id':BASE+path+'#article', 'url':BASE+path,'description':item['description'],'author':{'@id':BASE+'/#person','@type':'Person','name':data['name'],'url':BASE+'/'}, 'mainEntityOfPage':{'@id':BASE+path+'#page'}, 'inLanguage':'fa', 'isPartOf':{'@id':BASE+'/#website'},'keywords':[TOPICS[key] for key in item.get('topics',[])]}
            if images:
                schema['image'] = [image['url'] for image in images]
            if item.get('originalUrl'):
                schema['isBasedOn'] = item['originalUrl']
            if item.get('date'):
                schema['datePublished'] = item['date']
            if item.get('updated'):
                schema['dateModified'] = item['updated']
            if item.get('pdf'):
                schema['encoding'] = {'@type':'MediaObject','contentUrl':BASE+pdf_url,'encodingFormat':'application/pdf'}
            page_schema = {'@context':'https://schema.org','@type':'WebPage','@id':BASE+path+'#page','url':BASE+path,'name':item['title'],'inLanguage':'fa','isPartOf':{'@id':BASE+'/#website'},'mainEntity':{'@id':BASE+path+'#article'}}
            html = shell(item['title']+' | '+data['name'], item['description'], path, body, [person,schema,page_schema,breadcrumbs(BASE,'/'+kind+'/',heading,item['title'],path)], '../../', image=images[0] if images else None)
            if item.get('date') and kind == 'writings':
                html = html.replace('</head>', f'<meta property="article:published_time" content="{item["date"]}"></head>')
            if item.get('pdf'):
                viewer_version = sha256((ROOT/'assets/pdf-viewer.js').read_bytes()).hexdigest()[:10]
                html = html.replace('</body>', f'<script type="module" src="../../assets/pdf-viewer.js?v={viewer_version}"></script>\n</body>')
            (dest/'index.html').write_text(html)
            urls.append(path)
            for alias in item.get('aliases', []):
                old_dest = OUT/kind/alias
                old_dest.mkdir(parents=True)
                redirect_body = f'<main id="content" class="article"><h1>{text(item["title"])}</h1><p><a href="{path}">ادامه به یادداشت</a></p></main>'
                redirect_html = shell(item['title'], item['description'], path, redirect_body, person, '../../')
                redirect_html = redirect_html.replace('<meta charset="utf-8">', f'<meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={path}">')
                (old_dest/'index.html').write_text(redirect_html)
    sitemap_entries = []
    # Standalone pages are deliberately absent from navigation and collections.
    from content import read_markdown
    for source in sorted((ROOT/'content/pages').glob('*.md')):
        item, markdown_body = read_markdown(source)
        if not all(isinstance(item.get(key), str) and item[key].strip() for key in ('title', 'description')):
            raise ValueError(f'{source}: standalone pages need a title and description')
        item['markdown'] = markdown_body
        path = '/'+source.stem+'/'
        dest = OUT/source.stem
        dest.mkdir(parents=True, exist_ok=True)
        item.update(_source=source, _root=ROOT)
        rendered = render_markdown(item, dest)
        top = page_top(path, 'fa', data['name']) if path == '/galton/' else '<a class="back" href="../">'+e(data['name'])+'</a>'
        page_body = f'<main id="content" class="article">{top}<article><header><h1>{e(item["title"])}</h1></header><div class="prose">{rendered}</div></article></main>'
        page_schema = {'@context':'https://schema.org','@type':'WebPage','@id':BASE+path+'#page','name':item['title'],'description':item['description'],'url':BASE+path,'inLanguage':'fa','isPartOf':{'@id':BASE+'/#website'},'mainEntity':{'@id':BASE+path+'#article'}}
        article_schema = {'@context':'https://schema.org','@type':'Article','@id':BASE+path+'#article','headline':item['title'],'description':item['description'],'url':BASE+path,'inLanguage':'fa','author':{'@id':BASE+'/#person'},'mainEntityOfPage':{'@id':BASE+path+'#page'}}
        (dest/'index.html').write_text(shell(item['title']+' | '+data['name'], item['description'], path, page_body, [person,page_schema,article_schema,breadcrumbs(BASE,path,item['title'])], '../', og_type='article'))
        urls.append(path)
    # The four English counterparts use the same components and independent URLs.
    from content import read_json
    english = read_json(ROOT/'content/en/settings.json')
    en_name = data['englishName']
    person_en = person
    english_social_names = {'توییتر': 'X (formerly Twitter)', 'اینستاگرام': 'Instagram', 'تلگرام': 'Telegram'}
    english_socials = ''.join(f'<a href="{e(link["url"], quote=True)}">{icon(social_icons[link["title"]])}<span>{english_social_names[link["title"]]}</span></a>' for link in data.get('socialLinks', []))
    english_contacts = f'<div class="contact-links"><a href="mailto:{e(data["email"], quote=True)}">{icon("mail")}<bdi dir="ltr">{e(data["email"])}</bdi></a><a href="{e(data["linkedin"], quote=True)}">{icon("linkedin")}<span>LinkedIn</span></a>{english_socials}</div>'
    english_home = f'''<main id="content" class="home">
    <header class="identity"><div><h1>{e(en_name)}</h1><p class="english" lang="fa" dir="rtl">{e(data['name'])}</p></div>{language_tools('/en/', 'en')}</header>
    <nav class="home-index" aria-label="Site sections">
      <a href="/writings/">{icon('writing')}<span class="nav-title">Writings</span><span class="nav-caption">Published texts in Persian</span></a>
      <a href="/presentations/">{icon('presentation')}<span class="nav-title">Presentations</span><span class="nav-caption">Slides and conversations in Persian</span></a>
      <a href="./work/">{icon('work')}<span class="nav-title">Professional work</span><span class="nav-caption">Roles and career history</span></a>
    </nav>
    <section class="contact" aria-labelledby="contact-en"><h2 id="contact-en"><a href="./contact/">Contact</a></h2>{english_contacts}</section>
    <footer class="personal-footer"><p dir="ltr"><abbr title="Excel Engineer">EE</abbr><span>Excel Engineer :)</span></p><span class="handwritten-name" role="img" aria-label="Handwritten signature of Seyed Mustafa Afzouni"></span></footer>
  </main>'''
    en_root = OUT/'en'
    en_root.mkdir()
    home_schema_en = {'@context':'https://schema.org','@type':'ProfilePage','@id':BASE+'/en/#profile','url':BASE+'/en/','name':en_name,'inLanguage':'en','mainEntity':{'@id':BASE+'/#person'},'isPartOf':{'@id':BASE+'/#website'}}
    (en_root/'index.html').write_text(shell(en_name+' | Personal website', english['description'], '/en/', english_home, [person_en,home_schema_en], '../', lang='en'))
    urls.append('/en/')

    def english_breadcrumb(path, title):
        return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':'Home','item':BASE+'/en/'},
            {'@type':'ListItem','position':2,'name':title,'item':BASE+path}]}

    en_contact_path = '/en/contact/'
    en_contact_body = f'''<main id="content" class="collection contact-page">{page_top(en_contact_path, 'en', en_name)}
      <header class="collection-header">{icon('mail')}<h1>Contact</h1></header>{english_contacts}</main>'''
    en_contact_schema = {'@context':'https://schema.org','@type':'ContactPage','@id':BASE+en_contact_path+'#page','name':'Contact','description':english['contactDescription'],'url':BASE+en_contact_path,'inLanguage':'en','isPartOf':{'@id':BASE+'/#website'},'about':{'@id':BASE+'/#person'}}
    en_contact_dest = en_root/'contact'
    en_contact_dest.mkdir()
    (en_contact_dest/'index.html').write_text(shell('Contact | '+en_name, english['contactDescription'], en_contact_path, en_contact_body, [person_en,en_contact_schema,english_breadcrumb(en_contact_path,'Contact')], '../../', lang='en'))
    urls.append(en_contact_path)

    en_work_path = '/en/work/'
    work_entries_en = []
    for work in english['work']:
        legal = '<p class="work-legal">'+e(work['legalName'])+'</p>' if work.get('legalName') else ''
        roles = ''.join('<li><span>'+e(role['title'])+'</span><span class="work-period">'+e(role['period'])+'</span></li>' for role in work['roles'])
        work_entries_en.append(f'<li class="work-entry"><h2 class="work-name"><a href="{e(work["url"], quote=True)}">{e(work["title"])}</a></h2>{legal}<ul class="work-roles">{roles}</ul></li>')
    en_work_body = f'''<main id="content" class="collection">{page_top(en_work_path, 'en', en_name)}
      <header class="collection-header">{icon('work')}<h1>Professional work</h1></header>
      <p class="work-calendar-note">Gregorian years are approximate because the source records specify years without months.</p><ul>{''.join(work_entries_en)}</ul></main>'''
    en_work_schema = {'@context':'https://schema.org','@type':'CollectionPage','@id':BASE+en_work_path+'#page','name':'Professional work','description':english['workDescription'],'url':BASE+en_work_path,'inLanguage':'en','isPartOf':{'@id':BASE+'/#website'}}
    en_work_dest = en_root/'work'
    en_work_dest.mkdir()
    (en_work_dest/'index.html').write_text(shell('Professional work | '+en_name, english['workDescription'], en_work_path, en_work_body, [person_en,en_work_schema,english_breadcrumb(en_work_path,'Professional work')], '../../', lang='en'))
    urls.append(en_work_path)

    en_galton_source = ROOT/'content/pages/en/galton.md'
    en_galton_item, en_galton_markdown = read_markdown(en_galton_source)
    if not all(isinstance(en_galton_item.get(key), str) and en_galton_item[key].strip() for key in ('title','description')):
        raise ValueError(f'{en_galton_source}: title and description are required')
    en_galton_item.update(markdown=en_galton_markdown, _source=en_galton_source, _root=ROOT, _lang='en')
    en_galton_path = '/en/galton/'
    en_galton_dest = en_root/'galton'
    en_galton_dest.mkdir()
    en_galton_html = render_markdown(en_galton_item, en_galton_dest)
    en_galton_body = f'''<main id="content" class="article">{page_top(en_galton_path, 'en', en_name)}<article>
      <header><h1>{e(en_galton_item['title'])}</h1></header><div class="prose">{en_galton_html}</div></article></main>'''
    en_galton_page_schema = {'@context':'https://schema.org','@type':'WebPage','@id':BASE+en_galton_path+'#page','name':en_galton_item['title'],'description':en_galton_item['description'],'url':BASE+en_galton_path,'inLanguage':'en','isPartOf':{'@id':BASE+'/#website'},'mainEntity':{'@id':BASE+en_galton_path+'#article'}}
    en_galton_article_schema = {'@context':'https://schema.org','@type':'Article','@id':BASE+en_galton_path+'#article','headline':en_galton_item['title'],'description':en_galton_item['description'],'url':BASE+en_galton_path,'inLanguage':'en','author':{'@id':BASE+'/#person'},'mainEntityOfPage':{'@id':BASE+en_galton_path+'#page'}}
    (en_galton_dest/'index.html').write_text(shell(en_galton_item['title']+' | '+en_name, en_galton_item['description'], en_galton_path, en_galton_body, [person_en,en_galton_page_schema,en_galton_article_schema,english_breadcrumb(en_galton_path,en_galton_item['title'])], '../../', og_type='article', lang='en'))
    urls.append(en_galton_path)
    for path in urls:
        images = ''.join('<image:image><image:loc>'+e(image['url'])+'</image:loc></image:image>' for image in page_images.get(path, []))
        sitemap_entries.append('<url><loc>'+BASE+path+'</loc>'+images+'</url>')
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+''.join(sitemap_entries)+'</urlset>\n')
    (OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
    (OUT/'404.html').write_text(shell('صفحه پیدا نشد | سید مصطفی افزونی','صفحهٔ موردنظر پیدا نشد.','/404.html','<main id="content"><h1>صفحه پیدا نشد.</h1><p>ممکن است نشانی تغییر کرده باشد.</p><a href="/">بازگشت به صفحهٔ اصلی</a></main>',person, '/').replace('<meta name="theme-color"', '<meta name="robots" content="noindex">\n  <meta name="theme-color"'))
    if DEMO:
        for page in OUT.rglob('*.html'):
            page.write_text(page.read_text().replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex, nofollow">'))
        (OUT/'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    if data.get('customDomain') and not DEMO:
        domain = data['customDomain']
        if domain != urlsplit(BASE).netloc:
            raise ValueError('customDomain must match the siteUrl hostname')
        (OUT/'CNAME').write_text(domain+'\n')
    from check_site import check_site
    check_site(OUT)
    if TARGET.exists():
        shutil.rmtree(TARGET)
    OUT.rename(TARGET)
    print(f'Built and checked {len(urls)} page(s) in {TARGET}')

if __name__ == '__main__':
    try:
        build()
    except (ValueError, OSError) as exc:
        print(f'Build failed: {exc}', file=sys.stderr)
        sys.exit(1)
