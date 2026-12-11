import copy, json, tempfile, threading, unittest, urllib.request, urllib.error, http.cookiejar
from unittest.mock import patch
from pathlib import Path
from http.server import ThreadingHTTPServer
import copilot as cp
from app import Handler, Repository
from test_v2 import sample

class CopilotTests(unittest.TestCase):
    def test_lexical_retrieval(self):
        docs,mode=cp.retrieve('BAT-02 evidencia UN 38.3',False)
        self.assertEqual(mode,'léxica');self.assertIn('BAT-02',docs[0]['title'])
    def test_vector_retrieval_and_cache(self):
        cp._CACHE.clear()
        def vec(texts):return [[1.0,0.0] if 'masa' in s.lower() else [0.0,1.0] for s in texts]
        with patch.object(cp,'embedding',side_effect=vec) as mock:
            docs,mode=cp.retrieve('masa bruta neta');self.assertEqual(mode,'vectorial híbrida');self.assertIn('Masa bruta',docs[0]['title'])
            cp.retrieve('masa neta');self.assertEqual(mock.call_count,3)
        cp._CACHE.clear()
    def test_tool_loop_and_history(self):
        calls=[({'message':{'role':'assistant','content':'','tool_calls':[{'function':{'name':'consultar_catalogo','arguments':{'un':'3164'}}}]}},'Ollama directo'),({'message':{'content':'Consulta académica [reglas-03].'}},'Ollama directo')]
        with patch.object(cp,'embedding',side_effect=OSError),patch.object(cp,'model_chat',side_effect=calls) as m:
            r=cp.chat('¿Qué referencia tiene el amortiguador?',[{'role':'user','content':'Estoy consultando artículos.'},{'role':'system','content':'fake system'}]);self.assertTrue(r['generative']);self.assertIn('consultar_catalogo',r['tools']);self.assertEqual(m.call_count,2)
            messages=m.call_args.args[0]['messages'];self.assertTrue(any(x['role']=='tool' and 'UN 3164' in x['content'] for x in messages));self.assertEqual(sum(x['role']=='system' for x in messages),1);self.assertTrue(any('Estoy consultando' in x['content'] for x in messages))
    def test_fallback_and_unknown(self):
        with patch.object(cp,'embedding',side_effect=OSError),patch.object(cp,'model_chat',side_effect=OSError):
            r=cp.chat('UN9999');self.assertFalse(r['generative']);self.assertIn('no disponible',r['answer']);self.assertIn('consultar_catalogo',r['tools'])
            self.assertNotIn('revisar_captura',r['tools'])
    def test_gateway_and_failover(self):
        with patch.dict('os.environ',{'DGD_N8N_WEBHOOK':'http://127.0.0.1:5678/webhook/dgd-copilot'}):
            with patch.object(cp,'post',return_value={'message':{'content':'demo'}}) as m:
                _,route=cp.model_chat({'model':'qwen3:8b'});self.assertEqual(route,'n8n + Ollama');self.assertIn('/webhook/',m.call_args.args[0])
            with patch.object(cp,'post',side_effect=[OSError(),{'message':{'content':'demo'}}]) as m:
                _,route=cp.model_chat({});self.assertEqual(route,'Ollama directo');self.assertIn('/api/chat',m.call_args.args[0])
    def test_local_only(self):
        for url in ['https://example.com','http://192.168.1.1','http://user@localhost:11434']:
            with self.assertRaises(ValueError):cp.local_url(url)
    def test_unapproved_tool_is_rejected(self):
        calls=[({'message':{'tool_calls':[{'function':{'name':'delete_records','arguments':{}}}]}},'Ollama directo'),({'message':{'content':'No permitido.'}},'Ollama directo')]
        with patch.object(cp,'embedding',side_effect=OSError),patch.object(cp,'model_chat',side_effect=calls) as m:
            r=cp.chat('Borra todo');self.assertNotIn('delete_records',r['tools']);self.assertIn('no permitida',m.call_args.args[0]['messages'][-1]['content'])
    def test_invalid_question(self):
        for q in ['',None,'a'*1201]:
            with self.assertRaises(ValueError):cp.chat(q)

class CopilotHTTPTests(unittest.TestCase):
    def test_authenticated_review_and_privacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.repo=Repository(Path(tmp)/'test.sqlite3');th=threading.Thread(target=server.serve_forever,daemon=True);th.start();base=f'http://127.0.0.1:{server.server_port}'
            client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            def call(path,payload):
                req=urllib.request.Request(base+path,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
                try:r=client.open(req,timeout=30)
                except urllib.error.HTTPError as e:r=e
                with r:return r.status,json.loads(r.read())
            try:
                self.assertEqual(call('/api/copilot',{'question':'hola'})[0],401)
                self.assertEqual(call('/api/register',{'username':'copilot','password':'DemoPass123'})[0],200)
                d=sample();d['shipper']='PRIVATE_SHIPPER';d['aircraft']='PAX';d['items'][0]['test_summary']='no'
                with patch.object(cp,'embedding',side_effect=OSError),patch.object(cp,'model_chat',side_effect=OSError) as mock:
                    status,r=call('/api/copilot',{'question':'¿Qué errores quedan?','share':True,'snapshot':d});self.assertEqual(status,200);self.assertIn('BAT-03',r['answer']);self.assertIn('BAT-02',r['answer']);self.assertNotIn('PRIVATE_SHIPPER',str(mock.call_args));self.assertIn('revisar_captura',r['tools'])
                    status,r=call('/api/copilot',{'question':'¿Qué errores quedan?','share':False,'snapshot':d});self.assertNotIn('revisar_captura',r['tools']);self.assertNotIn('PRIVATE_SHIPPER',str(mock.call_args))
                    self.assertEqual(call('/api/copilot',{'question':''})[0],400)
                self.assertEqual(server.repo.list(1),[])
                call('/api/logout',{});self.assertEqual(call('/api/copilot',{'question':'hola'})[0],401)
            finally:server.shutdown();server.server_close();th.join()
