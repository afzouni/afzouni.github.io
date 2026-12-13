import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET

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
        self.assertEqual(len(locations), 46)
        for loc in locations:
            self.assertTrue((self.output/loc.text.removeprefix('https://afzouni.ir/')).is_file())

    def test_contact_page_is_linked_and_crawlable(self):
        home = self.page('index.html')
        contact = self.page('contact/index.html')
        self.assertTrue(any(link.endswith('contact/') for link in home.links))
        self.assertEqual(contact.canonical, 'https://afzouni.ir/contact/')
        self.assertTrue(any(schema['@type'] == 'ContactPage' for schema in contact.schemas))
        self.assertIn('https://afzouni.ir/contact/', (self.output/'sitemap.xml').read_text())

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
