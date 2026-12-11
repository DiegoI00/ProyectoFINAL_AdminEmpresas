import copy, io, tempfile, threading, unittest, json, urllib.request, urllib.error, http.cookiejar
from pathlib import Path
from http.server import ThreadingHTTPServer
from docx import Document
from app import DEMO, Validator, clean, Repository, Handler
from rules import demo_rules

def sample(un='UN 3480',mode='air'):
 from rules import CATALOG
 d=copy.deepcopy(DEMO);name,cl,pg,_=CATALOG[un];d['items'][0].update(un=un,name=name,hazard=cl,group=pg,technical_ref='DEMO-REF',test_summary='yes',battery_condition='normal',instruction='965',marine_pollutant='no',gross_mass='5',net_mass='3',cube='.02',marks='DEMO')
 if mode=='sea':d.update(mode='sea',awb='DEMO-BL',origin='Manzanillo',destination='Los Angeles',notes='Fictitious academic data.')
 return clean(d)
class RulesTests(unittest.TestCase):
 def test_battery_passenger(self):
  d=sample();d['aircraft']='PAX';self.assertIn('BAT-03',{e.get('code') for e in Validator().validate(d)})
 def test_battery_documentation_and_condition(self):
  d=sample();d['items'][0].update(test_summary='no',battery_condition='damaged',group='II',instruction='999');self.assertTrue({'BAT-01','BAT-02','BAT-05','DG-02'}<={e.get('code') for e in Validator().validate(d)})
 def test_battery_valid_demo(self):self.assertEqual(Validator().validate(sample()),[])
 def test_shock(self):
  d=sample('UN 3164','sea');d['items'][0].update(hazard='3',technical_ref='');self.assertTrue({'DG-01','SHOCK-01'}<={e.get('code') for e in Validator().validate(d)});self.assertIn('SHOCK-02',{w['code'] for w in demo_rules(d)[1]})
 def test_chemical(self):
  d=sample('UN 1090','sea');d['items'][0].update(group='III',technical_ref='',gross_mass='2');errors=Validator().validate(d);self.assertTrue({'DG-02','CHEM-02'}<={e.get('code') for e in errors});self.assertIn('items.0.gross_mass',{e['field'] for e in errors})
 def test_unknown_warns(self):
  d=sample();d['items'][0]['un']='UN 9999';self.assertIn('SCOPE-01',{w['code'] for w in demo_rules(d)[1]})
 def test_environmental(self):
  d=sample('UN 3082','sea');self.assertTrue({'SEA-02','CHEM-03'}<={e.get('code') for e in Validator().validate(d)})
class HTTPTests(unittest.TestCase):
 def test_full_flow(self):
  with tempfile.TemporaryDirectory() as tmp:
   server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.repo=Repository(Path(tmp)/'test.sqlite3');th=threading.Thread(target=server.serve_forever,daemon=True);th.start();base=f'http://127.0.0.1:{server.server_port}'
   def client():return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
   def call(c,path,data=None):
    req=urllib.request.Request(base+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'} if data is not None else {})
    try:r=c.open(req,timeout=60)
    except urllib.error.HTTPError as e:r=e
    with r:
     b=r.read();return r.status,json.loads(b) if 'application/json' in r.headers.get('Content-Type','') else b
   try:
    a,b=client(),client();self.assertEqual(call(a,'/api/declarations')[0],401)
    self.assertEqual(call(a,'/api/register',{'username':'diego','password':'DemoPass123'})[0],200)
    self.assertEqual(call(b,'/api/register',{'username':'vania','password':'DemoPass456'})[0],200)
    d=sample('UN 1090','sea');d['items'][0]['group']='III';status,r=call(a,'/api/declarations',d);self.assertEqual(status,200);ident=r['id'];self.assertEqual(r['status'],'incomplete');path=f'/api/declarations/{ident}'
    self.assertEqual(call(a,path+'/docx')[0],409);self.assertEqual(call(b,path)[0],404);self.assertEqual(call(b,path,d)[0],404);self.assertEqual(call(b,path+'/docx')[0],404);self.assertEqual(call(b,'/api/declarations')[1],[])
    self.assertEqual(call(b,path+'/name',{'name':'Ajeno'})[0],404);self.assertEqual(call(b,path+'/revisions/1/name',{'name':'Ajeno'})[0],404)
    self.assertEqual(call(a,path+'/name',{'name':'Químicos demo'})[1]['name'],'Químicos demo');self.assertEqual(call(a,path+'/revisions/1/name',{'name':'Con errores'})[1]['revisions'][0]['name'],'Con errores')
    d['items'][0]['group']='II';status,r=call(a,path,d);self.assertEqual(r['status'],'ready');self.assertEqual(len(r['revisions']),2)
    status,word=call(a,path+'/docx');self.assertEqual(status,200);doc=Document(io.BytesIO(word));self.assertEqual(doc.tables[0].cell(10,0).tables[0].cell(0,2).text,'5');self.assertTrue(call(a,path+'/pdf')[1].startswith(b'%PDF'));self.assertEqual(call(b,path+'/pdf')[0],404)
    status,r=call(a,'/api/declarations',sample());self.assertEqual(status,200);self.assertTrue(call(a,f'/api/declarations/{r["id"]}/pdf')[1].startswith(b'%PDF'));self.assertTrue(call(a,f'/api/declarations/{r["id"]}/docx')[1].startswith(b'PK'))
    self.assertEqual(call(a,'/api/logout',{})[0],200);self.assertEqual(call(a,path)[0],401)
    self.assertEqual(call(a,'/api/login',{'username':'diego','password':'wrongpass'})[0],401);self.assertEqual(call(a,'/api/login',{'username':'diego','password':'DemoPass123'})[0],200);self.assertEqual(len(call(a,'/api/declarations')[1]),2)
   finally:server.shutdown();server.server_close();th.join()
