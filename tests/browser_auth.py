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
   expect(page.locator('#authTitle')).to_have_text('Bienvenido de nuevo')
   page.locator('#username').fill('diego.demo');page.locator('#password').fill('DemoPass123');page.locator('#authSubmit').click()
   expect(page.locator('#loginError')).to_contain_text('No existe una cuenta')
   page.screenshot(path=str(BASE/'evidencias/v41_login.png'))
   page.locator('#register').click();expect(page.locator('#authTitle')).to_have_text('Crea tu cuenta')
   page.locator('#password').fill('DemoPass123');page.locator('#confirmPassword').fill('OtherPass123');page.locator('#authSubmit').click()
   expect(page.locator('#loginError')).to_contain_text('no coinciden')
   page.screenshot(path=str(BASE/'evidencias/v41_register.png'))
   page.locator('#confirmPassword').fill('DemoPass123');page.locator('#authSubmit').click();expect(page.locator('#profileName')).to_have_text('diego.demo')
   page.locator('#newBtn').click();page.locator('#demo').click();page.locator('#save').click();expect(page.locator('#versions')).to_contain_text('Versión 1')
   page.locator('#logout').click();expect(page.locator('#loginScreen')).to_be_visible();page.locator('#password').fill('wrong');page.locator('#authSubmit').click();expect(page.locator('#loginError')).to_contain_text('Contraseña incorrecta')
   page.locator('#register').click();page.locator('#password').fill('DemoPass123');page.locator('#confirmPassword').fill('DemoPass123');page.locator('#authSubmit').click();expect(page.locator('#loginError')).to_contain_text('Ya existe una cuenta')
   page.locator('#username').fill('vania.demo');page.locator('#authSubmit').click();expect(page.locator('#profileName')).to_have_text('vania.demo');expect(page.locator('#total')).to_have_text('0')
   page.locator('#logout').click();page.locator('#username').fill('diego.demo');page.locator('#password').fill('DemoPass123');page.locator('#togglePassword').click();expect(page.locator('#password')).to_have_attribute('type','text');page.locator('#togglePassword').click();page.locator('#authSubmit').click();expect(page.locator('#profileName')).to_have_text('diego.demo');expect(page.locator('#total')).to_have_text('1');browser.close()
  print('PASS: login inexistente, confirmación, registro, contraseña errónea, duplicado, cambio de cuenta, aislamiento, recuperación de historial y mostrar contraseña.')
 finally:server.shutdown();server.server_close();th.join()
