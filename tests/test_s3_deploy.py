import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from deploy_s3 import deploy, entries


class Missing(Exception):
    response = {'Error': {'Code': '404'}}


class S3Fake:
    def __init__(self):
        self.objects = {}
        self.uploaded = []
        self.deleted = []

    def get_object(self, Bucket, Key):
        if Key not in self.objects:
            raise Missing()
        return {'Body': io.BytesIO(self.objects[Key]['body'])}

    def head_object(self, Bucket, Key):
        if Key not in self.objects:
            raise Missing()
        return self.objects[Key]['head']

    def upload_file(self, Filename, Bucket, Key, ExtraArgs, **kwargs):
        self.uploaded.append(Key)
        self.objects[Key] = {
            'body': Path(Filename).read_bytes(),
            'head': {'Metadata': ExtraArgs['Metadata'],
                     'ContentType': ExtraArgs['ContentType'],
                     'CacheControl': ExtraArgs['CacheControl']},
            'acl': ExtraArgs['ACL'],
        }

    def delete_object(self, Bucket, Key):
        self.deleted.append(Key)
        del self.objects[Key]

    def put_object(self, Bucket, Key, Body, ContentType, CacheControl, ACL):
        self.objects[Key] = {'body': Body, 'head': {}, 'acl': ACL}


class S3DeployTests(unittest.TestCase):
    def test_publish_only_site_files_and_remove_previously_managed_stale_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'index.html').write_text('<h1>Home</h1>')
            (root / 'assets').mkdir()
            (root / 'assets/font.woff2').write_bytes(b'font')
            (root / 'CNAME').write_text('afzouni.ir')
            (root / '.nojekyll').touch()
            client = S3Fake()
            deploy(client, 'afzouni', root)
            self.assertEqual(set(client.uploaded), {'index.html', 'assets/font.woff2'})
            self.assertEqual(client.uploaded[-1], 'index.html')
            self.assertEqual(client.objects['assets/font.woff2']['head']['ContentType'], 'font/woff2')
            self.assertEqual(client.objects['index.html']['head']['CacheControl'], 'no-cache, max-age=0')
            self.assertEqual(client.objects['index.html']['acl'], 'public-read')
            self.assertEqual(client.objects['.site-manifest.json']['acl'], 'private')
            client.uploaded.clear()
            deploy(client, 'afzouni', root)
            self.assertEqual(client.uploaded, [])
            (root / 'assets/font.woff2').unlink()
            deploy(client, 'afzouni', root)
            self.assertEqual(client.deleted, ['assets/font.woff2'])
            self.assertNotIn('assets/font.woff2', client.objects)
            self.assertEqual(json.loads(client.objects['.site-manifest.json']['body']), ['index.html'])
            self.assertEqual(entries(root).keys(), {'index.html'})


if __name__ == '__main__':
    unittest.main()
