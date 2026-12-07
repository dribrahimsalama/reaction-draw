# SPDX-License-Identifier: Apache-2.0
# Modified by Codex for Ibrahim Salama, 2026-12-07: actual display and native-check metadata agreement.
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills/reaction-draw/scripts'))
import specutil

class ReceivingAtomDisplay(unittest.TestCase):
    def label(self, enabled):
        data={'format':2,'panels':[{'id':'R','species':[{'id':'chain','smiles':'[CH3:1][CH2:2][CH3:3]'}],
             'arrows':[{'id':'a','from':'chain:1-2','to':'chain:2','electrons':1},
                       {'id':'b','from':'chain:1-2','to':'chain:1','electrons':1}]}],
              'style':{'electron_arrow_router':enabled}}
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plain.json';path.write_text(json.dumps(data),encoding='utf-8')
            spec=specutil.load_spec(path);resolved=specutil.resolve(spec)
        return next(a['label'] for a in resolved['panels'][0]['atoms'] if a['ref']=='R.chain:2')
    def test_router_receiving_carbon_is_labelled_in_check_metadata(self):
        self.assertIn('C',self.label(True))
    def test_legacy_receiving_carbon_stays_skeletal(self):
        self.assertIsNone(self.label(False))

if __name__=='__main__':unittest.main()
