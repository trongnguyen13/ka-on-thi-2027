"""End-to-end smoke test for a static KA site, including subpath hosting."""
import sys
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

REMOTE = len(sys.argv)>1 and sys.argv[1].startswith('https://')
OUT = Path(__file__).resolve().parent.parent/'output'

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

def check(engine):
    if REMOTE:
        URL = sys.argv[1]
    else:
        server = ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(OUT)))
        Thread(target=server.serve_forever,daemon=True).start()
        URL = f'http://127.0.0.1:{server.server_port}/ka-web/'
    browser = engine.launch(headless=True)
    context = browser.new_context(viewport={'width':820,'height':1180},has_touch=True,is_mobile=True)
    page = context.new_page()
    errors = []
    page.on('pageerror',lambda exc: errors.append(str(exc)))
    page.on('request',lambda req: errors.append(req.url) if req.method=='POST' else None)
    page.on('dialog',lambda dlg: dlg.accept())
    page.set_default_timeout(12000)
    def visit(path=''):
        page.goto(URL+path,wait_until='networkidle')
        assert not errors, errors
    def fit():
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),page.url
    def shot(name):
        page.screenshot(path=OUT/(name+'-'+engine.name+'.png'))
        fit()
    try:
        visit()
        shot('home')
        expect(page.locator('#shell')).to_contain_text('sẵn sàng',timeout=60000)
        for w,h in [(390,844),(1180,820)]:
            page.set_viewport_size({'width':w,'height':h})
            shot('home'+str(w))
        page.set_viewport_size({'width':820,'height':1180})
        page.tap('[data-subject=A]')
        page.tap('#options button')
        assert 'Tiếng Anh' in page.input_value('#prompt')
        assert page.locator('#course option').count() >= 8
        page.select_option('#course','ka-toan')
        page.select_option('#topic','T01')
        assert 'T01' in page.input_value('#prompt') and 'ka-toan.txt' in page.input_value('#prompt')
        assert 'T01' in page.locator('#extract').text_content()
        page.tap('#tutor .close')
        page.tap('nav [data-open=offline]')
        page.tap('#getA')
        expect(page.locator('#detailA')).to_contain_text('Đã tải đủ', timeout=90000)
        shot('downloads')
        if os.getenv('KA_FULL_TEST') and not REMOTE:
            page.tap('#all')
            page.tap('#pause')
            expect(page.locator('#all')).to_be_enabled()
            page.tap('#all')
            total = page.evaluate('Object.values(window.packs).flat().length')
            expect(page.locator('#summary')).to_have_text(f'{total}/{total} tệp đề trên máy',timeout=240000)
            print('PASS bulk offline download',flush=True)
        page.tap('#offline .close')
        print(engine.name,'shell + English ready', flush=True)
        page.wait_for_function('!!navigator.serviceWorker.controller')
        if not REMOTE:
            server.shutdown()
            server.server_close()
        if engine.name=='chromium':
            context.set_offline(True)
        visit()
        assert page.evaluate("async () => (await (await fetch('ka-toan.txt')).text()).includes('T01')")
        page.tap('[data-subject=S]')
        page.tap('#options a:first-child')
        expect(page.locator('[data-book=su]')).to_have_attribute('aria-pressed','true')
        page.fill('#t0','KA offline')
        page.reload()
        expect(page.locator('#t0')).to_have_value('KA offline')
        shot('study')
        visit('Kiem-tra.html#TM')
        page.fill('#name','KA-IPAD')
        shot('room')
        page.tap('#start')
        page.locator('label.choice').first.tap()
        expect(page.locator('#saved')).to_have_text('Đã lưu')
        expect(page.locator('#time')).to_have_text(__import__('re').compile(r'\d+:\d+:\d+'))
        shot('math')
        page.reload()
        page.tap('#start')
        assert page.locator('input:checked').count()
        page.tap('#submit')
        page.tap('#ok')
        expect(page.locator('#copy')).to_be_visible()
        page.tap('#exit')
        expect(page.locator('.hist')).to_have_count(1)
        print(engine.name,'offline study + timed exam saved',flush=True)
        visit('De-goc.html#A')
        expect(page.locator('#person')).to_have_value('KA-IPAD')
        code = page.evaluate("""async () => {
          for (const p of catalog.filter(p => p.id.startsWith('A') && p.graded)) {
            if ((await loadPaper(p.id)).qs.some(q => q.type === 'mc')) return p.id;
          }
        }""")
        assert code, 'No English multiple choice paper available'
        page.fill('#search',code)
        page.tap(f'[data-code="{code}"]')
        page.locator('[data-val]').first.tap()
        page.tap('#back')
        page.reload()
        page.fill('#search',code)
        page.tap(f'[data-code="{code}"]')
        expect(page.locator('[data-val][aria-pressed=true]').first).to_be_visible()
        shot('original')
        page.tap('#finish')
        expect(page.locator('#clock')).to_have_text('Đã nộp')
        visit('De-goc.html#log')
        expect(page.locator('[data-record]')).to_have_count(1)
        visit('#offline')
        page.tap('#delA')
        expect(page.locator('#detailA')).to_contain_text('0/'+str(page.evaluate('packs.A.length')))
        visit('De-goc.html#log')
        expect(page.locator('[data-record]')).to_have_count(1)
        assert not errors,errors
        print('PASS',engine.name,URL,flush=True)
    except Exception:
        print(errors,page.url,page.locator('body').inner_text()[:450],page.locator('#shell').all_text_contents(),flush=True)
        page.screenshot(path=OUT/('error-'+engine.name+'.png'))
        raise
    finally:
        browser.close()

with sync_playwright() as p:
    for name in sys.argv[2:] or (['chromium'] if REMOTE else ['chromium','webkit']):
        check(getattr(p,name))
