#!/usr/bin/env python3
"""Create an unpublished content folder; also editable manually in GitHub."""
import argparse
import shutil
from pathlib import Path
from content import SLUG

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description='ساخت پوشهٔ پیش‌نویس محتوا')
parser.add_argument('kind', choices=['writing','external-writing','presentation'])
parser.add_argument('slug')
args = parser.parse_args()
if not SLUG.fullmatch(args.slug):
    parser.error('slug باید از حروف کوچک انگلیسی، عدد و خط تیره تشکیل شود')
collection = 'presentations' if args.kind == 'presentation' else 'writings'
dest = ROOT/'content'/collection/args.slug
if dest.exists():
    parser.error(f'پوشه از قبل وجود دارد: {dest}')
shutil.copytree(ROOT/'templates'/args.kind, dest)
print(f'پیش‌نویس ساخته شد: {dest}')
