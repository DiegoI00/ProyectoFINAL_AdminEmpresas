import copy
import unittest
from app import Validator
from test_v2 import sample
from rules import demo_rules, NOTICE

class ValidationTargetTests(unittest.TestCase):
    def test_passenger_error_targets_global_aircraft(self):
        d=sample(); d['aircraft']='PAX'
        d['items'][0].update(group='II',test_summary='no')
        errors={x['code']:x for x in Validator().validate(d)}
        self.assertEqual(errors['BAT-03']['field'],'aircraft')
        self.assertEqual(errors['BAT-03']['item_index'],0)
        self.assertEqual(errors['DG-02']['field'],'items.0.group')
        self.assertEqual(errors['BAT-02']['field'],'items.0.test_summary')
        d['aircraft']='CAO'
        self.assertNotIn('BAT-03',{x.get('code') for x in Validator().validate(d)})

    def test_multiple_merchandise_rows(self):
        d=sample(); d['aircraft']='PAX'; d['items'].append(copy.deepcopy(d['items'][0]))
        d['items'][1]['test_summary']='no'
        errors=Validator().validate(d)
        self.assertEqual([x['item_index'] for x in errors if x.get('code')=='BAT-03'],[0,1])
        self.assertEqual([x['field'] for x in errors if x.get('code')=='BAT-02'],['items.1.test_summary'])

    def test_radioactive_subsidiary_targets_actual_field(self):
        d=sample();d['items'][0]['subsidiary']='7'
        self.assertTrue(any(x['field']=='items.0.subsidiary' and 'Clase 7' in x['message'] for x in Validator().validate(d)))

    def test_scope_and_warnings_remain(self):
        d=sample();self.assertIn('BAT-04',{x['code'] for x in demo_rules(d)[1]})
        self.assertIn('Revisión profesional',NOTICE)
        d['items'][0]['un']='UN 9999'
        self.assertIn('SCOPE-01',{x['code'] for x in demo_rules(d)[1]})
