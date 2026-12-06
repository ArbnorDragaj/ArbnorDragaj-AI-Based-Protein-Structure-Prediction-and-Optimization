"""Validim strikt i artefakteve, jo vetëm kontroll i ekzistencës së skedarëve."""
import csv
from eksperimente.integriteti import gjurma, burimet
import json
import math
from itertools import product
from pathlib import Path
from statistics import mean, stdev
from functools import lru_cache
from aplikacioni.proteina import valide, beam_search, simulated_annealing
from eksperimente.referenca import energjia_e_pavarur, analizo_ekzakt

FIGURAT = ('energjia','koha_s','memoria_kib','kandidate','konvergjenca',
           'pruning_lokal_perqind','referenca_ekzakte','pruning_global','beam_width')

def kerko(condition, message):
    if not condition:
        raise ValueError(message)


def kontrollo(folder):
    folder=Path(folder)
    def lexo(name):
        with (folder/name).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.DictReader(f,strict=True))
    config=json.loads((folder/'konfigurimi.json').read_text(encoding='utf-8'))
    kerko(config.get('versioni')==2 and config.get('statusi')=='përfunduar','Seri jo e përfunduar/version i panjohur.')
    required={'rezultatet.csv','historite.json','permbledhja.csv','referenca_ekzakte.csv','beam_width.csv'}
    required.update(name+'.png' for name in FIGURAT)
    hashes=config.get('artifact_sha256',{})
    kerko(required <= hashes.keys(),'Manifestit i mungojnë artefakte.')
    for name, digest in hashes.items():
        kerko(Path(name).name==name,'Emër artefakti i pavlefshëm.')
        kerko(gjurma(folder/name)==digest,f'Artefakti ndryshoi: {name}')
    source=Path(__file__).resolve().parents[1]
    for name,digest in config.get('source_sha256',{}).items():
        kerko((source/name).resolve().is_relative_to(source),'Emër burimi i pavlefshëm.')
        kerko(gjurma(source/name)==digest,f'Kodi ndryshoi: {name}; rigjenero serinë.')
    kerko(config.get('source_sha256')==burimet(source),'Gjurma e burimeve nuk përputhet.')
    rows=lexo('rezultatet.csv')
    histories=json.loads((folder/'historite.json').read_text(encoding='utf-8'))
    summary=lexo('permbledhja.csv')
    references=lexo('referenca_ekzakte.csv')
    models=config['familjet']; lengths=config['gjatesite']; seeds=config['seeds']
    expected=set(product(models,lengths,('SA','Beam'),range(1,len(seeds)+1)))
    key=lambda r:(r['familja'],int(r['gjatesia']),r['algoritmi'],int(r['perseritja']))
    kerko(len(rows)==len(expected) and {key(r) for r in rows}==expected,'Përsëritje të dyfishuara/munguara në CSV.')
    kerko(len(histories)==len(expected) and {key(r) for r in histories}==expected,'Histori të dyfishuara/munguara.')
    hist={key(h):h for h in histories}
    def finite(value, nonnegative=False):
        x=float(value)
        kerko(math.isfinite(x) and (not nonnegative or x>=0),'Vlerë numerike e pavlefshme.')
        return x
    def history_ok(h, count, energy):
        kerko(bool(h) and h[0]==[0,0] and h[-1]==[count,energy],'Skaje të gabuara të historisë.')
        kerko(all(type(k) is int and 0<=k<=count and math.isfinite(e) for k,e in h),'Histori e pavlefshme.')
        kerko(all(a[0]<=b[0] and a[1]>=b[1] for a,b in zip(h,h[1:])),'Histori jo monotone.')
    for r in rows:
        h=hist[key(r)]; n=int(r['gjatesia']); e=finite(r['energjia'])
        model=models[r['familja']]; seq=(model*(n//len(model)+1))[:n]
        kerko(r['sekuenca']==seq,'Sekuenca nuk përputhet me konfigurimin.')
        p=[tuple(x) for x in h['koordinatat']]
        kerko(valide(p,n) and e==energjia_e_pavarur(seq,p),'Strukturë/energji e gabuar.')
        counts={k:int(r[k]) for k in ('kandidate','valide','invalide','hequr_beam','plotesime_te_vleresuara')}
        kerko(all(x>=0 for x in counts.values()),'Numërues negativ.')
        kerko(counts['kandidate']==counts['valide']+counts['invalide'],'Numërues jo konsistent.')
        kerko(counts['hequr_beam']<=counts['valide'] and counts['kandidate']<=config['kandidate'],'Buxhet/heqje e gabuar.')
        kerko(int(r['kandidate_dhe_plotesime'])==counts['kandidate']+counts['plotesime_te_vleresuara'],'Shumë e gabuar.')
        pruning=100*counts['hequr_beam']/counts['valide'] if counts['valide'] else 0
        kerko(math.isclose(finite(r['pruning_lokal_perqind']),pruning,abs_tol=1e-10),'Pruning lokal i gabuar.')
        kerko(0<=finite(r['koha_me_e_mire_s'])<=finite(r['koha_s'],True),'Kohë e gabuar.')
        finite(r['memoria_kib'],True); finite(r['memoria_energjia'])
        kerko(int(r['memoria_kandidate'])==counts['kandidate'],'Matja e memories nuk përfundoi të njëjtën punë.')
        kerko(float(r['memoria_energjia'])==e,'Energjia e matjes së memories ndryshon.')
        kerko(1<=int(r['thellesia_maksimale'])<=n,'Thellësi e gabuar.')
        kerko(r['rezerve'] in ('True','False'),'Flamur i gabuar.')
        if r['algoritmi']=='SA':
            kerko(int(r['seed'])==seeds[int(r['perseritja'])-1],'Seed i gabuar.')
            kerko(counts['hequr_beam']==counts['plotesime_te_vleresuara']==0,'SA nuk përdor pruning Beam.')
        history_ok(h['historia'],counts['kandidate'],e)
    expected_summary=set(product(models,lengths,('SA','Beam')))
    skey=lambda r:(r['familja'],int(r['gjatesia']),r['algoritmi'])
    kerko(len(summary)==len(expected_summary) and {skey(r) for r in summary}==expected_summary,'Përmbledhje jo e plotë/unike.')
    for s in summary:
        group=[r for r in rows if skey(r)==skey(s)]
        kerko(int(s['perseritje'])==len(group),'Numër përsëritjesh i gabuar.')
        kerko(float(s['energjia_me_e_mire'])==min(float(r['energjia']) for r in group),'Minimum i gabuar.')
        kerko(int(s['rezerva'])==sum(r['rezerve']=='True' for r in group),'Numër rezervash i gabuar.')
        for metric in ('energjia','koha_s','memoria_kib','kandidate','koha_me_e_mire_s'):
            values=[float(r[metric]) for r in group]
            for suffix,value in (('_mesatare',mean(values)),('_std',stdev(values))):
                kerko(math.isclose(finite(s[metric+suffix]),value,abs_tol=1e-12),'Statistikë e gabuar.')
    ref_expected=set(product(models,(4,6,8),('Simulated Annealing','Beam Search')))
    kerko(len(references)==len(ref_expected) and {skey(r) for r in references}==ref_expected,'Referenca jo unike/të plota.')
    for r in references:
        model=models[r['familja']]; seq=(model*2)[:int(r['gjatesia'])]
        ref,bs=_reference(seq)
        solver=bs if r['algoritmi']=='Beam Search' else simulated_annealing(seq,1,3000,30,1)
        kerko(float(r['energjia'])==solver.energjia,'Energjia e referencës nuk riprodhohet.')
        kerko(int(r['optimumi'])==ref['optimumi'] and int(r['struktura_valide'])==ref['struktura_valide'],'Referencë e gabuar.')
        kerko(float(r['hendeku'])==solver.energjia-ref['optimumi']>=0,'Hendek i gabuar.')
        if r['algoritmi']=='Beam Search':
            kerko(int(r['hequr_globale'])==ref['hequr_globale'],'Numërim global i gabuar.')
            kerko(math.isclose(float(r['pruning_global_perqind']),ref['pruning_global_perqind'],abs_tol=1e-12),'Pruning global i gabuar.')
            kerko(ref['struktura_valide']==ref['hequr_globale']+bs.plota_te_gjeneruara,'Ndarje jo e plotë.')
        else:
            kerko(r['hequr_globale']==r['pruning_global_perqind']=='','SA pa përqindje globale të provuar.')
    widths=lexo('beam_width.csv'); wexpected=set(product((30,60),(5,20,60),(1,2,3)))
    wkey=lambda r:tuple(int(r[k]) for k in ('gjatesia','beam_width','perseritja'))
    kerko(len(widths)==len(wexpected) and {wkey(r) for r in widths}==wexpected,'Beam width jo i plotë/unik.')
    for r in widths:
        n=int(r['gjatesia']); seq=('ACDEFGHIKLMNPQRSTVWY'*3)[:n]
        p=[tuple(x) for x in json.loads(r['koordinatat'])]; e=finite(r['energjia'])
        kerko(valide(p,n) and e==energjia_e_pavarur(seq,p),'Strukturë/energji Beam width e gabuar.')
        count=int(r['kandidate'])
        kerko(0<=count<=config['kandidate'] and count==int(r['valide'])+int(r['invalide']),'Numërues Beam width i gabuar.')
        finite(r['koha_s'],True); history_ok(json.loads(r['historia']),count,e)
    import matplotlib.image as mpimg
    for name in FIGURAT:
        picture=mpimg.imread(folder/(name+'.png'))
        kerko(picture.ndim==3 and min(picture.shape[:2])>=100,'PNG jo grafik i vlefshëm.')
    print(f'Kaluan: {len(rows)} struktura, {len(summary)} përmbledhje, {len(references)} referenca, {len(widths)} prova width, 9 PNG dhe hash-et.')
    return True


@lru_cache(maxsize=16)
def _reference(seq):
    bs=beam_search(seq,1,30000,30,20,gjurmo_pruning=True)
    return analizo_ekzakt(seq,bs.prefikse_te_hequra),bs


if __name__=='__main__':
    kontrollo(Path(__file__).resolve().parents[1]/'rezultate')
