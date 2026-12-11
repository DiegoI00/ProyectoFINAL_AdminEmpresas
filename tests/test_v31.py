import copy, sqlite3, tempfile, unittest
from pathlib import Path
from contextlib import closing
from app import DEMO, Repository, clean
from auth import Auth
class NamingTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'db.sqlite3'; self.repo=Repository(self.path)
        auth=Auth(self.repo); auth.register('owner','DemoPass123'); auth.register('other','DemoPass456')
        with self.repo.connect() as c: self.a,self.b=[r[0] for r in c.execute('SELECT id FROM users ORDER BY id')]
        self.data=clean(copy.deepcopy(DEMO)); self.record=self.repo.save(self.data,[],owner=self.a); self.id=self.record['id']
    def tearDown(self):self.tmp.cleanup()
    def test_names_persist_without_new_revision(self):
        self.repo.rename(self.id,'Exportación de prueba',self.a); self.repo.rename(self.id,'Captura original',self.a,1)
        r=Repository(self.path).get(self.id,self.a)
        self.assertEqual(r['name'],'Exportación de prueba'); self.assertEqual(r['revisions'][0]['name'],'Captura original'); self.assertEqual(r['data'],self.data); self.assertEqual(len(r['revisions']),1)
        r=self.repo.save(self.data,[],self.id,self.a); self.assertEqual(r['name'],'Exportación de prueba'); self.assertEqual(r['revisions'][1]['name'],'Captura original'); self.assertEqual(r['revisions'][0]['name'],'')
    def test_names_private(self):
        for v in (None,1,999):
            with self.assertRaises(KeyError): self.repo.rename(self.id,'No autorizado',self.b,v)
        with self.assertRaises(KeyError): self.repo.rename(self.id,'No existe',self.a,999)
    def test_invalid_names(self):
        for value in ('  ','a'*101,'A\nB',None):
            with self.assertRaises(ValueError): self.repo.rename(self.id,value,self.a)
    def test_migration_v3(self):
        with closing(sqlite3.connect(self.path)) as c, c:
            c.execute('ALTER TABLE declarations DROP COLUMN name');c.execute('ALTER TABLE revisions DROP COLUMN name')
        r=Repository(self.path).get(self.id,self.a)
        self.assertEqual(r['name'],''); self.assertEqual(r['revisions'][0]['name'],''); self.assertEqual(r['data'],self.data)
        self.assertEqual(Repository(self.path).rename(self.id,'Migrado',self.a)['name'],'Migrado')
