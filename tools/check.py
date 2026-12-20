#!/usr/bin/env python3
"""Check local files, fragment links, heading counts and alternate-language symmetry."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
import json
p=Path(__file__).resolve().parents[1]
class Check(HTMLParser):
 def __init__(self): super().__init__();self.ids=set();self.hrefs=[];self.errors=[];self.h1=0;self.cards=[]
 def handle_starttag(self,tag,atts):
  a=dict(atts)
  if tag=='h1':self.h1+=1
  if 'id' in a:
   if a['id'] in self.ids:self.errors.append('duplicate ID '+a['id'])
   self.ids.add(a['id'])
  for x in ['href','src']:
   if x in a:self.hrefs.append(a[x])
  if tag=='article' and a.get('class')=='plant-card':self.cards.append(a)
allp={}
for f in p.glob('*.html'):
 c=Check();c.feed(f.read_text());allp[f.name]=c
for f,c in allp.items():
 assert not c.errors,(f,c.errors)
 assert c.h1==1,(f,c.h1)
 for h in c.hrefs:
  u=urlparse(h)
  if u.scheme or u.netloc:continue
  if u.path:assert (p/u.path).is_file(),(f,h)
  if u.fragment and (not u.path or u.path.endswith('.html')):assert u.fragment in allp[u.path or f].ids,(f,h)
data=json.loads((p/'content/plants.json').read_text())
for lang, f, prefix in [('de','pflanzen.html','pflanze-'),('en','plants.html','plant-')]:
 assert len(allp[f].cards)==len(data)
 for plant in data:assert prefix+plant['id']+'.html' in allp
assert len(allp)==2*(2+len(data))+3
print(f'PASS: {len(allp)} pages, local links, anchors, headings, IDs, plant catalog counts.')
