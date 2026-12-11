#!/usr/bin/env python3
"""Discover podcast links from KVF and validate feed audio enclosures."""
import csv, re, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from email.utils import parsedate_to_datetime
from pathlib import Path

BASE='https://kvf.fo'
HEADERS={'User-Agent':'Mozilla/5.0 (compatible; PersonalKVFCatalog/1.0)','Accept':'text/html,application/rss+xml,application/xml,*/*'}
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.href=None;self.text=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':self.href=dict(attrs).get('href');self.text=[]
 def handle_data(self,data):
  if self.href is not None:self.text.append(data)
 def handle_endtag(self,tag):
  if tag=='a' and self.href:self.links.append((self.href,' '.join(' '.join(self.text).split())));self.href=None

def get(url):
 req=urllib.request.Request(url,headers=HEADERS)
 with urllib.request.urlopen(req,timeout=35) as r:return r.read()

def row(name,url,origin):
 out=dict(program=name,url=url,origin=origin,status='FEJL',episodes='',with_audio='',earliest='',latest='',error='')
 try:
  root=ET.fromstring(get(url));items=root.findall('./channel/item')
  if root.tag not in ('rss','{http://www.w3.org/2005/Atom}feed') or not items:raise ValueError('Intet RSS-indhold med episoder')
  dates=[];audios=0
  for x in items:
   enc=x.find('enclosure')
   if enc is not None and enc.get('url'):audios+=1
   try:
    d=x.findtext('pubDate')
    if d:dates.append(parsedate_to_datetime(d).date())
   except (ValueError,TypeError):pass
  out.update(status='OK' if audios else 'UDEN LYD',episodes=len(items),with_audio=audios,earliest=min(dates).isoformat() if dates else '',latest=max(dates).isoformat() if dates else '')
 except Exception as e:out['error']=str(e)[:180]
 return out

existing=[]
with open('feeds.csv',encoding='utf-8-sig',newline='') as f:existing=list(csv.DictReader(f))
known={x['url']:x['program'] for x in existing}
found={};discovery_error=''
try:
 html=get(BASE+'/podcast').decode('utf-8','replace')
 parser=Links();parser.feed(html)
 for href,title in parser.links:
  absolute=urllib.parse.urljoin(BASE,href)
  m=re.search(r'/podcast/(\d+)(?:/|$|[?#])',absolute)
  if m:
   url=f'{BASE}/podcast/{m.group(1)}/feed.xml'
   found[url]=title or f'Podcast {m.group(1)}'
 # Some catalog cards are linked as audio-series pages rather than podcast IDs.
 # Those are candidates, not fabricated RSS links.
 candidates=[]
 for href,title in parser.links:
  absolute=urllib.parse.urljoin(BASE,href)
  if title and re.search(r'/ljod/sending/|/sending/',absolute) and not re.search(r'/podcast/\d+',absolute):
   candidates.append((title,absolute,'RSS ikke identificeret'))
except Exception as e:
 discovery_error=str(e);candidates=[]

for url,name in known.items():found.setdefault(url,name)
# Guard against runaway crawling or unexpected markup.
urls=list(found.items())[:1200]
results=[]
with ThreadPoolExecutor(max_workers=5) as pool:
 futures={pool.submit(row,name,url,'kendt' if url in known else 'opdaget'):(url,name) for url,name in urls}
 for f in as_completed(futures):
  r=f.result();results.append(r);print(r['program'],r['status'],r['episodes'],flush=True)
results.sort(key=lambda x:x['program'].casefold())
with open('resultater_udvidet.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(results[0]) if results else ['program','url','origin','status','episodes','with_audio','earliest','latest','error']);w.writeheader();w.writerows(results)
with open('kandidater.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['program','programside','status']);w.writerows(sorted(set(candidates)))
with open('opsummering.txt','w',encoding='utf-8') as f:
 f.write(f'Kendte feeds: {len(known)}\nRSS-adresser fundet i katalog: {len(found)-len(known.keys() & found.keys())}\nKontrollerede feeds: {len(results)}\nGyldige med lyd: {sum(r["status"]=="OK" for r in results)}\nUdsendelser i gyldige feeds: {sum(int(r["episodes"]) for r in results if r["status"]=="OK")}\nKandidater uden verificeret RSS: {len(set(candidates))}\nFejl ved kataloghentning: {discovery_error or "ingen"}\n')
print(Path('opsummering.txt').read_text())
