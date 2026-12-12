import json
import shutil
import sys
import tempfile
import unittest
from html import unescape
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'scripts'))
import build
from content import load_content, local_file
from markdown_content import render


class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root/'content').mkdir()
        settings = json.loads((ROOT/'content/settings.json').read_text())
        (self.root/'content/settings.json').write_text(json.dumps(settings))

    def tearDown(self):
        self.tmp.cleanup()

    def item(self, collection, slug, **values):
        folder = self.root/'content'/collection/slug
        folder.mkdir(parents=True)
        meta = {'title':'نمونهٔ آزمون','source':'منبع آزمون','topics':['technology'],'status':'published', **values}
        (folder/'meta.json').write_text(json.dumps(meta))
        return folder

    def test_existing_content_migrated_without_loss(self):
        data = load_content(ROOT)
        self.assertEqual([len(data[k]) for k in ['writings','presentations','conversations']], [13,7,1])
        local = next(x for x in data['writings'] if x['_local'])
        self.assertEqual(local['slug'], 'digital-economy-regulation')
        self.assertEqual(local['markdown'].count('\n## '), 6)
        self.assertEqual(len([x for x in data['writings'] if not x['_local']]), 12)

    def test_drafts_do_not_require_complete_assets_and_never_publish(self):
        folder = self.item('presentations','unfinished',status='draft',pdf='missing.pdf')
        (folder/'index.md').write_text('PRIVATE DRAFT CONTENT')
        self.assertEqual(load_content(self.root)['presentations'], [])

    def test_published_pdf_must_exist_and_be_inside_folder(self):
        self.item('presentations','talk',pdf='../missing.pdf')
        with self.assertRaisesRegex(ValueError, 'attachment'):
            load_content(self.root)

    def test_bad_date_topic_and_slug_are_rejected(self):
        for field,value in [('date','1405/01/01'),('topics',['fourth-category']),('status','public')]:
            with self.subTest(field=field):
                folder = self.item('presentations','talk',**{field:value})
                with self.assertRaises(ValueError):
                    load_content(self.root)
                shutil.rmtree(folder)
        self.item('presentations','Bad Slug')
        with self.assertRaises(ValueError):
            load_content(self.root)

    def test_markdown_preserves_code_and_copies_only_referenced_assets(self):
        folder = self.item('writings','article',kind='local')
        (folder/'figure.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        (folder/'unreferenced.pdf').write_bytes(b'%PDF-1.4\n')
        source = '## عنوان\n\nمتن **پررنگ** و Python.\n\n- مورد اول\n- مورد دوم\n\n```python\nprint("hello")\n```\n\n![شکل](figure.svg)\n'
        (folder/'index.md').write_text(source)
        item = load_content(self.root)['writings'][0]
        dest = self.root/'output';dest.mkdir()
        html = render(item,dest)
        self.assertIn('<strong>پررنگ</strong>', html)
        self.assertIn('<ul>', html)
        self.assertIn('<pre><code', html)
        self.assertIn('print("hello")', unescape(html))
        self.assertTrue((dest/'figure.svg').exists())
        self.assertFalse((dest/'unreferenced.pdf').exists())
        self.assertFalse((dest/'meta.json').exists())

    def test_full_build_has_pdf_page_and_excludes_drafts(self):
        shutil.copytree(ROOT/'assets',self.root/'assets')
        article = self.item('writings','article',kind='local')
        (article/'index.md').write_text('## عنوان\n\nمتن منتشرشده.')
        talk = self.item('presentations','talk',pdf='slides.pdf')
        # Header-only binary fixture tests asset routing, not PDF rendering.
        (talk/'slides.pdf').write_bytes(b'%PDF-1.4\n%%EOF\n')
        self.item('writings','secret',kind='local',status='draft')
        with patch.multiple(build,ROOT=self.root,TARGET=self.root/'dist',OUT=self.root/'.build-output',DEMO=False):
            build.build()
            html = (self.root/'dist/presentations/talk/index.html').read_text()
            self.assertIn('slides.pdf',html)
            self.assertIn('application/pdf',html)
            self.assertTrue((self.root/'dist/presentations/talk/slides.pdf').exists())
            self.assertFalse((self.root/'dist/writings/secret').exists())
            self.assertFalse(list((self.root/'dist').rglob('meta.json')))
            previous = (self.root/'dist/index.html').read_bytes()
            (article/'index.md').write_text('# Invalid duplicate title')
            with self.assertRaises(ValueError):
                build.build()
            self.assertEqual((self.root/'dist/index.html').read_bytes(),previous)


if __name__ == '__main__':
    unittest.main()
