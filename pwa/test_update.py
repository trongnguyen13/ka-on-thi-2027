"""Run a two-release upgrade without modifying the published artifact."""
import hashlib
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

SITE = Path(__file__).resolve().parent.parent / 'output/ka-web'
index = (SITE/'index.html').read_bytes()
old = re.sub(b'B\xe1\xba\xa3n web [0-9a-f]{10}', b'KA previous', index)
assert old != index
worker = (SITE/'sw.js').read_bytes()
previous = worker.replace(hashlib.sha256(index).hexdigest().encode(),hashlib.sha256(old).hexdigest().encode())
previous = previous.replace(b'const version = prefix + ',b"const version = prefix + 'previous-' + ")
requests = []
overrides = {'/index.html':old,'/':old,'/sw.js':previous}

class Site(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path.startswith('/De-') and path.endswith('.js'):
            requests.append(path)
        if path not in overrides:
            return super().do_GET()
        data=overrides[path]
        self.send_response(200)
        self.send_header('Content-Type','application/javascript' if path.endswith('.js') else 'text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

with ThreadingHTTPServer(('127.0.0.1',0),partial(Site,directory=str(SITE))) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/'
    browser=pw.chromium.launch()
    context=browser.new_context()
    home=context.new_page()
    home.goto(url)
    home.wait_for_function('!!navigator.serviceWorker.controller')
    expect(home.locator('#build')).to_have_text('KA previous')
    home.click('nav [data-open=offline]')
    home.click('#getA')
    expect(home.locator('#detailA')).to_contain_text('Đã tải đủ', timeout=60000)
    home.click('#offline .close')
    exam = context.new_page()
    exam.goto(url+'Kiem-tra.html#TM')
    exam.fill('#name','UPGRADE')
    exam.click('#start')
    exam.locator('label.choice').first.click()
    expect(exam.locator('#saved')).to_have_text('Đã lưu')
    # One stale file, one missing file. The others must not be fetched again.
    expected = home.evaluate("""async () => {
      const cache = await KA.store();
      const pair = packs.A.slice(0,2);
      for (const [path,sha] of pair) await cache.delete(KA.key(path,sha));
      await cache.put(KA.key(pair[0][0],'old'),new Response('old'));
      return pair.map(([path])=>'/'+path)
    }""")
    requests.clear()
    overrides.clear()
    home.bring_to_front()
    home.evaluate('async () => { await (await navigator.serviceWorker.ready).update() }')
    home.wait_for_function('async () => !!(await navigator.serviceWorker.ready).waiting')
    expect(home.locator('#shell')).to_contain_text('Có bản mới')
    expect(home.locator('#build')).to_have_text('KA previous')
    expect(exam.locator('input:checked')).to_have_count(1)
    exam.close()
    home.evaluate("window.dispatchEvent(new Event('ka-idle'))")
    expect(home.locator('#build')).not_to_have_text('KA previous',timeout=20000)
    expect(home.locator('#detailA')).to_contain_text('Đã tải đủ',timeout=30000)
    assert sorted(requests)==sorted(expected),requests
    context.set_offline(True)
    home.goto(url+'Kiem-tra.html#TM')
    expect(home.locator('#name')).to_have_value('UPGRADE')
    home.click('#start')
    expect(home.locator('input:checked')).to_have_count(1)
    browser.close()
    server.shutdown()
    print('PASS upgrade, open exam, selective sync, offline resume')
