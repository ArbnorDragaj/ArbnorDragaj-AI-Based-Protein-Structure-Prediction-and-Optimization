"""Modeli i thjeshtë HP dhe dy algoritme kërkimi në rrjetë 3D."""
import math
import random
import time
from dataclasses import dataclass, field

AMINOACIDET = 'ACDEFGHIKLMNPQRSTVWY'
HIDROFOBIKE = set('AVILMFWYC')
DREJTIMET = ((1,0,0), (-1,0,0), (0,1,0), (0,-1,0), (0,0,1), (0,0,-1))

def sekuenca_e_sakte(text):
    if not isinstance(text, str):
        raise ValueError('Sekuenca duhet të jetë tekst.')
    text = text.strip()
    if not text or any(c not in AMINOACIDET + AMINOACIDET.lower() for c in text):
        raise ValueError('Shkruaj një sekuencë me aminoacide të vlefshme: ' + AMINOACIDET)
    return text.upper()

def zinxhiri(n):
    return [(i, 0, 0) for i in range(n)]

def valide(pikat, n):
    if type(n) is not int or n <= 0 or len(pikat) != n:
        return False
    zena = set()
    for i, pika in enumerate(pikat):
        if (not isinstance(pika, tuple) or len(pika) != 3 or
                any(type(vlera) is not int for vlera in pika)):
            return False
        if pika in zena:
            return False
        if i and sum(abs(pika[k]-pikat[i-1][k]) for k in range(3)) != 1:
            return False
        zena.add(pika)
    return True

def kontaktet(sekuenca, pikat):
    """Numëron kontaktet H-H jo radhazi, secilin një herë."""
    zena = {p: i for i, p in enumerate(pikat)}
    kontakte = 0
    for i, (x, y, z) in enumerate(pikat):
        if sekuenca[i] not in HIDROFOBIKE:
            continue
        for dx, dy, dz in DREJTIMET:
            j = zena.get((x+dx, y+dy, z+dz), -1)
            if j > i + 1 and sekuenca[j] in HIDROFOBIKE:
                kontakte += 1
    return kontakte

def energjia(sekuenca, pikat, pesha=1.0):
    sekuenca = sekuenca_e_sakte(sekuenca)
    kontrollo_peshen(pesha)
    if not valide(pikat, len(sekuenca)):
        raise ValueError('Struktura është e pavlefshme ose gjatësia nuk përputhet.')
    return energjia_e_kontakteve(kontaktet(sekuenca, pikat), pesha)

def kontrollo_peshen(pesha):
    if isinstance(pesha, bool) or not isinstance(pesha, (int, float)):
        raise ValueError('Pesha duhet të jetë numër pozitiv dhe i fundëm.')
    try:
        e_sakte = math.isfinite(pesha) and pesha > 0
    except OverflowError:
        e_sakte = False
    if not e_sakte:
        raise ValueError('Pesha duhet të jetë pozitive dhe e fundme.')

def energjia_e_kontakteve(numri, pesha):
    try:
        e = -pesha * numri
        if math.isfinite(e):
            return e
    except OverflowError:
        pass
    raise ValueError('Energjia tejkalon saktësinë numerike. Zvogëlo peshën e kontakteve.')

def kontrollo_parametrat(sekuenca, pesha, kufiri, sekonda):
    """Kontroll i përbashkët edhe kur algoritmet thirren pa ndërfaqe."""
    sekuenca = sekuenca_e_sakte(sekuenca)
    kontrollo_peshen(pesha)
    if type(kufiri) is not int or kufiri <= 0:
        raise ValueError('Tentativat duhet të jenë numër i plotë pozitiv.')
    for emri, vlera in (('Pesha', pesha), ('Koha', sekonda)):
        if isinstance(vlera, bool) or not isinstance(vlera, (int, float)):
            raise ValueError(f'{emri} duhet të jetë numër pozitiv.')
        try:
            e_sakte = math.isfinite(vlera) and vlera > 0
        except OverflowError:
            e_sakte = False
        if not e_sakte:
            raise ValueError(f'{emri} duhet të jetë pozitive dhe e fundme.')
    return sekuenca

