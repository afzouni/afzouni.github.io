#!/usr/bin/env python3
"""Create an unpublished Markdown draft; also editable manually in GitHub."""
import argparse
import shutil
from pathlib import Path
from content import SLUG

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description='ساخت فایل Markdown پیش‌نویس')
parser.add_argument('kind', choices=['writing','external-writing','presentation'])
parser.add_argument('slug')
args = parser.parse_args()
if not SLUG.fullmatch(args.slug):
    parser.error('slug باید از حروف کوچک انگلیسی، عدد و خط تیره تشکیل شود')
collection = 'presentations' if args.kind == 'presentation' else 'writings'
dest = ROOT/'content'/collection/(args.slug+'.md')
if dest.exists():
    parser.error(f'فایل از قبل وجود دارد: {dest}')
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(ROOT/'templates'/(args.kind+'.md'), dest)
print(f'پیش‌نویس ساخته شد: {dest}')
