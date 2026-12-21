"""Public MAX channel index. No credentials or private content."""
import datetime, html, json, pathlib, re, urllib.request, time
from html.parser import HTMLParser
base = "https://max.ru/id2301118000_biz"
def fetch(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"PhoenixNews/1.0 (+https://medservicephoenix.ru/news)"}),timeout=15) as page:
                return page.read(3000000).decode()
        except OSError:
            if attempt==2: raise
            time.sleep(2)
class Meta(HTMLParser):
    title=''
    def handle_starttag(self,tag,attrs):
        item=dict(attrs)
        if tag=='meta' and item.get('property')=='og:description':
            self.title=item.get('content','').strip().splitlines()[0]
def build():
    source=fetch(base)
    rows=[]
    for url,stamp in re.findall(r'<a [^>]*href="('+re.escape(base)+r'/[a-zA-Z0-9_-]+)"[^>]*>[^\0]*?<time [^>]*datetime="([^"]+)"',source,re.S)[:10]:
        if any(x['url']==url for x in rows):continue
        date=datetime.datetime.fromisoformat(stamp).astimezone(datetime.timezone(datetime.timedelta(hours=3))).date()
        parser=Meta()
        parser.feed(fetch(url))
        title=re.sub('^[^А-Яа-яЁёA-Za-z0-9]+','',parser.title).strip()
        if not title or len(title)>165:continue
        rows.append(dict(title=title,date=date.isoformat(),url=url))
    if len(rows)<3:raise ValueError('Missing public posts, preserving last successful index')
    pathlib.Path('posts.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':build()
