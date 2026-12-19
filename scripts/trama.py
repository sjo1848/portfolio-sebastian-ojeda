"""Apply the reviewed Trama X site to an existing Astro dist/ build."""
import html
import json
import re
import sys
import zipfile
from pathlib import Path

base = 'https://sebastian-ojeda.pages.dev'
dist = Path('dist')
archive = Path(sys.argv[1] if len(sys.argv)>1 else 'docs/trama-x/Proyecto.zip')
prefix = '/trama-x/'
def route(name):
    slug = name.removesuffix('.html')
    root = '/es/' if slug.startswith('es-') else '/'
    slug = slug.removeprefix('es-')
    return root if slug == 'index' else root+'projects/'+slug+'/'

def remap(match):
    ref = match[2]
    filename, sep, anchor = ref.partition('#')
    if filename in pages:
        ref = route(filename)+sep+anchor
    elif filename.startswith('assets/') or filename in ('atlas.js','atlas.css'):
        ref = prefix+ref
    return match[1]+'="'+ref+'"'

def metadata(page, path):
    canonical = base+path
    en = base+path.removeprefix('/es')
    es = en.replace(base,base+'/es')
    title = re.search(r'<title>(.*?)</title>',page)[1]
    desc = re.search(r'<meta name="description" content="([^"]*)"',page)[1]
    data = {'@context':'https://schema.org','@type':'WebPage','url':canonical,
            'name':html.unescape(title),'description':html.unescape(desc),
            'inLanguage':'es-AR' if path.startswith('/es/') else 'en-US',
            'author':{'@type':'Person','@id':base+'/#person','name':'Sebastián Ojeda',
                      'url':base+'/', 'sameAs':['https://github.com/sjo1848']}}
    return f'''
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="en-US" href="{en}">
<link rel="alternate" hreflang="es-AR" href="{es}">
<link rel="alternate" hreflang="x-default" href="{en}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{base}/social-card.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{base}/social-card.png">
<script type="application/ld+json">{json.dumps(data,ensure_ascii=False)}</script>
'''

with zipfile.ZipFile(archive) as source:
    pages = {n[5:] for n in source.namelist() if re.fullmatch('site/[a-z-]+[.]html',n)}
    assert len(pages)==14
    for name in source.namelist():
        if not re.fullmatch(r'site/(assets/[a-zA-Z0-9.]+|atlas[.](js|css))',name):
            continue
        target = dist/prefix.strip('/')/name[5:]
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(source.read(name))
    for name in sorted(pages):
        path = route(name)
        target = dist/path.strip('/')/'index.html'
        assert target.is_file(),path
        page = re.sub(r'\b(href|src)="([^"]+)"',remap,source.read('site/'+name).decode())
        if path in ('/','/es/'):
            page = page.replace('<section class="hero dark">','<section id="hero" class="hero dark">')
            page = page.replace('<section class="paper" id="work">','<section class="paper" id="work"><span id="projects"></span>')
        target.write_text(page.replace('</head>',metadata(page,path)+'</head>'))
