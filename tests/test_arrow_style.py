# Modified by Codex for Ibrahim Salama, 2026-12-06: opt-in teaching arrow styles.
"""Browser-free guardrails: python -m unittest discover -s tests -p test_arrow_style.py -v."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import types
import unittest
ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/'skills/reaction-draw/scripts'
sys.path.insert(0,str(SCRIPTS))
import spec_validation
import check_rules

class ArrowStyleValidation(unittest.TestCase):
    def setUp(self):
        self.spec=json.loads((ROOT/'skills/reaction-draw/templates/radical_homolysis.json').read_text())
    def errors(self,d):return spec_validation.inspect_spec(d)[0]
    def test_valid_fixture(self):self.assertEqual([],self.errors(self.spec))
    def test_positive_style_keys(self):
        self.spec['style']={'electron_arrow_head_scale':2,'electron_arrow_continuous':True,'electron_arrow_color':'#4A5A1E','reaction_arrow_color':'#8B4E24','title_text_color':'#392E1C','condition_text_color':'#392E1C','electron_arrow_line_width_pt':1.17}
        self.assertEqual([],self.errors(self.spec))
    def test_invalid_style_types(self):
        for key,value in [('electron_arrow_head_scale',0),('electron_arrow_head_scale',True),('electron_arrow_line_width_pt',-1),('electron_arrow_line_width_pt',float('nan')),('electron_arrow_color','olive'),('reaction_arrow_color','#fff'),('electron_arrow_continuous',1)]:
            with self.subTest(key=key,value=value):
                d=copy.deepcopy(self.spec);d['style']={key:value};self.assertTrue(self.errors(d))
    def test_invalid_valence(self):
        sp=self.spec['panels'][0]['species'][0];sp['smiles']='[CH5:1][Cl:2]'
        self.assertTrue(any('valence' in s.lower() for s in self.errors(self.spec)))
    def test_invalid_electron_count(self):
        panel=next(p for p in self.spec['panels'] if p.get('arrows'))
        panel['arrows'][0]['electrons']=3
        self.assertTrue(any('electrons' in s for s in self.errors(self.spec)))
    def test_invalid_endpoint(self):
        panel=next(p for p in self.spec['panels'] if p.get('arrows'))
        panel['arrows'][0]['to']='missing:99999'
        self.assertTrue(self.errors(self.spec))
    def mock(self,color,requested='#4A5A1E'):
        return types.SimpleNamespace(style={'electron_arrow_color':requested},reload={'arrows':[{'kind':'curved','id':'e','color':color}]},resolved={'panels':[{'curved':[{'id':'e'}]}]},svg_text='<svg><path data-role="arrow" data-id="e" fill="'+(color or '#000000')+'"/></svg>')
    def test_requested_arrow_color(self):self.assertEqual([],check_rules.det_arrows_color(self.mock('#4a5a1e')))
    def test_wrong_black_arrow_rejected(self):self.assertTrue(check_rules.det_arrows_color(self.mock(None)))
    def test_wrong_colored_arrow_rejected(self):self.assertTrue(check_rules.det_arrows_color(self.mock('#8b4e24')))
    def test_default_black_still_accepted(self):self.assertEqual([],check_rules.det_arrows_color(self.mock(None,'#000000')))
if __name__=='__main__':unittest.main()
