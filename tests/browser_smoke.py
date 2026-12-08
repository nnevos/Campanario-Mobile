"""Optional browser UI smoke test. Requires Playwright and Chromium installed."""
import sys, json, threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_bridge import Mock, bridge, TOKEN
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
mock=ThreadingHTTPServer(('127.0.0.1',0),Mock);threading.Thread(target=mock.serve_forever,daemon=True).start()
s=bridge.Bridge(('127.0.0.1',0),TOKEN,'gpt-oss:20b',f'http://127.0.0.1:{mock.server_port}');threading.Thread(target=s.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        c=b.new_context(viewport={'width':390,'height':844},geolocation={'latitude':-25.43,'longitude':-49.27},permissions=['geolocation'])
        page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(f'http://127.0.0.1:{s.server_port}/');page.locator('#status').click();page.locator('#token').fill(TOKEN);page.locator('#connect').click();page.wait_for_function("document.querySelector('#status').textContent.includes('Conectado')")
        page.locator('nav [data-page=chat]').click();page.locator('#message').fill('Oi, Morgana!');page.locator('#send').click();page.wait_for_function("document.querySelector('#messages').textContent.includes('Ola, teste!')")
        page.locator('#persona').select_option('Todd');assert 'Ola, teste!' not in page.locator('#messages').inner_text();page.locator('#persona').select_option('Morgana');assert 'Ola, teste!' in page.locator('#messages').inner_text()
        page.locator('nav [data-page=map]').click();page.locator('#locate').click();page.wait_for_function("document.querySelector('#coordinates').textContent.includes('-25.430000')")
        # Intercept external tile requests: never require network or send coordinates in this test.
        import base64
        pixel=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jN1sAAAAASUVORK5CYII=')
        page.route('https://tile.openstreetmap.org/**',lambda route:route.fulfill(status=200,content_type='image/png',body=pixel))
        page.locator('#loadMap').click();assert page.locator('#tiles img').count()>0;page.locator('#zoomIn').click();assert '/16/' in page.locator('#tiles img').first.get_attribute('src')
        page.locator('nav [data-page=patrol]').click();page.locator('#record').click();page.wait_for_function("document.querySelector('#events').textContent.includes('-25.43000')")
        page.locator('nav [data-page=home]').click();page.locator('button[data-page=notes]').click();page.locator('#note').fill('Nota teste');page.reload();page.locator('button[data-page=notes]').click();assert page.locator('#note').input_value()=='Nota teste'
        page.locator('nav [data-page=home]').click();assert not errors,errors
        if len(sys.argv)>1:page.screenshot(path=sys.argv[1],full_page=True)
        b.close();print('PASS: browser mobile / authentication / chat / persona isolation / GPS mock / tiles mock / patrol / notes persistence; no JS errors')
finally:
    for server in (s,mock):server.shutdown();server.server_close()
