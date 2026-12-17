#!/usr/bin/env python3
"""Build every page of waveridergame.github.io from data/games.json + content/*.html.

  python3 tools/build.py            -> writes the live site into the repo root
  python3 tools/build.py --demo DIR -> writes a preview copy with .html links into DIR
"""
import json, re, os, sys, html, shutil
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = '--demo' in sys.argv
OUT = sys.argv[sys.argv.index('--demo') + 1] if DEMO else ROOT

cfg = json.load(open(os.path.join(ROOT, 'data/games.json'), encoding='utf-8'))
S, HOME, GAMES = cfg['site'], cfg['home'], cfg['games']
BY = {g['slug']: g for g in GAMES}
CATS = cfg.get('categories', [])
CAT = {c['slug']: c for c in CATS}
LISTS = {c['slug']: c for c in CATS + [cfg['new_games']]} if 'new_games' in cfg else {c['slug']: c for c in CATS}
PER_PAGE = 40
NEWEST = sorted(GAMES, key=lambda g: g.get('date') or '', reverse=True)

def url(slug):            # link used inside pages
    if DEMO: return 'index.html' if not slug else slug + '.html'
    return '/' if not slug else '/' + slug
def abs_url(slug): return S['domain'] + ('/' if not slug else '/' + slug)
def img(name, size=''):
    base, _ = os.path.splitext(name); return 'rs/imgs/%s%s.webp' % (base, '-' + size if size else '')
esc = lambda s: html.escape(s or '', quote=True)

ICON = {
 'like': '<svg viewBox="0 0 24 24"><path d="M2 21h4V9H2v12zm20-11a2 2 0 0 0-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 8 6 8.5 6 9v10a2 2 0 0 0 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1.2-.7v-2z"/></svg>',
 'dislike': '<svg viewBox="0 0 24 24"><path d="M22 3h-4v12h4V3zM2 14a2 2 0 0 0 2 2h6.3l-1 4.6v.3c0 .4.2.8.4 1.1l1.1 1 6.6-6.6c.4-.4.6-.9.6-1.4V5a2 2 0 0 0-2-2H7c-.8 0-1.5.5-1.8 1.2l-3 7.1L2 12v2z"/></svg>',
 'theater': '<svg viewBox="0 0 24 24"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm1 2v10h16V7H4z"/></svg>',
 'fullscreen': '<svg viewBox="0 0 24 24"><path d="M3 3h6v2H5v4H3V3zm12 0h6v6h-2V5h-4V3zM3 15h2v4h4v2H3v-6zm16 0h2v6h-6v-2h4v-4z"/></svg>',
 'search': '<svg width="20" height="20" viewBox="0 0 24 24"><path fill="#0b1b26" d="M10 2a8 8 0 0 1 6.3 12.9l5.4 5.4-1.4 1.4-5.4-5.4A8 8 0 1 1 10 2zm0 2a6 6 0 1 0 0 12 6 6 0 0 0 0-12z"/></svg>',
}

def thumb(g, size):
    return ('<a class="thumb" href="%s" title="%s"><img src="%s" alt="%s" width="%s" height="%s" loading="lazy">'
            '<span class="name">%s</span></a>') % (url(g['slug']), esc(g['name']), img(g['image'], size), esc(g['name']), size, size, esc(g['name']))

def search_box(): return ('<form class="search" role="search"><input type="search" placeholder="Search" aria-label="Search games">'
                          '<button type="submit" aria-label="Search">%s</button><div class="search-results hidden"></div></form>') % ICON['search']

def toc_and_ids(body):
    heads = []
    def sub(m):
        lvl, inner = m.group(1), m.group(2)
        text = re.sub('<[^>]+>', '', html.unescape(inner)).strip()
        hid = re.sub('[^a-z0-9]+', '-', text.lower()).strip('-')[:60]
        heads.append((lvl, hid, text)); return '<h%s id="%s">%s</h%s>' % (lvl, hid, inner, lvl)
    body = re.sub(r'<h([23])>(.*?)</h\1>', sub, body, flags=re.S)
    if len(heads) < 3: return body
    items = ''.join('<li class="h%s"><a href="#%s">%s</a></li>' % (l, i, esc(t)) for l, i, t in heads)
    toc = '<nav class="toc" aria-label="Contents"><b>Contents</b><ul>%s</ul></nav>' % items
    # place after the first paragraph that follows the first heading/intro
    m = re.search(r'</p>', body)
    return body[:m.end()] + toc + body[m.end():] if m else toc + body

