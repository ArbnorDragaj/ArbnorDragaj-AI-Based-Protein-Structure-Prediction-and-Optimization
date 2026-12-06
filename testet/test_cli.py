import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from aplikacioni.krahaso import krahaso
from eksperimente.referenca import energjia_e_pavarur


class TestCli(unittest.TestCase):
    def test_cli_ruan_rezultatin_pa_gui(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)/'dalja'
            run=subprocess.run([sys.executable,'-B','-m','aplikacioni.krahaso','AAAA','--dalja',str(folder),
                                '--buxheti','100','--pa-memorie'],cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            data=json.loads((folder/'rezultatet.json').read_text(encoding='utf-8'))
            self.assertEqual(data['memoria_python'],[None,None])
            for r in data['rezultatet']:
                self.assertEqual(r['energjia'],energjia_e_pavarur(r['sekuenca'],r['pikat']))
            self.assertTrue((folder/'koordinatat.csv').exists())
            with self.assertRaises(FileExistsError):
                krahaso('AAAA',folder)

    def test_cli_nuk_importon_biblioteka_grafike(self):
        run=subprocess.run([sys.executable,'-B','-c',
            "import aplikacioni.krahaso,sys; assert 'tkinter' not in sys.modules and 'matplotlib' not in sys.modules"],
            cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True)
        self.assertEqual(run.returncode,0,run.stderr)
