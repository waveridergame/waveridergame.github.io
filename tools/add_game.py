#!/usr/bin/env python3
"""Add one game to waveridergame.github.io, then rebuild every page.

python3 tools/add_game.py --name "Slope Rider" --iframe https://game.azgame.io/slope-rider/ \
    --image ~/Downloads/slope-rider.png --content post.html \
    [--slug slope-rider] [--title "Slope Rider - Play Online Free"] [--description "165-char meta"] [--date 2026-12-16]

- makes the unique thumbnails (512 / 141 / 90 webp) with tools/thumb.py
- saves the article to content/<slug>.html (the body under the H1: H2, H3, p, ul ...)
- adds or updates the entry in data/games.json (newest first in "New Games")
- rebuilds index.html, every game page, sitemap.xml, robots.txt and rs/js/games.js
"""
import argparse, json, os, re, shutil, subprocess, sys
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from thumb import make

ap = argparse.ArgumentParser()
ap.add_argument('--name', required=True); ap.add_argument('--iframe', required=True); ap.add_argument('--image', required=True)
ap.add_argument('--slug'); ap.add_argument('--title'); ap.add_argument('--description'); ap.add_argument('--keywords')
ap.add_argument('--content', help='HTML file with the article body'); ap.add_argument('--date', default=date.today().isoformat())
a = ap.parse_args()

slug = a.slug or re.sub('[^a-z0-9]+', '-', a.name.lower()).strip('-')
cfg_path = os.path.join(ROOT, 'data/games.json')
cfg = json.load(open(cfg_path, encoding='utf-8'))
make(os.path.expanduser(a.image), slug, os.path.join(ROOT, 'rs/imgs'))
if a.content:
    shutil.copy(os.path.expanduser(a.content), os.path.join(ROOT, 'content', slug + '.html'))
entry = {'slug': slug, 'name': a.name, 'title': a.title or '%s - Wave Rider' % a.name,
         'description': a.description or '%s - Wave Rider' % a.name, 'keywords': a.keywords or a.name.lower(),
         'iframe': a.iframe, 'image': slug + '.webp', 'date': a.date}
old = [g for g in cfg['games'] if g['slug'] == slug]
if old: old[0].update(entry); print('updated', slug)
else: cfg['games'].append(entry); print('added', slug)
json.dump(cfg, open(cfg_path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
subprocess.run([sys.executable, os.path.join(ROOT, 'tools/build.py')], check=True)