def menu_html(active):
    out = []
    for m in S['menu']:
        if m in LISTS: name = LISTS[m]['name']
        elif m in BY: name = BY[m]['name']
        else: continue
        out.append('<a href="%s"%s>%s</a>' % (url(m), ' class="active"' if m == active else '', esc(name)))
    return ''.join(out)

def shell_top(item, slug, schema, og_img, active):
    name = item['name']; menu = menu_html(active)
    return f'''<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(item['title'])}</title>
<meta name="description" content="{esc(item['description'])}">
<meta name="keywords" content="{esc(item.get('keywords') or name.lower())}">
<link rel="canonical" href="{abs_url(slug)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#03111c">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(S['name'])}">
<meta property="og:title" content="{esc(item['title'])}">
<meta property="og:description" content="{esc(item['description'])}">
<meta property="og:url" content="{abs_url(slug)}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og_img}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="rs/brand/favicon-192.png">
<link rel="apple-touch-icon" href="rs/brand/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="rs/css/style.css">
<meta name="google-site-verification" content="{S['gsc']}">
<script async src="https://www.googletagmanager.com/gtag/js?id={S['ga4']}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{S['ga4']}');</script>
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body>
<header class="site-header"><div class="container">
  <a class="logo" href="{url('')}" aria-label="Wave Rider home"><img src="rs/brand/logo-h120.png" alt="Wave Rider" width="198" height="60"></a>
  <nav class="main-nav" aria-label="Main">{menu}</nav>
  {search_box()}
  <button class="menu-btn" type="button" aria-label="Open menu"><span></span><span></span><span></span></button>
</div></header>
<div class="overlay"></div>
<nav class="nav-mobile" aria-label="Mobile"><button class="close" type="button" aria-label="Close menu">&times;</button>{search_box()}<a href="{url('')}">Home</a>{menu}</nav>

'''

def shell_bottom():
    return '''<footer class="site-footer"><img src="rs/brand/logo-h120.png" alt="Wave Rider" width="132" height="40" loading="lazy">waveridergame.github.io</footer>
<button class="to-top" type="button" aria-label="Back to top">&uarr;</button>
<script src="rs/js/games.js"></script>
<script src="rs/js/main.js"></script>
</body>
</html>
'''

def crumb_schema(parts):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": abs_url(sl)} for i, (n, sl) in enumerate(parts)]}

def fix_links(body):
    return re.sub(r'href="/([a-z0-9-]*)"', lambda m: 'href="%s"' % url(m.group(1)), body) if DEMO else body

def page(item, slug, content):
    is_home = slug == ''
    name = item['name']
    home_card = dict(HOME, slug='')
    others = ([] if is_home else [home_card]) + [g for g in NEWEST if g['slug'] != slug]
    side = [BY[s] for s in S['popular'] if s in BY and s != slug]
    side += [g for g in others if g not in side and g['slug'] != slug]
    side = side[:6]
    right = [g for g in others if g not in side and g['slug'] != slug][:6]
    i = 0
    while len(right) < 6 and others:      # few games yet: repeat newest to keep the column full
        g = others[i % len(others)]; i += 1
        if g not in right: right.append(g)
        elif i > 3 * len(others): break
    og_img = S['domain'] + '/rs/brand/banner.jpg' if is_home else S['domain'] + '/' + img(item['image'])
    cat = CAT.get(item.get('category'))
    if is_home:
        crumbs = '<span>Home</span>'
        schema = {"@context": "https://schema.org", "@type": "WebSite", "name": S['name'], "url": abs_url('')}
    else:
        parts = [('Home', '')] + ([(cat['name'], cat['slug'])] if cat else []) + [(name, slug)]
        crumbs = ''.join('<a href="%s">%s</a>' % (url(sl), esc(n)) for n, sl in parts[:-1]) + '<span>%s</span>' % esc(name)
        schema = crumb_schema(parts)
    body = fix_links(toc_and_ids(content.strip()) if content.strip() else '')
    tags = ('<div class="tags">%s</div>' % ''.join('<a href="%s">%s</a>' % (url(c['slug']), esc(c['name'].lower())) for c in [cat] if c)) if cat else ''
    bar = ''.join('<button type="button" data-act="%s" aria-label="%s">%s<span class="label">%s</span></button>' % (a, a.title(), ICON[a], lab)
                  for a, lab in (('like', ''), ('dislike', ''), ('theater', 'Theater'), ('fullscreen', 'Fullscreen')))
    return shell_top(item, slug, schema, og_img, '' if is_home else slug) + f'''<main>
<section class="play-area">
  <div class="side-games">{''.join(thumb(g, '90') for g in side)}</div>
  <div class="game-box" data-slug="{slug or 'wave-rider'}">
    <div class="frame" data-src="{esc(item['iframe'])}" data-title="{esc(name)}">
      <div class="blur" style="background-image:url({img(item.get('cover') or item['image'])})"></div>
      <div class="start"><img src="{img(item['image'])}" alt="{esc(name)}" width="130" height="130"><button class="play-btn" type="button">Play Now</button></div>
    </div>
    <div class="game-bar"><span class="title">{esc(name)}</span>{bar}</div>
  </div>
  <div class="side-games side-right">{''.join(thumb(g, '90') for g in right)}</div>
</section>

<h2 class="section-title">New Games</h2>
<div class="grid">{''.join(thumb(g, '141') for g in others[:16])}</div>

<article class="text-area">
  <div class="breadcrumb">{crumbs}</div>
  <h1>{esc(name)}</h1>
  {body}
  {tags}
</article>
</main>
''' + shell_bottom()

