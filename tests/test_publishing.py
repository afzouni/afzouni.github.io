import json
import yaml
import shutil
import sys
import tempfile
import unittest
import fitz
from html import unescape
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'scripts'))
import build
from content import load_content, read_markdown
from markdown_content import render
from wait_for_legacy_pages import pending_legacy_runs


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
        path = self.root/'content'/collection/(slug+'.md')
        path.parent.mkdir(parents=True,exist_ok=True)
        meta = {'title':f'نمونهٔ {collection} {slug}','source':'منبع آزمون','topics':['technology'],'status':'published', **values}
        path.write_text('---\n'+yaml.safe_dump(meta,allow_unicode=True)+'---\n')
        return path

    def body(self, path, text):
        path.write_text(path.read_text()+text)

    def asset(self, name, data):
        path = self.root/'public/files'/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
        return path

    def test_yaml_front_matter_and_automatic_discovery(self):
        path = self.item('writings','new-article',date='2026-12-12')
        self.body(path, '## Heading\n\nAutomatically discovered.')
        # Unquoted ISO dates are valid YAML, too.
        path.write_text(path.read_text().replace("'2026-12-12'", '2026-12-12'))
        item = load_content(self.root)['writings'][0]
        self.assertEqual(item['date'], '2026-12-12')
        self.assertEqual(item['slug'], 'new-article')
        self.assertIn('Automatically discovered.', item['markdown'])
        for invalid in ['No front matter', '---\ntitle: unfinished', '---\n[not, a, mapping]\n---', '---\ntitle: [broken\n---']:
            path.write_text(invalid)
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                read_markdown(path)

    def test_aliases_cannot_overwrite_published_routes(self):
        self.item('presentations', 'talk', aliases=['talk'])
        with self.assertRaisesRegex(ValueError, 'conflicting alias'):
            load_content(self.root)

    def test_only_unfinished_legacy_run_for_this_commit_delays_deployment(self):
        runs = [
            {'head_sha':'current','name':'pages build and deployment','status':'in_progress'},
            {'head_sha':'old','name':'pages build and deployment','status':'in_progress'},
            {'head_sha':'current','name':'Build and publish website','status':'in_progress'},
            {'head_sha':'current','name':'pages build and deployment','status':'completed'}]
        self.assertEqual(pending_legacy_runs(runs, 'current'), [runs[0]])
        self.assertEqual(pending_legacy_runs(runs, 'new'), [])

    def test_existing_content_migrated_without_loss(self):
        data = load_content(ROOT)
        self.assertEqual([len(data[k]) for k in ['writings','presentations','conversations']], [13,9,1])
        local = next(x for x in data['writings'] if x['slug'] == 'digital-economy-regulation')
        self.assertEqual(local['slug'], 'digital-economy-regulation')
        self.assertEqual(local['markdown'].count('\n## '), 6)
        self.assertTrue(all(x['_local'] for x in data['writings']))
        imported = [x for x in data['writings'] if 'virgool.ir' in x.get('originalUrl', '')]
        self.assertEqual(len(imported), 12)
        self.assertEqual(sum(x['markdown'].count('](/files/') for x in imported), 46)
        self.assertTrue(all(len(x['markdown']) > 1000 for x in imported))

    def test_drafts_do_not_require_complete_assets_and_never_publish(self):
        folder = self.item('presentations','unfinished',status='draft',pdf='/files/missing.pdf')
        self.body(folder, 'PRIVATE DRAFT CONTENT')
        self.assertEqual(load_content(self.root)['presentations'], [])

    def test_published_pdf_must_exist_and_be_inside_public_files(self):
        self.item('presentations','talk',pdf='/files/../missing.pdf')
        with self.assertRaisesRegex(ValueError, 'attachment'):
            load_content(self.root)

    def test_bad_date_topic_and_slug_are_rejected(self):
        for field,value in [('date','1405/01/01'),('topics',['fourth-category']),('status','public')]:
            with self.subTest(field=field):
                folder = self.item('presentations','talk',**{field:value})
                with self.assertRaises(ValueError):
                    load_content(self.root)
                folder.unlink()
        self.item('presentations','Bad Slug')
        with self.assertRaises(ValueError):
            load_content(self.root)

    def test_markdown_preserves_code_and_copies_only_referenced_assets(self):
        folder = self.item('writings','article',kind='local')
        self.asset('figure.svg', b'<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.asset('unreferenced.pdf', b'%PDF-1.4\n')
        source = '## عنوان\n\nمتن **پررنگ** و Python.\n\n- مورد اول\n- مورد دوم\n\n```python\nprint("hello")\n```\n\n![شکل](/files/figure.svg)\n'
        self.body(folder, source)
        item = load_content(self.root)['writings'][0]
        dest = self.root/'output/writings/article';dest.mkdir(parents=True)
        html = render(item,dest)
        self.assertIn('<strong>پررنگ</strong>', html)
        self.assertIn('<ul>', html)
        self.assertIn('<pre><code', html)
        self.assertIn('print("hello")', unescape(html))
        self.assertTrue((self.root/'output/files/figure.svg').exists())
        self.assertFalse((self.root/'output/files/unreferenced.pdf').exists())
        self.assertFalse((dest/'meta.json').exists())

    def test_full_build_has_pdf_page_and_excludes_drafts(self):
        shutil.copytree(ROOT/'assets',self.root/'assets')
        shutil.copytree(ROOT/'content/pages',self.root/'content/pages')
        shutil.copytree(ROOT/'content/en',self.root/'content/en')
        article = self.item('writings','article',kind='local',originalUrl='https://virgool.ir/@afzouni/original',aliases=['old-article'])
        self.body(article, '## عنوان\n\nمتن منتشرشده.')
        talk = self.item('presentations','talk',pdf='/files/slides.pdf')
        with fitz.open() as pdf:
            page = pdf.new_page(width=400, height=225)
            page.insert_text((40, 80), 'One slide')
            self.asset('slides.pdf', pdf.tobytes())
        self.item('writings','secret',kind='local',status='draft',pdf='/files/secret.pdf')
        self.asset('secret.pdf', b'%PDF-1.4\nPRIVATE DRAFT FILE')
        with patch.multiple(build,ROOT=self.root,TARGET=self.root/'dist',OUT=self.root/'.build-output',DEMO=False):
            build.build()
            html = (self.root/'dist/presentations/talk/index.html').read_text()
            self.assertIn('slides.pdf',html)
            self.assertIn('application/pdf',html)
            self.assertRegex(html, r'data-slide-path="/files/slides/talk-[a-f0-9]{12}/"')
            self.assertIn('data-page-count="1"', html)
            self.assertIn('1.webp', html)
            self.assertTrue(next((self.root/'dist/files/slides').glob('talk-*/1.webp')).is_file())
            self.assertIn('data-pdf-prev', html)
            self.assertIn('data-pdf-next', html)
            self.assertIn('pdf-viewer.js', html)
            self.assertIn(' download>', html)
            article_html = (self.root/'dist/writings/article/index.html').read_text()
            self.assertGreater(article_html.index('class="article-source"'), article_html.index('متن منتشرشده.'))
            self.assertIn('https://virgool.ir/@afzouni/original', article_html)
            redirect = (self.root/'dist/writings/old-article/index.html').read_text()
            self.assertIn('http-equiv="refresh"', redirect)
            self.assertIn('url=/writings/article/', redirect)
            self.assertNotIn('/writings/old-article/', (self.root/'dist/sitemap.xml').read_text())
            self.assertTrue((self.root/'dist/files/slides.pdf').exists())
            self.assertFalse((self.root/'dist/writings/secret').exists())
            self.assertFalse((self.root/'dist/files/secret.pdf').exists())
            self.assertFalse(list((self.root/'dist').rglob('meta.json')))
            previous = (self.root/'dist/index.html').read_bytes()
            self.body(article, '\n# Invalid duplicate title')
            with self.assertRaises(ValueError):
                build.build()
            self.assertEqual((self.root/'dist/index.html').read_bytes(),previous)


if __name__ == '__main__':
    unittest.main()
