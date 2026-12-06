"""Kontrolle integrimi për importin, eksportin dhe parametrat e rezultateve."""
import json
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch
from aplikacioni.main import Aplikacioni
from aplikacioni.grafiket import hap_konvergjencen


class TestGui(unittest.TestCase):
    def setUp(self):
        try:
            self.root=tk.Tk()
        except tk.TclError as error:
            self.skipTest(f'GUI kërkon ekran: {error}')
        self.root.withdraw()
        self.app=Aplikacioni(self.root)

    def tearDown(self):
        if getattr(self,'root',None) is not None:
            self.root.after_cancel(self.app.poll_id)
            self.root.update_idletasks()
            self.root.destroy()

    def test_importi_dhe_ndryshimi_manual_i_burimit(self):
        record={'id':'shembull','sekuenca':'AAAA','skedari':'input.fa'}
        with patch('aplikacioni.main.zgjidh_sekuencen',return_value=record):
            self.app.importo()
        self.assertEqual(self.app.fushat['gjatesia'].get(),'4')
        self.assertEqual(self.app.burimi,record)
        self.app.fushat['sekuenca'].set('AAAD')
        self.assertIsNone(self.app.burimi)

    def test_ndalo_ruan_rezultatet_e_pjesshme(self):
        self.app.fushat['tentativa'].set('10000000')
        self.app.fushat['koha'].set('30')
        self.app.nis();self.app.ndalo()
        deadline=time.monotonic()+10
        with patch('aplikacioni.main.messagebox.showerror') as error:
            while self.app.ne_pune and time.monotonic()<deadline:
                self.root.update();time.sleep(.01)
            error.assert_not_called()
        self.assertFalse(self.app.ne_pune)
        self.assertEqual(len(self.app.rezultatet),2)
        self.assertEqual(str(self.app.teksti['state']),'disabled')
        original=self.app.teksti.get('1.0','end')
        self.app.teksti.insert('end','ndryshim manual')
        self.assertEqual(self.app.teksti.get('1.0','end'),original)
        self.assertTrue(self.app.konfigurimi['ndaluar'])
        self.assertEqual(self.app.memoriet,[None,None])
        self.assertIn('e pamatur',self.app.teksti.get('1.0','end'))

    def test_mbyllja_pret_ndalimin_e_punes(self):
        self.app.fushat['tentativa'].set('10000000')
        self.app.fushat['koha'].set('30')
        closed=[]
        root=self.root
        root.bind('<Destroy>',lambda event:closed.append(True) if event.widget is root else None)
        self.app.nis();self.app.mbyll()
        deadline=time.monotonic()+10
        while not closed and time.monotonic()<deadline:
            root.update();time.sleep(.01)
        if closed:
            self.root=None
        self.assertTrue(closed)
        self.assertFalse(self.app.worker.is_alive())

    def test_importi_i_pavlefshem_ruan_sekuencen(self):
        original=self.app.fushat['sekuenca'].get()
        with patch('aplikacioni.main.zgjidh_sekuencen',side_effect=ValueError('prove')), patch('aplikacioni.main.messagebox.showerror') as error:
            self.app.importo()
            error.assert_called_once()
        self.assertEqual(self.app.fushat['sekuenca'].get(),original)

    def test_eksporti_perdor_parametrat_e_ekzekutimit(self):
        self.app.fushat['sekuenca'].set('AAAA')
        self.app.fushat['tentativa'].set('100')
        with patch('aplikacioni.main.messagebox.showerror') as error:
            self.app.nis()
            self.app.fushat['pesha'].set('2')
            deadline=time.monotonic()+15
            while not self.app.rezultatet and time.monotonic()<deadline:
                self.root.update();time.sleep(.01)
            error.assert_not_called()
        self.assertEqual(len(self.app.rezultatet),2)
        with tempfile.TemporaryDirectory() as temporary:
            p=Path(temporary)/'rezultatet.json'
            with patch('aplikacioni.main.filedialog.asksaveasfilename',return_value=str(p)):
                self.app.eksporto()
            data=json.loads(p.read_text(encoding='utf-8'))
            self.assertEqual(data['parametrat']['pesha'],1)
            self.assertEqual(data['rezultatet'][0]['sekuenca'],'AAAA')
        window=hap_konvergjencen(self.root,self.app.rezultatet)
        self.root.update()
        self.assertTrue(window.winfo_exists())
        window.update_idletasks()
        window.destroy()

    def test_butonat_e_hequr_nuk_shfaqen(self):
        def tekstet(widget):
            found=[]
            for child in widget.winfo_children():
                if 'text' in child.keys(): found.append(str(child['text']))
                found.extend(tekstet(child))
            return found
        labels=tekstet(self.root)
        self.assertNotIn('Importo CSV / FASTA',labels)
        self.assertNotIn('Eksporto rezultatet',labels)

    def test_memoria_e_deshtuar_ruan_rezultatet_dhe_pamjen(self):
        self.app.fushat['sekuenca'].set('AAAA')
        self.app.fushat['tentativa'].set('50')
        with patch('aplikacioni.main.mat_memorien',side_effect=RuntimeError('provë memorieje')):
            self.app.nis()
            deadline=time.monotonic()+10
            while self.app.ne_pune and time.monotonic()<deadline:
                self.root.update();time.sleep(.01)
        self.assertEqual(len(self.app.rezultatet),2)
        self.assertTrue(all('gabimi' in m for m in self.app.memoriet))
        self.assertIn('provë memorieje',self.app.teksti.get('1.0','end'))
        x,y,z=self.app.boshti.lines[0].get_data_3d()
        self.assertEqual(list(zip(x,y,z)),self.app.rezultatet[0].pikat)
        before=self.app.zoom;self.app.zmadho(1.15)
        self.assertGreater(self.app.zoom,before)
