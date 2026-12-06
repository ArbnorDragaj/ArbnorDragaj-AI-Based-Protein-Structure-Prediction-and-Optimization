"""Shfaq grafikët e ruajtur të eksperimenteve brenda aplikacionit."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from matplotlib.image import imread


GRAFIKET = {
    'Energjia': 'energjia.png',
    'Koha': 'koha_s.png',
    'Memoria Python': 'memoria_kib.png',
    'Kandidatët': 'kandidate.png',
    'Konvergjenca': 'konvergjenca.png',
    'Pruning lokal': 'pruning_lokal_perqind.png',
    'Referenca ekzakte': 'referenca_ekzakte.png',
    'Pruning global ekzakt': 'pruning_global.png',
    'Gjerësia Beam': 'beam_width.png',
}

SHPJEGIMET = {
    'Energjia': 'Energjia sipas gjatësisë së sekuencës. Vlera më e ulët është më e mirë në modelin HP.',
    'Koha': 'Koha e ekzekutimit në sekonda sipas gjatësisë së sekuencës.',
    'Memoria Python': 'Kulmi i alokimeve Python, matur veçmas me tracemalloc; jo RAM-i i gjithë procesit.',
    'Kandidatët': 'Numri i kandidatëve të gjeneruar; përfshin kandidatët validë dhe invalidë.',
    'Konvergjenca': 'Mesatarja e energjisë më të mirë për çdo gjatësi dhe familje. Pas ndalimit mbahet energjia finale.',
    'Pruning lokal': 'Kandidatët validë të hequr nga gjerësia Beam / të gjithë kandidatët validë të gjeneruar.',
    'Referenca ekzakte': 'Diferenca nga optimumi i numëruar plotësisht për gjatësi 4, 6 dhe 8. Zero do të thotë optimal.',
    'Pruning global ekzakt': 'Pjesa e strukturave valide që hiqet nga zgjerimi Beam përmes prefikseve të hequra, n ≤ 8.',
    'Gjerësia Beam': 'Efekti i Beam width në energji dhe kohë, me të njëjtin buxhet. B më i madh nuk garanton energji më të mirë.',
}


def hap_grafiket(parent):
    folder = Path(__file__).resolve().parents[1] / 'rezultate'
    te_pranishem = {emri: folder / skedari for emri, skedari in GRAFIKET.items()
                   if (folder / skedari).is_file()}
    if not te_pranishem:
        messagebox.showinfo('Grafikët mungojnë',
                            'Ekzekuto python -m eksperimente.eksperimente për të krijuar grafikët.', parent=parent)
        return

    dritarja = tk.Toplevel(parent)
    dritarja.title('Grafikët e eksperimenteve')
    dritarja.geometry('1100x650')
    dritarja.minsize(650, 400)
    paneli = ttk.Frame(dritarja, padding=10)
    paneli.pack(fill='x')
    ttk.Label(paneli, text='Zgjidh grafikun:').pack(side='left', padx=(0, 10))
    zgjedhja = tk.StringVar(dritarja, value=next(iter(te_pranishem)))
    lista = ttk.Combobox(paneli, textvariable=zgjedhja,
                         values=list(te_pranishem), state='readonly')
    lista.pack(side='left')
    ttk.Label(dritarja, text='Rezultatet e eksperimenteve të ruajtura; jo të simulimit aktual.',
              padding=(10, 0, 10, 5)).pack(anchor='w')
    shpjegimi = tk.StringVar(dritarja)
    ttk.Label(dritarja, textvariable=shpjegimi, wraplength=620,
              padding=(10, 0, 10, 5)).pack(anchor='w')
    figura = Figure(figsize=(10, 5), dpi=100)
    boshti = figura.add_subplot(111)
    figura.subplots_adjust(left=0, right=1, bottom=0, top=1)
    canvas = FigureCanvasTkAgg(figura, master=dritarja)
    NavigationToolbar2Tk(canvas, dritarja).update()
    canvas.get_tk_widget().pack(fill='both', expand=True)

    def shfaq(event=None):
        shpjegimi.set(SHPJEGIMET[zgjedhja.get()])
        try:
            imazhi = imread(te_pranishem[zgjedhja.get()])
        except (OSError, ValueError, SyntaxError) as gabim:
            boshti.clear()
            boshti.set_axis_off()
            boshti.text(0.5, 0.5, 'Grafiku i zgjedhur nuk mund të lexohet.',
                        ha='center', va='center', transform=boshti.transAxes)
            canvas.draw_idle()
            messagebox.showerror('Grafiku nuk hapet', str(gabim), parent=dritarja)
            return
        boshti.clear()
        boshti.imshow(imazhi)
        boshti.set_axis_off()
        canvas.draw_idle()

    lista.bind('<<ComboboxSelected>>', shfaq)
    shfaq()
    return dritarja


def hap_konvergjencen(parent, results):
    if not results:
        return None
    window = tk.Toplevel(parent)
    window.title('Konvergjenca e rezultatit të fundit')
    window.geometry('850x550')
    ttk.Label(window, text='Propozimet SA dhe zgjerimet Beam nuk përfaqësojnë të njëjtën sasi pune.',
              padding=10, wraplength=700).pack(anchor='w')
    fig = Figure(figsize=(8,5),dpi=100)
    ax = fig.add_subplot(111)
    for r in results:
        x,y=zip(*r.historia)
        ax.step(x,y,where='post',label=r.algoritmi)
    ax.set(xlabel='Kandidatët e kërkimit',ylabel='Energjia më e mirë',
           title=f'Rezultati i fundit: {len(results[0].sekuenca)} aminoacide')
    ax.grid(alpha=.25)
    ax.legend()
    fig.tight_layout()
    canvas=FigureCanvasTkAgg(fig,master=window)
    NavigationToolbar2Tk(canvas,window).update()
    canvas.get_tk_widget().pack(fill='both',expand=True)
    canvas.draw_idle()
    return window