def rrotullo(pikat, pivot, boshti, shenja):
    qendra = pikat[pivot]
    rezultat = pikat[:pivot+1]
    for pika in pikat[pivot+1:]:
        x, y, z = (pika[k]-qendra[k] for k in range(3))
        if boshti == 0:
            e_re = (x, -shenja*z, shenja*y)
        elif boshti == 1:
            e_re = (shenja*z, y, -shenja*x)
        else:
            e_re = (-shenja*y, shenja*x, z)
        rezultat.append(tuple(e_re[k] + qendra[k] for k in range(3)))
    return rezultat

@dataclass
class Rezultati:
    algoritmi: str
    sekuenca: str
    pikat: list
    energjia: float
    gjeneruar: int = 0
    valide: int = 0
    invalide: int = 0
    hequr: int = 0
    koha: float = 0
    tentativa_me_e_mire: int = 0
    koha_me_e_mire: float = 0
    arsyeja: str = ''
    rezerve: bool = False
    historia: list = field(default_factory=list)
    prefikse_te_hequra: list = field(default_factory=list)
    plota_te_gjeneruara: int = 0
    plotesime_te_vleresuara: int = 0
    thellesia_maksimale: int = 0

def ploteso_drejt(prefiksi, n):
    """Provo gjashtë bishta të drejtë; mungesa e tyre nuk provon pamundësi."""
    zena = set(prefiksi)
    x, y, z = prefiksi[-1]
    for dx, dy, dz in DREJTIMET:
        bishti = [(x+dx*k, y+dy*k, z+dz*k) for k in range(1, n-len(prefiksi)+1)]
        if not any(p in zena for p in bishti):
            return prefiksi + bishti
    return None

def simulated_annealing(sekuenca, pesha, kufiri, sekonda, seed=42, *, ndalo=None):
    sekuenca = kontrollo_parametrat(sekuenca, pesha, kufiri, sekonda)
    if type(seed) is not int:
        raise ValueError('Seed duhet të jetë numër i plotë.')
    fillimi = time.perf_counter()
    rng = random.Random(seed)
    aktuale = zinxhiri(len(sekuenca))
    me_e_mira = aktuale.copy()
    e_aktuale = e_mire = energjia(sekuenca, aktuale, pesha)
    r = Rezultati('Simulated Annealing', sekuenca, me_e_mira, e_mire, historia=[(0, e_mire)])
    temperatura = 2.0
    if len(sekuenca) > 2:
        while r.gjeneruar < kufiri and time.perf_counter()-fillimi < sekonda:
            if ndalo is not None and ndalo.is_set():
                break
            kandidat = rrotullo(aktuale, rng.randrange(1, len(sekuenca)-1), rng.randrange(3), rng.choice((-1,1)))
            r.gjeneruar += 1
            if not valide(kandidat, len(sekuenca)):
                r.invalide += 1
            else:
                r.valide += 1
                e_re = energjia(sekuenca, kandidat, pesha)
                delta = e_re-e_aktuale
                if delta <= 0 or rng.random() < math.exp(-delta / temperatura):
                    aktuale, e_aktuale = kandidat, e_re
                    if e_aktuale < e_mire:
                        me_e_mira, e_mire = aktuale.copy(), e_aktuale
                        r.tentativa_me_e_mire = r.gjeneruar
                        r.koha_me_e_mire = time.perf_counter()-fillimi
                        r.historia.append((r.gjeneruar, e_mire))
            temperatura = max(1e-9, temperatura*0.995)
    r.pikat, r.energjia = me_e_mira, e_mire
    r.thellesia_maksimale = len(sekuenca)
    r.koha = time.perf_counter()-fillimi
    r.arsyeja = 'U arrit buxheti.' if r.gjeneruar >= kufiri else ('U arrit koha.' if len(sekuenca)>2 else 'Zinxhir i shkurtër.')
    if ndalo is not None and ndalo.is_set():
        r.arsyeja = 'U ndalua nga përdoruesi.'
    r.historia.append((r.gjeneruar, e_mire))
    return r

