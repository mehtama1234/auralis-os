"""check_pages.py out_dir width[:dark] page[#frag]...  -> full-page PNGs; prints errors, overflow, external requests, small svg text."""
import sys, functools, http.server, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
SITE=str(Path(__file__).resolve().parents[2]/'publish')
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
w=sys.argv[2]; dark=w.endswith(':dark'); w=int(w.split(':')[0])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=SITE)); threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{srv.server_address[1]}/'
with sync_playwright() as pw:
    b=pw.chromium.launch(); ctx=b.new_context(viewport={'width':w,'height':900},color_scheme='dark' if dark else 'light')
    for name in sys.argv[3:]:
        pg=ctx.new_page(); errs=[]; ext=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        pg.on('request',lambda r: ext.append(r.url) if not r.url.startswith(base) and not r.url.startswith('data:') else None)
        pg.on('response',lambda r: errs.append(f'{r.status} {r.url}') if r.status>=400 else None)
        pg.goto(base+name.split('@')[0],wait_until='networkidle')
        if '@' in name: pg.evaluate(f"window.scrollTo(0,{name.split('@')[1]})"); pg.wait_for_timeout(200); pg.wait_for_timeout(300)
        over=pg.evaluate('document.documentElement.scrollWidth')-w
        small=pg.evaluate("""()=>[...document.querySelectorAll('svg text')].filter(t=>{const r=t.getBoundingClientRect();if(!r.width)return false;const fs=parseFloat(getComputedStyle(t).fontSize);const svg=t.ownerSVGElement;const vb=svg.viewBox.baseVal;const sc=vb&&vb.width?svg.getBoundingClientRect().width/vb.width:1;return fs*sc<12.95}).map(t=>t.textContent.slice(0,20)).slice(0,5)""")
        empty=pg.evaluate("[...document.querySelectorAll('[data-chart]')].filter(e=>!e.querySelector('svg')).length")
        fn=out/(name.replace('/','_').replace('.html','')+f'-{w}{"-dark" if dark else ""}.png')
        import os
        mh=int(os.environ.get('MAXH','0'))
        try: pg.screenshot(path=str(fn),full_page=True,clip={'x':0,'y':0,'width':w,'height':mh} if mh else None,timeout=90000) if os.environ.get('NOSHOT')!='1' else None
        except Exception as e: print('screenshot failed', name, str(e)[:60])
        try: h=pg.evaluate('document.documentElement.scrollHeight')
        except Exception: h='crashed'
        print(name,w,'over',over,'errs',errs[:3],'ext',ext[:2],'small',small,'emptycharts',empty,'h',h)
        try: pg.close()
        except Exception: pass
    b.close()
