"""Export an atomic blog snapshot or build GitHub Pages compatibility documents."""
import gzip, html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET

public = Path('public')
host = 'https://hechen.app'
github = 'https://hechen.github.io'
links = json.loads(Path('scripts/product-links.json').read_text())
special = {k: v for k,v in links.items() if k.startswith(('/apps/closet/', '/apps/tipoff-calendar/')) or k in
           ['/apps/keeps/guide-1.3.1.html','/apps/stock-price/setup/','/apps/tensionradar/how-it-works.html']}
guides = {k:v[len(host):] for k,v in special.items() if v.startswith(host+'/guides/')}
def norm(s):
    return quote(unquote(s), safe="/+!$&'()*,-.:;=@_~")
def route(f):
    return norm('/'+f.relative_to(public).as_posix()).removesuffix('index.html')
def fix(s):
    s=s.replace(github+'/',host+'/').replace(host+'/pixel-desk/',github+'/pixel-desk/')
    s=re.sub(r'(?<![\w./-])/(pixel-desk/)',github+r'/\1',s)
    s=re.sub(r'(?<![\w./-])/(assets/)',github+r'/\1',s)
    s=s.replace(host+'/assets/', 'https://rainsill.com/assets/')
    s=s.replace('20.25.30@2x.png', '20.25.30%402x.png')
    s=re.sub(r'((?:href|content)=["\']?)(?:https://hechen.app)?/zh-cn/(?=["\' >])',r'\1/zh-cn/post/',s)
    def product(m):
        path=m[1]
        return links.get(path, m[0])
    return re.sub(r'(?<![\w./-])(?:https://hechen\.app)?(/apps/[\w./-]*)',product,s)
def stub(target,home=False):
    assert target.startswith((host+'/', 'https://rainsill.com/', 'https://getkeepsapp.com/', 'https://getpackback.app/'))
    dest=html.escape(target,quote=True)
    proof=''
    if home:
        proof=re.search(r'<meta name=google-site-verification[^>]+>',(public/'index.html').read_text())[0]
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'+proof+
            '<title>Chen · Page moved</title><link rel="canonical" href="'+dest+'">'+
            '<script>location.replace('+json.dumps(target)+'+location.search+location.hash)</script>'+
            '<meta http-equiv="refresh" content="0; url='+dest+'"></head><body>'+
            '<p><a href="'+dest+'">Continue to '+dest+'</a></p></body></html>')
def sitemap(text, old=False):
    ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')
    root=ET.fromstring(text)
    for entry in list(root):
        loc=entry.find('{*}loc')
        assert loc.text.startswith(host+'/'),loc.text
        path=loc.text[len(host):]
        if old:
            loc.text=github+path
        elif path.startswith(('/apps/','/pixel-desk/')) or path in ['/zh-cn/','/true/','/zh-cn/true/']:
            root.remove(entry)
    return ET.tostring(root,encoding='unicode',xml_declaration=True)
def run(mode):
    assert mode in ['export','pages']
    data,media,aliases={},{},{}
    counts=0
    assets=[]
    for f in sorted(public.rglob('*')):
        if not f.is_file():continue
        key=route(f)
        if key.startswith('/assets/'): continue
        if f.suffix=='.html':
            if key.startswith('/apps/'):
                if key not in links:raise ValueError('Check product '+key)
                if mode=='pages': f.write_text(stub(links[key]))
                if key not in guides or mode=='pages':continue
            if key=='/zh-cn/':
                if mode=='pages':f.write_text(stub(host+'/zh-cn/post/'))
                continue
            if key.endswith('/404.html'):continue
            text=fix(f.read_text())
            if key=='/apps/stock-price/setup/':
                text=text.replace('href=../support/','href=https://rainsill.com/apps/stock-price/support/')
            if key in guides:
                text=text.replace(host+key,host+guides[key])
                key=guides[key]
            redirect=re.search(r'<meta http-equiv="?refresh"? content="0; ?url=([^"]+)',text,re.I)
            if redirect:
                target=redirect[1]
                if target.startswith('/'):target=host+target
                if target!=host+key:
                    if mode=='pages': f.write_text(stub(target))
                    aliases[key]=target
                    continue
            if mode=='pages':
                f.write_text(stub(host+key,key=='/'))
                continue
            if key=='/':
                text=text.replace('</head>','<script src="/blog-legacy.js"></script></head>')
            if key.startswith('/guides/'):
                text=text.replace('content="index, follow"','content="noindex, follow"')
            data[key]=text
        elif key.endswith('/sitemap.xml'):
            s=f.read_text()
            if mode=='pages':f.write_text(sitemap(s, True))
            else:data[key]=sitemap(s)
        elif key=='/robots.txt':
            if mode=='export':data[key]=f.read_text().replace(github,host)
        elif f.suffix in ['.xml','.json']:
            if key.startswith('/apps/'):continue
            text=fix(f.read_text())
            if mode=='pages':f.write_text(text)
            else:data[key]=text
        elif mode=='export' and not key.startswith('/apps/'):
            if f.stat().st_size>280000:
                media[key]=github+key
            else:assets.append(f)
    if mode=='pages':return
    for key,dest in special.items():
        aliases[key]=dest
        if key.endswith('.html'):aliases[key[:-5]]=dest
    output=Path(sys.argv[2])
    output.mkdir(parents=True,exist_ok=True)
    if (output/'static').exists():shutil.rmtree(output/'static')
    for f in assets:
        dest=output/'static'/f.relative_to(public)
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(f,dest)
    for entry in ET.fromstring(data['/sitemap.xml']).findall('.//{*}loc'):
        assert entry.text[len(host):] in data,entry.text
        counts+=1
    for k in list(aliases):
        assert k not in data,k
        if aliases[k].startswith(host+'/'):assert aliases[k][len(host):] in data,aliases[k]
    (output/'snapshot.json.gz').write_bytes(gzip.compress(json.dumps(dict(pages=data,media=media,redirects=aliases),ensure_ascii=False).encode(),6,mtime=0))
    print(counts,'canonical URLs,',len(data),'documents,',len(media),'large media,',len(assets),'static assets')
if __name__=='__main__':run(sys.argv[1])
