# 組み立てたHTMLの確認：リンク切れ・画像切れ・見出しへの移動先・canonical・h1の数・題名の重複・旧ドメインの表記
import re,os,sys,html
from urllib.parse import unquote
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=[]
for d,ds,fs in os.walk(R):
    ds[:]=[x for x in ds if x not in('.git','_articles','tools','images','lp-images','node_modules')]
    F+=[os.path.join(d,f) for f in fs if f.endswith('.html') and f not in('lp.html','partials.html')]
rd=lambda p:(os.path.relpath(p,R).replace('\\','/'),open(p,encoding='utf8').read())
P=dict(ThreadPoolExecutor(16).map(rd,F))
url=lambda p:'/'+p[:-10] if p.endswith('index.html') else '/'+p
ids={url(k):set(re.findall(r'\bid="([^"]+)"',v)) for k,v in P.items()}
bad=Counter(); ext=Counter(); cache={}
def ok(u):
    if u in ids: return True
    if u not in cache: cache[u]=os.path.isfile(R+'/'+u.lstrip('/'))
    return cache[u]
titles=Counter()
for k,v in P.items():
    me=url(k); body=re.sub(r'<script(?! type="application/ld).*?</script>','',v,flags=re.S)
    for a in re.findall(r'(?:href|src)="([^"]*)"',body):
        a=html.unescape(a)
        if a.startswith('http'):
            ext[a.split('/')[2]]+=1
            if 'saiyo-media' in a and ('/media/gr-' in a or '/service/green' in a): bad[('旧URL',a)]+=1
            continue
        if a.startswith(('mailto:','tel:','data:')): continue
        p,_,h=a.partition('#'); p=unquote(p.split('?')[0]) or me
        if not ok(p): bad[('切れ',a)]+=1
        elif h and p in ids and unquote(h) not in ids[p]: bad[('移動先なし',a)]+=1
    c=re.findall(r'rel="canonical" href="https://greenunyou.com([^"]*)"',v)
    if len(c)!=1 or unquote(c[0])!=me: bad[('canonical',k)]+=1
    if len(re.findall('<h1',v))!=1: bad[('h1',k)]+=1
    titles[re.search('<title>(.*?)</title>',v,re.S).group(1)]+=1
sm=open(R+'/sitemap.xml',encoding='utf8').read()
for u in re.findall('<loc>https://greenunyou.com(.*?)</loc>',sm):
    if unquote(u) not in ids: bad[('sitemap',u)]+=1
for t,n in titles.items():
    if n>1: bad[('題名の重複',t)]+=n
print(len(P),'ページ／問題',len(bad))
for b,n in bad.most_common(40): print(b,n)
print(ext.most_common(12))
