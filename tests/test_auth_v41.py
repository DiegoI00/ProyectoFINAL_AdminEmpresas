import copy, tempfile, threading, unittest, json, urllib.request, urllib.error, http.cookiejar
from pathlib import Path
from http.server import ThreadingHTTPServer
from app import Handler, Repository, DEMO
from auth import Auth

class LoginFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'auth.sqlite3'
        self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler); self.server.repo=Repository(self.path)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.base=f'http://127.0.0.1:{self.server.server_port}'
        self.client=self.new_client()
    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(); self.tmp.cleanup()
    def new_client(self):return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def call(self,path,data=None,client=None):
        req=urllib.request.Request(self.base+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'} if data is not None else {})
        try:r=(client or self.client).open(req,timeout=10)
        except urllib.error.HTTPError as e:r=e
        with r:return r.status,json.loads(r.read())
    def register(self,name='demo.one',pw='DemoPass123',client=None):return self.call('/api/register',{'username':name,'password':pw,'confirm_password':pw},client)
    def test_missing_account_is_not_created(self):
        status,r=self.call('/api/login',{'username':'new.user','password':'DemoPass123'})
        self.assertEqual((status,r['code']),(401,'ACCOUNT_NOT_FOUND'))
        self.assertEqual(self.call('/api/me')[0],401)
        with self.server.repo.connect() as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM users').fetchone()[0],0)
    def test_duplicate_and_wrong_password(self):
        self.assertEqual(self.register()[0],200); self.call('/api/logout',{})
        status,r=self.register('DEMO.ONE','OtherPass123');self.assertEqual((status,r['code']),(409,'ACCOUNT_EXISTS'))
        status,r=self.call('/api/login',{'username':'demo.one','password':'bad'});self.assertEqual((status,r['code']),(401,'WRONG_PASSWORD'))
        self.assertEqual(self.call('/api/login',{'username':'DEMO.ONE','password':'DemoPass123'})[0],200)
    def test_confirmation_mismatch(self):
        self.assertEqual(self.call('/api/register',{'username':'demo.one','password':'DemoPass123','confirm_password':'OtherPass123'})[0],400)
        with self.server.repo.connect() as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM users').fetchone()[0],0)
    def test_existing_accounts_and_isolation_after_reopen(self):
        # Create an account with the unchanged legacy API / schema.
        Auth(self.server.repo).register('legacy','LegacyPass123')
        self.assertEqual(self.call('/api/login',{'username':'legacy','password':'LegacyPass123'})[0],200)
        status,r=self.call('/api/declarations',copy.deepcopy(DEMO));self.assertEqual(status,200)
        b=self.new_client();self.assertEqual(self.register('second','SecondPass123',b)[0],200)
        self.assertEqual(self.call('/api/declarations',client=b),(200,[]))
        self.assertEqual(self.call('/api/declarations/'+str(r['id']),client=b)[0],404)
        self.call('/api/logout',{}); self.server.repo=Repository(self.path)
        self.assertEqual(self.call('/api/login',{'username':'legacy','password':'LegacyPass123'})[0],200)
        self.assertEqual(len(self.call('/api/declarations')[1]),1)
        with self.server.repo.connect() as c:
            row=c.execute('SELECT salt,digest FROM users WHERE username=?',('legacy',)).fetchone();self.assertNotEqual(row['digest'],'LegacyPass123');self.assertEqual(len(row['digest']),64)
