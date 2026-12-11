"""Chromium UI smoke; simulated model outage, real application backend."""
import os,tempfile,threading,urllib.request,urllib.error,http.cookiejar
from pathlib import Path
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from playwright.sync_api import sync_playwright,expect
from app import Handler,Repository
import copilot
BASE=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp,patch.object(copilot,'embedding',side_effect=OSError),patch.object(copilot,'model_chat',side_effect=OSError):
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.repo=Repository(Path(tmp)/'db.sqlite3');th=threading.Thread(target=server.serve_forever,daemon=True);th.start();url=f'http://127.0.0.1:{server.server_port}'
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:print('PAGE ERROR:',e))
   if os.environ.get('BROWSER_PROXY_TEST')=='1':
    client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def bridge(path,body):
     req=urllib.request.Request(url+path,data=body.encode() if body is not None else None,headers={'Content-Type':'application/json'} if body is not None else {})
     try:r=client.open(req,timeout=30)
     except urllib.error.HTTPError as e:r=e
     with r:return {'status':r.status,'body':r.read().decode()}
    page.expose_function('httpBridge',bridge)
    html=(BASE/'static/index.html').read_text()
    for css in ['style.css','copilot.css']:html=html.replace(f'<link rel="stylesheet" href="/{css}">','<style>'+(BASE/'static'/css).read_text()+'</style>')
    for js in ['app.js','copilot.js']:html=html.replace(f'<script src="/{js}"></script>','')
    page.set_content(html);page.evaluate("() => {window.fetch=async (path,options={})=>{const r=await window.httpBridge(path,options.body??null);return {ok:r.status<400,status:r.status,json:async()=>JSON.parse(r.body)}};}")
    for js in ['app.js','copilot.js']:page.add_script_tag(content=(BASE/'static'/js).read_text())
   else:page.goto(url)
   expect(page.locator('#copilotToggle')).to_be_hidden();page.locator('#username').fill('diego.demo');page.locator('#register').click();page.locator('#password').fill('DemoPass123');page.locator('#confirmPassword').fill('DemoPass123');page.locator('#authSubmit').click();expect(page.locator('#profileName')).to_have_text('diego.demo');page.locator('#newBtn').click();page.locator('#demoChoice').select_option('battery');page.locator('#demo').click();expect(page.locator('[data-field="items.0.un"]')).to_have_value('UN 3480');page.locator('#validate').click();expect(page.locator('#messages')).to_contain_text('BAT-03');page.locator('#copilotToggle').click();page.locator('#cpShare').check();page.get_by_role('button',name='Revisar errores').click();expect(page.locator('#cpMode')).to_contain_text('Ayuda local');expect(page.locator('#cpMessages')).to_contain_text('BAT-03');expect(page.locator('#cpMessages')).to_contain_text('BAT-02');page.screenshot(path=str(BASE/'evidencias/v4_copilot_fallback.png'))
   page.locator('#cpClose').click();page.locator('[data-field="aircraft"]').select_option('CAO');expect(page.locator('#messages')).not_to_contain_text('BAT-03');page.locator('#copilotToggle').click();page.get_by_role('button',name='Revisar errores').click();expect(page.locator('#cpSend')).to_be_enabled();expect(page.locator('#cpMessages .cp-msg.assistant').last).not_to_contain_text('Línea 1 · BAT-03');expect(page.locator('#cpMessages .cp-msg.assistant').last).to_contain_text('BAT-02');page.locator('#cpClose').click();page.locator('#back').click();expect(page.locator('#copilotPanel')).to_be_hidden();page.locator('#copilotToggle').click();expect(page.locator('#cpShareLabel')).to_be_hidden();expect(page.locator('#cpMessages')).not_to_contain_text('BAT-02');page.locator('#cpClose').click();page.locator('#logout').click();expect(page.locator('#copilotToggle')).to_be_hidden();browser.close()
  print('PASS: autenticación, Copilot, consentimiento, errores actuales, fuentes, modo local, limpieza al cambiar de operación y cerrar sesión.')
 finally:server.shutdown();server.server_close();th.join()
