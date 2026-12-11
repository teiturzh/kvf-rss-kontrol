import csv, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from datetime import datetime, timezone

results=[]
with open('feeds.csv',encoding='utf-8',newline='') as f:
    feeds=list(csv.DictReader(f))
for feed in feeds:
    result={'program':feed['program'],'url':feed['url'],'status':'OK','episodes':0,'with_audio':0,'earliest':'','latest':'','error':''}
    try:
        req=urllib.request.Request(feed['url'],headers={'User-Agent':'KVF-RSS-Catalog/1.0','Accept':'application/rss+xml,application/xml,text/xml,*/*'})
        with urllib.request.urlopen(req,timeout=35) as response:
            root=ET.fromstring(response.read())
        items=root.findall('./channel/item')
        result['episodes']=len(items)
        result['with_audio']=sum(bool(x.find('enclosure') is not None and x.find('enclosure').get('url')) for x in items)
        dates=[]
        for x in items:
            d=x.findtext('pubDate')
            if d:
                try: dates.append(parsedate_to_datetime(d))
                except (TypeError,ValueError): pass
        if dates:
            result['earliest']=min(dates).date().isoformat()
            result['latest']=max(dates).date().isoformat()
    except Exception as e:
        result['status']='FEJL';result['error']=str(e)[:180]
    print(result['program'],result['status'],result['episodes'],flush=True)
    results.append(result)
with open('resultater.csv','w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
print('TOTAL',sum(x['episodes'] for x in results),'AUDIO',sum(x['with_audio'] for x in results))
