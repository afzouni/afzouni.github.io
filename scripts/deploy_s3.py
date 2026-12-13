#!/usr/bin/env python3
"""Publish the checked static output to the dedicated Arvan object-storage bucket."""
import hashlib
import json
import mimetypes
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'dist'
MANIFEST = '.site-manifest.json'
PAGES_ONLY = {'CNAME', '.nojekyll'}
MIME_TYPES = {'.woff2': 'font/woff2', '.webp': 'image/webp', '.svg': 'image/svg+xml'}


def missing_object(exc):
    return getattr(exc, 'response', {}).get('Error', {}).get('Code') in {'NoSuchKey', '404'}


def entries(root):
    if not (root / 'index.html').is_file():
        raise ValueError(f'{root}: build the site before deploying')
    result = {}
    for path in root.rglob('*'):
        if not path.is_file() or path.name in PAGES_ONLY:
            continue
        if path.is_symlink():
            raise ValueError(f'{path}: symlinks cannot be deployed')
        result[path.relative_to(root).as_posix()] = path
    return result


def content_type(key):
    return MIME_TYPES.get(Path(key).suffix) or mimetypes.guess_type(key)[0] or 'application/octet-stream'


def cache_control(key):
    if key.endswith('.html') or key in {'robots.txt', 'sitemap.xml'}:
        return 'no-cache, max-age=0'
    return 'public, max-age=3600'


def old_manifest(client, bucket):
    try:
        response = client.get_object(Bucket=bucket, Key=MANIFEST)
    except Exception as exc:
        if missing_object(exc):
            return set()
        raise
    data = json.loads(response['Body'].read())
    if not isinstance(data, list) or not all(isinstance(key, str) for key in data):
        raise ValueError('S3 deployment manifest is invalid')
    return set(data)


def publish(client, bucket, key, path, transfer=None):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    ctype, cache = content_type(key), cache_control(key)
    try:
        head = client.head_object(Bucket=bucket, Key=key)
    except Exception as exc:
        if not missing_object(exc):
            raise
    else:
        if (head.get('Metadata', {}).get('sha256') == digest
                and head.get('ContentType') == ctype
                and head.get('CacheControl') == cache):
            return False
    args = {
        'ACL': 'public-read',
        'ContentType': ctype,
        'CacheControl': cache,
        'Metadata': {'sha256': digest},
    }
    if transfer is None:
        client.upload_file(str(path), bucket, key, ExtraArgs=args)
    else:
        client.upload_file(str(path), bucket, key, ExtraArgs=args, Config=transfer)
    return True


def deploy(client, bucket, root=ROOT, transfer=None):
    current = entries(root)
    previous = old_manifest(client, bucket)
    uploaded = 0
    # A newly published HTML page must never refer to assets that are still missing.
    for phase in (False, True):
        keys = sorted(key for key in current if key.endswith('.html') == phase)
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = [pool.submit(publish, client, bucket, key, current[key], transfer) for key in keys]
            for future in as_completed(futures):
                uploaded += future.result()
    stale = previous - current.keys()
    for key in sorted(stale):
        client.delete_object(Bucket=bucket, Key=key)
    # Keep the manifest private. It records only objects owned by this deployment.
    client.put_object(Bucket=bucket, Key=MANIFEST,
                      Body=json.dumps(sorted(current), ensure_ascii=False).encode(),
                      ContentType='application/json', CacheControl='no-store', ACL='private')
    print(f'S3 published: {len(current)} files; uploaded {uploaded}, removed {len(stale)} stale files')


def main():
    import boto3
    from boto3.s3.transfer import TransferConfig
    from botocore.config import Config

    key = os.environ['S3_ACCESS_KEY']
    secret = os.environ['S3_SECRET_KEY']
    endpoint = os.environ.get('S3_ENDPOINT', 'https://s3.ir-central1.arvanstorage.ir')
    bucket = os.environ.get('S3_BUCKET', 'afzouni')
    client = boto3.client('s3', endpoint_url=endpoint, region_name='ir-central1',
                          aws_access_key_id=key, aws_secret_access_key=secret,
                          config=Config(signature_version='s3v4', s3={'addressing_style': 'path'},
                                        retries={'max_attempts': 5, 'mode': 'standard'}))
    deploy(client, bucket, transfer=TransferConfig(multipart_threshold=8 * 1024 * 1024,
                                                  max_concurrency=2))


if __name__ == '__main__':
    main()
