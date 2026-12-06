"""Regresione për gabimet e auditimit përpara dorëzimit."""
import csv
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from aplikacioni.matja import mat_memorien
from aplikacioni.krahaso import krahaso
from aplikacioni.proteina import simulated_annealing, beam_search, valide
from aplikacioni.te_dhenat import lexo_csv
from eksperimente.integriteti import gjurma
from eksperimente.verifiko_rezultatet import kontrollo


class TestRobustesise(unittest.TestCase):
    def test_sekuenca_e_gjate_kalon_permes_stdin(self):
        memory=mat_memorien('SA','A'*40000,1,1,.000001,20)
        self.assertEqual(memory['energjia'],0)
        self.assertEqual(memory['kandidate'],0)
        self.assertGreater(memory['bajte'],0)

    def test_csv_error_raportohet_si_input_i_pavlefshem(self):
        with patch('builtins.open',return_value=io.StringIO('sequence\n'+'A'*140000+'\n')):
            with self.assertRaisesRegex(ValueError,'CSV nuk lexohet'):
                list(lexo_csv('input.csv'))

    def test_cli_ruan_rezultatet_kur_memoria_deshton(self):
        with tempfile.TemporaryDirectory() as t,patch('aplikacioni.krahaso.mat_memorien',side_effect=OSError('provë')):
            path=Path(t)/'run';results=krahaso('AAAA',path,buxheti=50)
            payload=json.loads((path/'rezultatet.json').read_text(encoding='utf-8'))
            self.assertEqual(len(results),2)
            self.assertTrue(all(valide(r.pikat,4) for r in results))
            self.assertTrue(all('gabimi' in m for m in payload['memoria_python']))

    def test_hash_i_tekstit_eshte_i_njejte_me_lf_dhe_crlf(self):
        with tempfile.TemporaryDirectory() as t:
            a=Path(t)/'a.py';b=Path(t)/'b.py'
            a.write_bytes(b'print(1)\nprint(2)\n')
            b.write_bytes(b'\xef\xbb\xbfprint(1)\r\nprint(2)\r\n')
            self.assertEqual(gjurma(a),gjurma(b))

    def test_matja_e_memories_riprodhon_punen_me_buxhet_fiks(self):
        for name,solver in (('SA',simulated_annealing),('Beam',beam_search)):
            r=solver('AAAAAAAA',1,200,30)
            m=mat_memorien(name,'AAAAAAAA',1,200,30,30)
            self.assertEqual(m['energjia'],r.energjia)
            self.assertEqual(m['kandidate'],r.gjeneruar)

    def test_worker_i_memories_duhet_te_ktheje_skemë_valide(self):
        with patch('aplikacioni.matja.ekzekuto_procesin',return_value='{}'):
            with self.assertRaisesRegex(RuntimeError,'fusha'):
                mat_memorien('SA','AAAA',1,10,1,20)


class TestVerifikuesit(unittest.TestCase):
    def setUp(self):
        source=Path(__file__).resolve().parents[1]/'rezultate'
        config=json.loads((source/'konfigurimi.json').read_text(encoding='utf-8')) if source.exists() else {}
        if config.get('versioni')!=2: self.skipTest('Gjenero serinë e re së pari.')
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name)/'rezultate';shutil.copytree(source,self.folder)

    def rehash(self,name):
        p=self.folder/'konfigurimi.json';c=json.loads(p.read_text(encoding='utf-8'))
        c['artifact_sha256'][name]=gjurma(self.folder/name)
        p.write_text(json.dumps(c),encoding='utf-8')

    def mutate_csv(self,name,edit):
        p=self.folder/name
        with p.open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
        edit(rows)
        with p.open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        self.rehash(name)

    def test_refuzon_pruning_global_te_gabuar(self):
        def edit(rows):
            r=next(r for r in rows if r['algoritmi']=='Beam Search' and r['gjatesia']=='8')
            r['hequr_globale']=str(int(r['hequr_globale'])+1)
        self.mutate_csv('referenca_ekzakte.csv',edit)
        with self.assertRaisesRegex(ValueError,'global'): kontrollo(self.folder)

    def test_refuzon_perseritjen_e_dyfishuar(self):
        def edit(rows):
            r=next(r for r in rows if r['algoritmi']=='Beam' and r['perseritja']=='2')
            r['perseritja']='1'
        self.mutate_csv('rezultatet.csv',edit)
        with self.assertRaisesRegex(ValueError,'dyfishuara'): kontrollo(self.folder)

    def test_refuzon_width_me_energji_pa_kuptim(self):
        self.mutate_csv('beam_width.csv',lambda rows:rows[0].update(energjia='not-a-number'))
        with self.assertRaises(ValueError): kontrollo(self.folder)

    def test_refuzon_png_te_demtuar_edhe_me_hash_te_ri(self):
        (self.folder/'energjia.png').write_bytes(b'x');self.rehash('energjia.png')
        with self.assertRaises((ValueError,SyntaxError,OSError)): kontrollo(self.folder)

    def test_refuzon_statistika_te_gabuara(self):
        self.mutate_csv('permbledhja.csv',lambda rows:rows[0].update(energjia_mesatare='999'))
        with self.assertRaisesRegex(ValueError,'Statistik'): kontrollo(self.folder)

    def test_refuzon_matje_memorieje_me_pune_tjeter(self):
        self.mutate_csv('rezultatet.csv',lambda rows:rows[0].update(memoria_kandidate='0'))
        with self.assertRaisesRegex(ValueError,'memories'): kontrollo(self.folder)
