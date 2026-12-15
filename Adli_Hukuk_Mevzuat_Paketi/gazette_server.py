from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.request import Request,urlopen
from urllib.parse import urlparse,parse_qs,urljoin
from datetime import date,datetime,timedelta
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
from pathlib import Path
import json,os,re,threading,time
ROOT='https://www.resmigazete.gov.tr/'
cache={}; lock=threading.Lock()
def fetch(day):
    with lock:
        if day in cache and time.time()-cache[day][0]<900:return cache[day][1]
    d=date.fromisoformat(day); stem=d.strftime('%Y%m%d'); base=ROOT+d.strftime('eskiler/%Y/%m/')
    items=[]
    for n in range(0,10):
        issue='Ana sayı' if n==0 else f'Mükerrer {n}'
        url=base+stem+('' if n==0 else 'M'+str(n) if n>1 else 'M')+'.htm'
        try:
            with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=8) as r: soup=BeautifulSoup(r.read(),'html.parser')
        except Exception:
            if n==0:raise
            continue
        category=''; count=0
        for el in soup.find_all(['p','a','h1','h2','h3']):
            t=' '.join(el.get_text(' ',strip=True).split())
            if not t:continue
            if 'İLÂN BÖLÜMÜ' in t or 'İLAN BÖLÜMÜ' in t:break
            if el.name!='a' and not el.find('a') and t.isupper() and len(t)<100:category=t
            if el.name!='a':continue
            link=urljoin(url,el.get('href','')); u=urlparse(link)
            if u.scheme!='https' or u.hostname!='www.resmigazete.gov.tr' or not re.search(stem+r'(?:M\d*)?-\d+\.(?:htm|pdf)$',u.path,re.I):continue
            if len(t)<5 or any(x['url']==link for x in items):continue
            items.append(dict(title=t,category=category or 'Diğer',issue=issue,url=link));count+=1
        if n==0 and not count:raise ValueError('No verified entries parsed')
    result={'items':items,'checked':datetime.now(ZoneInfo('Europe/Istanbul')).strftime('%d.%m.%Y %H:%M')}
    with lock:cache[day]=(time.time(),result)
    return result
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/api/gazette':
            try: result=fetch(parse_qs(u.query)['date'][0]); status=200
            except Exception:result={'error':'Source unavailable'};status=503
            data=json.dumps(result,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.end_headers();self.wfile.write(data)
        elif u.path in ('/','/index.html'):self.path='/Adli_Hukuk_Web_Sitesi_V5.html';super().do_GET()
        elif u.path=='/Adli_Hukuk_Web_Sitesi_V5.html':super().do_GET()
        else:self.send_error(404)
def refresh():
    while True:
        try:fetch(datetime.now(ZoneInfo('Europe/Istanbul')).date().isoformat())
        except Exception:pass
        time.sleep(900)
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent);threading.Thread(target=refresh,daemon=True).start();ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8000'))),Handler).serve_forever()
