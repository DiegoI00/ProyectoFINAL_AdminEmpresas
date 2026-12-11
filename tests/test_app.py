import copy, tempfile, unittest
from pathlib import Path
from app import DEMO, Validator, Repository, PDFService, clean
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.repo=Repository(Path(self.tmp.name)/'test.sqlite3'); self.data=clean(copy.deepcopy(DEMO)); self.validator=Validator()
    def tearDown(self): self.tmp.cleanup()
    def test_demo_complete(self): self.assertEqual(self.validator.validate(self.data),[])
    def test_missing(self):
        self.data['shipper']=''; self.assertIn('shipper',[e['field'] for e in self.validator.validate(self.data)])
    def test_formats(self):
        self.data['awb']='123'; self.data['origin']='XX'; self.data['items'][0]['un']='UN ABCD'; self.data['items'][0]['quantity']='-1'; self.data['items'][0]['packages']='1.5'
        self.assertEqual({e['field'] for e in self.validator.validate(self.data)}, {'awb','origin','items.0.un','items.0.quantity','items.0.packages'})
    def test_nonfinite(self):
        self.data['items'][0]['quantity']='nan'; self.assertTrue(self.validator.validate(self.data))
    def test_no_items(self):
        self.data['items']=[]; self.assertTrue(self.validator.validate(self.data))
    def test_versions(self):
        self.data['awb']=''; r=self.repo.save(self.data,self.validator.validate(self.data)); self.assertEqual(r['status'],'incomplete'); self.data['awb']=DEMO['awb']; r=self.repo.save(self.data,[],r['id']); self.assertEqual(r['status'],'ready'); self.assertEqual([x['version'] for x in r['revisions']],[2,1]); self.assertEqual(r['revisions'][1]['data']['awb'],''); self.assertEqual(len(self.repo.list()),1)
    def test_duplicate(self):
        r=self.repo.save(self.data,[]); s=self.repo.save(r['data'],[]); self.assertNotEqual(r['id'],s['id']); self.assertEqual(s['revisions'][0]['version'],1)
    def test_pdf(self):
        r=self.repo.save(self.data,[]); pdf=PDFService().generate(r); self.assertTrue(pdf.startswith(b'%PDF')); self.assertGreater(len(pdf),1000)
if __name__=='__main__': unittest.main()