def list_games(lst):
    home_card = dict(HOME, slug='')
    pool = [home_card] + NEWEST
    if lst['slug'] == cfg.get('new_games', {}).get('slug'): return NEWEST   # newest first
    return [g for g in pool if g.get('category') == lst['slug']]

def list_pages(lst, content):
    games = list_games(lst); pages = max(1, -(-len(games) // PER_PAGE)); out = []
    for n in range(1, pages + 1):
        slug = lst['slug'] if n == 1 else '%s-%d' % (lst['slug'], n)
        chunk = games[(n - 1) * PER_PAGE: n * PER_PAGE]
        item = dict(lst, title=lst['title'] + ('' if n == 1 else ' - Page %d' % n))
        parts = [('Home', ''), (lst['name'], lst['slug'])]
        schema = crumb_schema(parts)
        nav = ''
        if pages > 1:
            nav = '<nav class="pager">' + ''.join('<a href="%s"%s>%d</a>' % (url(lst['slug'] if k == 1 else '%s-%d' % (lst['slug'], k)), ' class="on"' if k == n else '', k) for k in range(1, pages + 1)) + '</nav>'
        body = fix_links(toc_and_ids(content.strip())) if (n == 1 and content.strip()) else ''
        html_ = shell_top(item, slug, schema, S['domain'] + '/rs/brand/banner.jpg', lst['slug']) + f'''<main>
<div class="list-title">{esc(lst['name'])}</div>
<div class="grid grid-list">{''.join(thumb(g, '141') for g in chunk)}</div>
{nav}
<article class="text-area">
  <div class="breadcrumb"><a href="{url('')}">Home</a><span>{esc(lst['name'])}</span></div>
  <h1>{esc(lst.get('h1') or lst['name'])}</h1>
  {body}
</article>
</main>
''' + shell_bottom()
        out.append((slug, html_))
    return out

def build():
    os.makedirs(OUT, exist_ok=True)
    if DEMO:
        for d in ('rs',):
            if os.path.abspath(OUT) != ROOT:
                shutil.copytree(os.path.join(ROOT, d), os.path.join(OUT, d), dirs_exist_ok=True)
    js = [{'n': g['name'], 'u': url(g['slug']), 'i': img(g['image'], '90')} for g in NEWEST]
    js.insert(0, {'n': HOME['name'], 'u': url(''), 'i': img(HOME['image'], '90')})
    open(os.path.join(OUT, 'rs/js/games.js'), 'w', encoding='utf-8').write('window.WR_GAMES=' + json.dumps(js, ensure_ascii=False) + ';\n')
    read = lambda n: open(os.path.join(ROOT, 'content', n + '.html'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'content', n + '.html')) else ''
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page(HOME, '', read('home')))
    for g in GAMES:
        open(os.path.join(OUT, g['slug'] + '.html'), 'w', encoding='utf-8').write(page(g, g['slug'], read(g['slug'])))
    list_urls = []
    for lst in LISTS.values():
        for sl, h in list_pages(lst, read(lst['slug'])):
            open(os.path.join(OUT, sl + '.html'), 'w', encoding='utf-8').write(h); list_urls.append(sl)
    if not DEMO:
        today = date.today().isoformat()
        urls = ['  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>' % (abs_url(''), today)]
        urls += ['  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>' % (abs_url(sl), today) for sl in list_urls]
        urls += ['  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>' % (abs_url(g['slug']), g.get('date') or today) for g in NEWEST]
        open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(urls) + '\n</urlset>\n')
        open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % S['domain'])
    print('built %d pages -> %s' % (len(GAMES) + 1 + len(list_urls), OUT))

if __name__ == '__main__':
    build()