def beam_search(sekuenca, pesha, kufiri, sekonda, gjeresia=30, *, gjurmo_pruning=False, ndalo=None):
    sekuenca = kontrollo_parametrat(sekuenca, pesha, kufiri, sekonda)
    if type(gjeresia) is not int or gjeresia <= 0:
        raise ValueError('Gjerësia Beam duhet të jetë numër i plotë pozitiv.')
    fillimi = time.perf_counter()
    n = len(sekuenca)
    me_e_mira = zinxhiri(n)
    e_mire = energjia(sekuenca, me_e_mira, pesha)
    r = Rezultati('Beam Search', sekuenca, me_e_mira, e_mire, rezerve=n>2, historia=[(0,e_mire)])
    r.thellesia_maksimale = min(n,2)
    if n > 2:
        beam = [[(0,0,0),(1,0,0)]]
        perfundoi = True
        for thellesia in range(2, n):
            kandidatet = []
            for prefiksi in beam:
                zena = set(prefiksi)
                x,y,z = prefiksi[-1]
                for dx,dy,dz in DREJTIMET:
                    if ndalo is not None and ndalo.is_set():
                        perfundoi = False
                        break
                    if r.gjeneruar >= kufiri or time.perf_counter()-fillimi >= sekonda:
                        perfundoi = False
                        r.arsyeja = 'U arrit buxheti.' if r.gjeneruar >= kufiri else 'U arrit koha.'
                        break
                    r.gjeneruar += 1
                    p = (x+dx,y+dy,z+dz)
                    if p in zena:
                        r.invalide += 1
                        continue
                    r.valide += 1
                    i_ri = prefiksi + [p]
                    r.thellesia_maksimale = max(r.thellesia_maksimale,len(i_ri))
                    e = energjia(sekuenca[:len(i_ri)], i_ri, pesha)
                    kandidatet.append((e, tuple(i_ri)))
                    if len(i_ri) == n:
                        r.plota_te_gjeneruara += 1
                    if len(i_ri) == n and (r.rezerve or e < e_mire):
                        if e <= e_mire:
                            me_e_mira, e_mire = i_ri, e
                            r.tentativa_me_e_mire = r.gjeneruar
                            r.koha_me_e_mire = time.perf_counter()-fillimi
                            r.historia.append((r.gjeneruar, e_mire))
                            r.rezerve = False
                if not perfundoi:
                    break
            if not perfundoi:
                break
            kandidatet.sort()
            r.hequr += max(0, len(kandidatet)-gjeresia)
            if gjurmo_pruning:
                r.prefikse_te_hequra.extend(p for _, p in kandidatet[gjeresia:])
            beam = [list(p) for _,p in kandidatet[:gjeresia]]
            # Ruaj një strukturë të plotë edhe kur kërkimi ndalet në nivel pjesor.
            # Ky kontroll nuk heq asnjë prefiks nga kërkimi.
            for prefiksi in beam:
                if ndalo is not None and ndalo.is_set():
                    perfundoi = False
                    break
                if time.perf_counter()-fillimi >= sekonda:
                    perfundoi = False
                    r.arsyeja = 'U arrit koha.'
                    break
                plote = ploteso_drejt(prefiksi, n)
                if plote is not None:
                    r.plotesime_te_vleresuara += 1
                    e = energjia(sekuenca, plote, pesha)
                    if e < e_mire:
                        me_e_mira, e_mire = plote, e
                        r.tentativa_me_e_mire = r.gjeneruar
                        r.koha_me_e_mire = time.perf_counter()-fillimi
                        r.historia.append((r.gjeneruar, e_mire))
                        r.rezerve = len(prefiksi) < n
            if not perfundoi:
                break
            if not beam:
                break
        if perfundoi:
            r.arsyeja = 'Kërkimi përfundoi.'
    else:
        r.arsyeja = 'Zinxhir i shkurtër.'
    r.pikat, r.energjia = me_e_mira, e_mire
    if ndalo is not None and ndalo.is_set():
        r.arsyeja = 'U ndalua nga përdoruesi.'
    r.koha = time.perf_counter()-fillimi
    r.historia.append((r.gjeneruar, e_mire))
    return r
