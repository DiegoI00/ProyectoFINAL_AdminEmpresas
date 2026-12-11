import unittest,io,copy
from docx import Document
from test_v2 import sample
from app import Validator
from pdf_export import word_bytes

def text(doc):
    return ' '.join(doc.element.body.itertext())
class ExportTests(unittest.TestCase):
    def test_air_fields_and_unsigned(self):
        d=sample();d['shipper_ref']='REF-AIR';d['items'][0]['authorization']='DEMO-AUTH'
        doc=Document(io.BytesIO(word_bytes({'id':12,'data':d})))
        all_text=text(doc)
        for v in ('REF-AIR','DEMO-AUTH','UN 3480','CARGO AIRCRAFT ONLY','UNSIGNED','Pending professional review'):
            self.assertIn(v,all_text)
    def test_air_multipage(self):
        d=sample();d['items']*=4;doc=Document(io.BytesIO(word_bytes({'id':1,'data':d})))
        self.assertIn('Page 2 of 2 Pages',text(doc));self.assertEqual(len(doc.tables),2)
    def test_sea_template(self):
        d=sample('UN 1090','sea');doc=Document(io.BytesIO(word_bytes({'id':1,'data':d})))
        self.assertIn('MULTIMODAL DANGEROUS GOODS FORM',text(doc));self.assertEqual(doc.tables[0].cell(10,0).tables[0].cell(0,2).text,'5')
    def test_radioactive_not_supported(self):
        d=sample();d['items'][0]['hazard']='7';self.assertTrue(any('no radiactiva' in e['message'] for e in Validator().validate(d)))
