import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'scripts'))
import build
from check_site import Page, check_site
from content import load_content


class SEOTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        for folder in ['content', 'assets', 'public']:
            shutil.copytree(ROOT/folder, cls.root/folder)
        with patch.multiple(build, ROOT=cls.root, OUT=cls.root/'.build-output', TARGET=cls.root/'dist', DEMO=False):
            build.build()
        cls.output = cls.root/'dist'

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def page(self, path):
        page = Page()
        page.feed((self.output/path).read_text())
        return page

    def test_article_metadata_and_author_identity(self):
        page = self.page('writings/deploying-flask-in-production/index.html')
        article = next(x for x in page.schemas if x['@type'] == 'Article')
        self.assertEqual(article['author']['url'], 'https://afzouni.ir/')
        self.assertEqual(article['author']['name'], 'سید مصطفی افزونی')
        self.assertEqual(article['datePublished'], '2020-04-18')
        self.assertNotIn('dateModified', article)  # Never claim a new editorial date during a rebuild.
        self.assertIn('virgool.ir', article['isBasedOn'])
        self.assertEqual(page.meta['og:image'], [article['image'][0]])
        self.assertEqual(page.meta['twitter:card'], ['summary_large_image'])
        crumb = next(x for x in page.schemas if x['@type'] == 'BreadcrumbList')
        self.assertEqual(len(crumb['itemListElement']), 3)
        self.assertEqual(crumb['itemListElement'][-1]['item'], page.canonical)

    def test_crawlable_archives_and_image_sitemap(self):
        archive = self.page('writings/index.html')
        collection = next(x for x in archive.schemas if x['@type'] == 'CollectionPage')
        self.assertEqual(len(collection['mainEntity']['itemListElement']), 13)
        locations = ET.parse(self.output/'sitemap.xml').findall('.//{http://www.google.com/schemas/sitemap-image/1.1}loc')
        self.assertEqual(len(locations), 55)
        for loc in locations:
            self.assertTrue((self.output/loc.text.removeprefix('https://afzouni.ir/')).is_file())

    def test_contact_page_is_linked_and_crawlable(self):
        home = self.page('index.html')
        contact = self.page('contact/index.html')
        self.assertTrue(any(link.endswith('contact/') for link in home.links))
        self.assertEqual(contact.canonical, 'https://afzouni.ir/contact/')
        self.assertTrue(any(schema['@type'] == 'ContactPage' for schema in contact.schemas))
        self.assertIn('https://afzouni.ir/contact/', (self.output/'sitemap.xml').read_text())

    def test_galton_explainer_has_article_metadata(self):
        page = self.page('galton/index.html')
        self.assertEqual(page.canonical, 'https://afzouni.ir/galton/')
        self.assertEqual(page.meta['og:type'], ['article'])
        article = next(schema for schema in page.schemas if schema['@type'] == 'Article')
        self.assertEqual(article['author']['@id'], 'https://afzouni.ir/#person')
        self.assertNotIn('datePublished', article)
        self.assertTrue(any(schema['@type'] == 'BreadcrumbList' for schema in page.schemas))

    def test_presentation_uses_its_first_slide_as_share_image(self):
        page = self.page('presentations/online-gold-regulation/index.html')
        presentation = next(schema for schema in page.schemas if schema['@type'] == 'CreativeWork')
        self.assertEqual(page.meta['og:image'], [presentation['image'][0]])
        self.assertEqual(page.meta['twitter:card'], ['summary_large_image'])
        self.assertTrue(page.meta['og:image'][0].endswith('/1.webp'))

    def test_english_pages_have_reciprocal_languages_and_matching_navigation(self):
        pairs = [('', 'en/'), ('contact/', 'en/contact/'), ('work/', 'en/work/'), ('galton/', 'en/galton/')]
        for persian_path, english_path in pairs:
            with self.subTest(page=english_path):
                persian = (self.output/persian_path/'index.html').read_text()
                english = (self.output/english_path/'index.html').read_text()
                self.assertIn('<html lang="fa" dir="rtl">', persian)
                self.assertIn('<html lang="en" dir="ltr">', english)
                self.assertIn(f'href="/{english_path}" hreflang="en"', persian)
                self.assertIn(f'href="/{persian_path}" hreflang="fa"', english)
                for html in (persian, english):
                    self.assertIn(f'hreflang="fa" href="https://afzouni.ir/{persian_path}"', html)
                    self.assertIn(f'hreflang="en" href="https://afzouni.ir/{english_path}"', html)
                    self.assertLess(html.index('class="language-switch"'), html.index('class="site-address"'))
                    self.assertIn('class="ambient"', html)
        galton = self.page('en/galton/index.html')
        self.assertEqual(galton.meta['og:type'], ['article'])
        self.assertIn('<math', (self.output/'en/galton/index.html').read_text())
        self.assertIn('https://afzouni.ir/en/galton/', (self.output/'sitemap.xml').read_text())
        self.assertEqual(self.page('en/index.html').meta['og:site_name'], ['Seyed Mustafa Afzouni'])
        self.assertEqual(self.page('index.html').meta['og:site_name'], ['سید مصطفی افزونی'])
        persian_person = next(schema for schema in self.page('index.html').schemas if schema['@type'] == 'Person')
        english_person = next(schema for schema in self.page('en/index.html').schemas if schema['@type'] == 'Person')
        self.assertEqual(english_person, persian_person)
        work = (self.output/'en/work/index.html').read_text()
        self.assertIn('2020–present', work)
        self.assertIn('Gregorian years are approximate', work)
        self.assertNotIn('1405 SH', work)

    def test_external_links_and_ambient_pattern_across_pages(self):
        class Anchors(HTMLParser):
            def __init__(self):
                super().__init__()
                self.items = []
            def handle_starttag(self, tag, attrs):
                if tag == 'a':
                    self.items.append(dict(attrs))
        for page in self.output.rglob('*.html'):
            html = page.read_text()
            self.assertEqual(html.count('class="ambient"'), 1, page)
            footer = ('<footer class="site-footer"><a href="/en/galton/">About this falling pattern</a></footer>'
                      if '<html lang="en"' in html else
                      '<footer class="site-footer"><a href="/galton/">دربارهٔ این بارش</a></footer>')
            self.assertIn(footer, html, page)
            anchors = Anchors()
            anchors.feed(html)
            for attrs in anchors.items:
                url = urlsplit(attrs.get('href', ''))
                if url.scheme in ('http', 'https') and url.hostname not in ('afzouni.ir', 'www.afzouni.ir'):
                    self.assertEqual(attrs.get('target'), '_blank', (page, url.geturl()))
                    self.assertTrue({'nofollow', 'noopener', 'noreferrer'} <= set(attrs.get('rel', '').split()), (page, url.geturl()))
        self.assertIn('fill="currentColor"', (self.output/'index.html').read_text())

    def test_images_have_dimensions_and_loading_priority(self):
        page = self.page('writings/deploying-flask-in-production/index.html')
        self.assertEqual(len(page.images), 7)
        self.assertEqual(page.images[0]['loading'], 'eager')
        self.assertEqual(page.images[0]['fetchpriority'], 'high')
        self.assertTrue(all(image['loading'] == 'lazy' for image in page.images[1:]))
        self.assertTrue(all(int(image['width']) > 0 and int(image['height']) > 0 for image in page.images))
        self.assertEqual(page.headings[1], 'h2')

    def test_redirects_and_filters_use_the_canonical_collection(self):
        alias = self.page('writings/ak2zojl3bx6r/index.html')
        self.assertTrue(alias.redirect)
        self.assertEqual(alias.canonical, 'https://afzouni.ir/writings/getting-fiber-internet/')
        self.assertTrue(any('noindex' in value for value in alias.meta['robots']))
        archive = self.page('writings/index.html')
        self.assertEqual(archive.canonical, 'https://afzouni.ir/writings/')
        self.assertTrue(any('?topic=' in link for link in archive.links))

    def test_missing_metadata_is_rejected_before_publication(self):
        path = self.output/'work/index.html'
        previous = path.read_text()
        path.write_text(previous.replace('name="description"', 'name="missing-description"'))
        try:
            with self.assertRaisesRegex(ValueError, 'description'):
                check_site(self.output)
        finally:
            path.write_text(previous)

    def test_related_links_and_descriptions_are_valid(self):
        data = load_content(ROOT)
        for item in data['writings']+data['presentations']:
            self.assertNotEqual(item['description'], item['title'])
        page = self.page('writings/compiling-python-with-cython/index.html')
        self.assertIn('/writings/deploying-flask-in-production/', page.links)
        self.assertIn('/writings/transparency-in-cryptography/', page.links)


if __name__ == '__main__':
    unittest.main()
