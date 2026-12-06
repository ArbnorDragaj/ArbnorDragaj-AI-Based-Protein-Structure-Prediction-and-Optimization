# AI-Based Protein Structure Prediction and Optimization

Projekt universitar për lëndën **Dizajnimi i Algoritmeve**. Programi merr një sekuencë aminoacidesh, kërkon struktura të vlefshme në hapësirë 3D dhe krahason dy algoritme: **Simulated Annealing** dhe **Beam Search**.

Struktura shfaqet në një dritare interaktive ku mund të rrotullohet me maus. Projekti përfshin edhe eksperimente, grafikë dhe teste.

> **Kufizim:** ky është model edukativ i thjeshtuar HP në rrjetë kubike. Ai ilustron kërkimin dhe optimizimin; nuk është parashikim biologjik i saktë i strukturës reale të një proteine.

Për dorëzim dhe demonstrim shih [DOREZIMI.md](dokumentacioni/DOREZIMI.md). Kërkesat origjinale ruhen te [KERKESAT_PROJEKTIT.txt](dokumentacioni/KERKESAT_PROJEKTIT.txt).

## Përmbajtja

- [Qëllimi dhe funksionet](#qëllimi-dhe-funksionet)
- [Instalimi dhe nisja](#instalimi-dhe-nisja)
- [Përdorimi i aplikacionit](#përdorimi-i-aplikacionit)
- [Modeli dhe energjia](#modeli-dhe-energjia)
- [Algoritmet](#algoritmet)
- [Matjet dhe rezultatet](#matjet-dhe-rezultatet)
- [Eksperimentet dhe grafikët](#eksperimentet-dhe-grafikët)
- [Sekuenca nga CSV / FASTA dhe dataset-e lokale](#sekuenca-nga-csv--fasta-dhe-dataset-e-lokale)
- [Testet](#testet)
- [Struktura e projektit](#struktura-e-projektit)
- [Kufizimet](#kufizimet)

## Qëllimi dhe funksionet

Numri i mënyrave në të cilat një proteinë mund të paloset rritet shumë shpejt me gjatësinë e sekuencës. Projekti demonstron si mund të kërkohet një strukturë me energji të ulët pa u shqyrtuar të gjitha mundësitë.

Aplikacioni:

- pranon sekuenca me 20 aminoacidet standarde;
- kontrollon mbivendosjet dhe lidhjet ndërmjet aminoacideve;
- ekzekuton dy algoritmet njëri pas tjetrit dhe krahason rezultatet;
- shfaq strukturat në 3D dhe raporton energjinë, kandidatët, kohën dhe memorien e gjurmuar;
- gjeneron tabela dhe grafikë nga eksperimente me gjatësi dhe përbërje të ndryshme.

## Instalimi dhe nisja

### Kërkesat

- Python **3.11 ose më i ri**, me Tkinter të instaluar.
- Matplotlib, i specifikuar në `requirements.txt`.
- Një ekran grafik për dritaren 3D.

Matplotlib është varësia e vetme e drejtpërdrejtë; ai instalon edhe varësitë e veta, përfshirë NumPy. Algoritmet dhe eksportimi përdorin bibliotekën standarde të Python-it. GUI-ja, grafikët dhe testet e tyre kërkojnë Matplotlib. Nuk përdoren biblioteka protein-folding, modele të trajnuara ose API të jashtme.

### Windows dhe VS Code

Hape dosjen e projektit në VS Code, zgjidh **Terminal → New Terminal** dhe ekzekuto:

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Tri komandat e para nevojiten gjatë përgatitjes. Herëve të tjera, nga terminali në dosjen e projektit, mjafton:

```powershell
.\.venv\Scripts\python.exe main.py
```

Nëse je duke e marrë projektin për herë të parë me Git:

```powershell
git clone https://github.com/ArbnorDragaj/ArbnorDragaj-AI-Based-Protein-Structure-Prediction-and-Optimization.git
cd ArbnorDragaj-AI-Based-Protein-Structure-Prediction-and-Optimization
```

Pastaj ndiq komandat e përgatitjes më sipër.

### Linux

Me Python 3.11+, Tkinter dhe mbështetjen `venv` të instaluara:

```bash
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

Nëse mungon Tkinter, instalojeni nga paketat e sistemit për shpërndarjen tuaj Linux. Kontrollo instalimin me `python3 -m tkinter`. Ekzekutimi është provuar në Windows; udhëzimet për Linux nuk janë provuar në këtë mjedis.

## Përdorimi i aplikacionit

1. Shkruaj sekuencën, për shembull `ACDEFGHIKLMNPQRSTVWY`. Shkronjat e vogla pranohen dhe kthehen në të mëdha.
2. Gjatësia përditësohet automatikisht. Mund të ndryshosh peshën e kontakteve H–H, kufirin kohor, tentativat dhe gjerësinë Beam; këto vlera duhet të jenë pozitive.
3. Shtyp **Ekzekuto dhe krahaso**. Programi ekzekuton të dy algoritmet njëri pas tjetrit dhe shfaq përmbledhjen poshtë figurës.
   **Ndalo** kërkon ndalim të kontrolluar. Ruhen rezultatet valide të gjetura; nëse një algoritëm nuk ka filluar, ai kthen zinxhirin fillestar. Rezultatet shënohen si të pjesshme dhe matjet e memories të ndërprera ruhen si `null`, jo si zero. Mbyllja e dritares pret ndalimin e punës në sfond.
4. Te **Shfaq strukturën**, zgjidh Simulated Annealing ose Beam Search për të parë rezultatin përkatës.
5. Tërhiq figurën me butonin e majtë të mausit për ta rrotulluar. Përdor rrotën e mausit mbi figurë për të ndryshuar zmadhimin. **Rivendos pamjen** kthen këndin dhe zmadhimin fillestar.

Zmadhimi ndryshon vetëm kamerën; koordinatat, lidhjet dhe energjia e proteinës mbeten të njëjta. Boshtet X, Y, Z dhe rrjeta koordinative janë të dukshme. Rrota e mausit lejon zmadhim nga 0.6 deri në 1.8 herë kundrejt pamjes fillestare.

Butoni **Grafikët e eksperimenteve** hap një dritare ku mund të zgjedhësh energjinë, kohën, memorien Python, kandidatët ose konvergjencën. Grafikët lexohen nga skedarët PNG në `rezultate/`; janë rezultate të eksperimenteve të ruajtura, jo të simulimit aktual. Për seri të re përdor `python -m eksperimente.eksperimente --dalja rezultate_te_reja`. GUI-ja lexon serinë e vendosur te `rezultate/`. Me `python -m eksperimente.eksperimente --vetem-grafiket` rivizaton grafikët nga të dhënat e ruajtura pa përsëritur matjet. Nëse mungojnë të gjithë grafikët, aplikacioni shfaq udhëzimin për krijimin e tyre.

Zgjedhësi ndryshon strukturën e shfaqur; nuk e nis algoritmin veçmas. Grafiku paraqet rezultatin përfundimtar, jo çdo lëvizje gjatë kërkimit.

| Fusha | Vlera fillestare | Kuptimi |
|---|---:|---|
| Sekuenca | `AVILMFWYACDE` | Renditja e aminoacideve; gjatësia fillestare është 12 |
| Pesha H–H | 1 | Sa peshon secili kontakt H–H në energji |
| Koha për algoritëm | 2 s | Kufiri praktik kohor për secilin algoritëm |
| Tentativat maksimale | 3000 | Numri maksimal i kandidatëve të gjeneruar |
| Gjerësia Beam | 30 | Numri maksimal i prefikseve të mbajtura në çdo nivel |

Pikat portokalli paraqesin kategorinë **H**, ndërsa pikat blu kategorinë **P**. Katrori shënon fillimin dhe rombi fundin e zinxhirit. Numrat paraqesin renditjen kur sekuenca ka deri në 25 aminoacide.

Për një provë tjetër, përdor sekuencën `ACDEFGHIKLMNPQRSTVWY`, kohën `3`, tentativat `5000` dhe gjerësinë Beam `25`. Në një ekzekutim të mëparshëm u morën energjitë **−6** për SA dhe **−7** për Beam. Koha dhe, kur kufiri kohor ndërpret kërkimin, rezultati mund të ndryshojnë.

## Modeli dhe energjia

Proteina paraqitet si një listë e renditur koordinatash të plota `(x, y, z)` në rrjetë kubike. Çdo aminoacid ka një pozicion, asnjë çift nuk mbivendoset dhe dy aminoacide radhazi kanë distancë Manhattan 1. Koordinatat negative lejohen.

Sekuenca origjinale ruhet dhe përdoret një ndarje e thjeshtuar:

- **H – hidrofobike:** A, V, I, L, M, F, W, Y, C.
- **P – polare:** aminoacidet e tjera të lejuara.

Shkronja **H** në sekuencën origjinale është histidinë dhe në këtë ndarje i përket kategorisë P; ajo nuk duhet ngatërruar me etiketën hidrofobike H.

Energjia e një strukture është:

```text
E = − pesha × numri i kontakteve H–H
```

Një kontakt numërohet kur dy aminoacide H janë fqinjë në rrjetë, por **nuk janë radhazi në sekuencë**. Çdo çift numërohet vetëm një herë. Për shembull, katër aminoacide H të vendosura në një katror kanë një kontakt shtesë dhe energji **−1** kur pesha është 1. Objektivi është të minimizohet energjia.

## Algoritmet

### Simulated Annealing

Nis nga një zinxhir i drejtë dhe krijon kandidatë duke rrotulluar bishtin rreth një pike të zinxhirit. Kandidatët e pavlefshëm refuzohen. Përmirësimet pranohen; një përkeqësim mund të pranohet me probabilitet që varet nga temperatura. Temperatura ulet gradualisht dhe ruhet veçmas struktura më e mirë e gjetur.

Kjo qasje bën **përmirësim lokal** dhe pranimi i disa përkeqësimeve mund ta ndihmojë kërkimin të largohet nga një minimum lokal. Në aplikacion përdoret seed 42; gjatë eksperimenteve përdoren seed-e të ndryshme.

### Beam Search

Ndërton zinxhirin hap pas hapi. Aminoacidi i parë vendoset në origjinë dhe lidhja e parë fiksohet në drejtimin +x për të shmangur disa variante simetrike. Në çdo nivel shqyrtohen deri në gjashtë drejtimet e rrjetës, refuzohen pozitat e zëna dhe ruhen maksimumi **B** prefikset më të mira.

Pas çdo niveli të përfunduar, për prefikset e mbajtura provohen drejtimet e rrjetës deri te bishti i parë i drejtë valid. Një plotësim valid mund të përmirësojë zgjidhjen e plotë të ruajtur edhe para fundit të kërkimit. Ky kontroll nuk heq prefikse kur nuk gjen bisht të drejtë. Në mungesë të një zgjidhjeje më të mirë ruhet zinxhiri fillestar valid. Rezultati i marrë përmes plotësimit shënohet si **plotësim rezervë**. Energjia e prefiksit nuk garanton cilësinë e strukturës përfundimtare.

### Krahasimi

SA propozon struktura të plota dhe përdor rastësi; Beam zgjeron prefikse dhe është determinist për të njëjtat hyrje e buxhet të përfunduar. Kandidatët e tyre nuk përfaqësojnë domosdoshmërisht të njëjtën sasi pune. Asnjëri algoritëm nuk garanton optimumin global. Një energji më e ulët, kohë më e shkurtër ose përdorim më i vogël i memories nuk mjafton i vetëm për të shpallur një fitues të përgjithshëm.

## Matjet dhe rezultatet

Paneli anësor ka shirit vertikal lëvizjeje, që kontrollet të arrihen edhe në dritaren minimale.

Për secilin algoritëm, dritarja shfaq energjinë, kohën, memorien e gjurmuar, numrin e kandidatëve të gjeneruar, validë dhe invalidë, vlefshmërinë, kohën dhe tentativën kur u gjet rezultati më i mirë, arsyen e ndalimit dhe përdorimin e rezervës. Nëse struktura fillestare mbetet më e mira, koha dhe tentativa janë zero. Buxheti kufizon propozimet e kërkimit. Vlerësimet shtesë të plotësimit Beam dhe shuma kandidatë + plotësime shfaqen veçmas; koha përfshin edhe plotësimet.

Për Beam shfaqet edhe numri i kandidatëve validë të hequr nga gjerësia Beam:

```text
Pruning (%) = 100 × kandidatët e hequr nga Beam / kandidatët validë
```

Nëse nuk ka kandidatë validë, shfaqet 0%. Për energjinë, një tejkalim numerik refuzohet me mesazh gabimi në vend të kthimit të inf/NaN. Kjo përqindje lidhet me kandidatët **e gjeneruar**, jo me të gjithë hapësirën teorike të strukturave, e cila nuk është numëruar.

Koha kryesore matet me `time.perf_counter()` pa vizatimin dhe pa `tracemalloc`. Memoria matet në një **proces të veçantë**, duke riekzekutuar algoritmin me `tracemalloc`. Ajo është kulmi i alokimeve Python të gjurmuara, jo RSS ose memoria totale e procesit. Në GUI, me kufi kohor të shkurtër, numri i kandidatëve të memories mund të ndryshojë dhe shfaqet veçmas. Seria eksperimentale për dorëzim kontrollon përputhjen e punës.

## Eksperimentet dhe grafikët

Nga dosja e projektit në Windows:

```powershell
.\.venv\Scripts\python.exe -m eksperimente.eksperimente --dalja rezultate_te_reja
```

Në Linux:

```bash
.venv/bin/python -m eksperimente.eksperimente --dalja rezultate_te_reja
```

Seria përdor gjatësi **6, 10, 18, 30, 60 dhe 100** dhe tri familje: hidrofobike, të përziera dhe polare. SA përdor pesë seed-e (1–5); Beam përsëritet pesë herë për matjen e ndryshimit kohor. Gjithsej **180 ekzekutime** me peshë 1, buxhet 3000, afat sigurie 30 sekonda për algoritëm dhe Beam width 20. Rendi SA/Beam alternohet. Memoria riekzekutohet në proces të veçantë për çdo matje, me të njëjtin seed. Seria publikohet vetëm nëse numri i kandidatëve dhe energjia përputhen me ekzekutimin kryesor.

- `rezultatet.csv`: matjet individuale, seed-et, ndalimi, plotësimi rezervë dhe numëruesit.
- `permbledhja.csv`: mesatarja dhe devijimi standard i mostrës për pesë përsëritjet.
- `historite.json`: të 180 historitë dhe koordinatat, të verifikueshme veçmas.
- `konfigurimi.json`: konfigurimi dhe mjedisi i ekzekutimit.
- `referenca_ekzakte.csv`: optimumi dhe hendeku i energjisë për gjatësi 4, 6, 8.
- `beam_width.csv`: 18 prova me B=5,20,60 dhe gjatësi 30,60.

Nëntë grafikët përfshijnë energjinë, kohën, memorien, kandidatët, konvergjencën për të gjitha familjet/gjatësitë, pruning-un lokal, referencën ekzakte, pruning-un global ekzakt dhe ndikimin e Beam width. Vijat e gabimit tregojnë ±1 devijim standard, jo interval besueshmërie. Pas ndalimit, grafiku i konvergjencës mban energjinë finale; nuk simulon punë shtesë. Kandidatët SA dhe Beam nuk janë njësi pune të barasvlershme.

**Pruning global:** `referenca.py` numëron të gjitha strukturat valide me origjinën dhe lidhjen e parë të fiksuar në +x, deri në gjatësi 8. Numërohen strukturat që bien nën prefikset e hequra para nivelit final. Kjo mat strukturat e përjashtuara nga zgjerimi Beam; disa mund të jenë vlerësuar si plotësime rezervë. Nuk ngatërrohet me përqindjen lokale të kandidatëve. Për SA nuk raportohet përqindje globale pruning-u. Kufiri 8 është vetëm për referencën ekzakte, jo për algoritmet kryesore.

**Matjet ekzistuese nuk mbishkruhen.** Për seri të re përdor `python -m eksperimente.eksperimente --dalja rezultate_te_reja`. Seria publikohet vetëm pas verifikimit. Për verifikimin e të dhënave të ruajtura:

```powershell
.\.venv\Scripts\python.exe -m eksperimente.verifiko_rezultatet
```

## Sekuenca nga CSV / FASTA dhe dataset-e lokale

GUI-ja pranon sekuencën manualisht. Butonat e importimit dhe eksportimit dhe implementimi i tyre i papërdorur janë hequr; pamja 3D, zoom-i, krahasimi dhe konvergjenca ruhen. Importi/eksporti nga terminali mbetet i disponueshëm.

Leximi CSV/FASTA dhe eksporti mbeten mjete nga terminali. CSV përdor kolonën `sequence`, `seq` ose `sekuenca`; `id`, `pdb_id` ose `name` japin identifikuesin. FASTA përdor tituj `>` dhe mund të ketë sekuenca në disa rreshta. Inputet jashtë 20 aminoacideve refuzohen pa shkurtim. Gabimet e parserit CSV shfaqen si gabime të kuptueshme; për fusha shumë të gjata rekomandohet FASTA.

Për një seri eksperimentesh nga dataset-i i shkarkuar, përdor:

```powershell
.\.venv\Scripts\python.exe -m eksperimente.dataset dataset.csv --burimi "Emri dhe URL e dataset-it" --dalja rezultate_dataset_01 --numri 10 --seeds 1 2 3
```

Për një emër tjetër kolone përdor `--kolona emri_kolones`. Mund të caktosh `--pesha`, `--buxheti`, `--sekonda` dhe `--beam`. `--numri` zgjedh deri në N sekuencat e para; nuk shkurton aminoacidet. Dosja e daljes duhet të jetë e re. Ruhen CSV-ja e matjeve, JSON për strukturat/historitë, burimi i deklaruar, SHA-256 i skedarit dhe statusi i serisë. Matja e memories është ekzekutim i veçantë me seed-in përkatës. Beam ekzekutohet një herë për sekuencë në këtë mënyrë; kjo seri nuk zëvendëson pesë përsëritjet e protokollit kryesor.

Kjo mund të përdoret me një CSV/FASTA të shkarkuar nga Kaggle ose burime të tjera. Projekti nuk shkarkon automatikisht dataset dhe nuk pretendon se testet sintetike janë të dhëna reale. Përdoruesi zgjedh dataset-in, dokumenton prejardhjen/lejen e përdorimit dhe siguron që kolona përmban sekuencën e duhur. Përdoren vetëm sekuencat; nuk matet saktësia kundrejt strukturave biologjike eksperimentale dhe nuk trajnohet model ML.

Eksportimi JSON/CSV bëhet nga `python -m aplikacioni.krahaso` ose `python -m eksperimente.dataset`. JSON ruan parametrat, strukturat, historitë dhe memorien. Dështimi i matjes ndihmëse të memories raportohet veçmas dhe nuk hedh rezultatet e algoritmeve. **Konvergjenca e rezultatit** në GUI hap historinë e simulimit aktual.

## Testet

Kontrolli i plotë me një komandë, përfshirë testet dhe verifikimin e artefakteve të ruajtura:

```powershell
.\.venv\Scripts\python.exe kontrollo.py
```

Në mjedis pa ekran përdor `kontrollo.py --pa-gui`. Kjo nuk rigjeneron eksperimente ose grafikë. Për krahasim direkt pa dritare dhe pa importe grafike:

```powershell
.\.venv\Scripts\python.exe -m aplikacioni.krahaso ACDEFGHIKLMNPQRSTVWY --dalja prova_terminali --buxheti 3000 --seed 42
```

Dosja e daljes duhet të jetë e re; ruhen JSON me parametrat/rezultatet dhe CSV me koordinatat. Me `--pa-memorie` matja e memories anashkalohet shprehimisht. Rezultatet nga ndalimi manual janë të pjesshme dhe nuk duhen përzier me serinë standarde të benchmark-ut.

Në Windows:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s testet -v
```

Në Linux:

```bash
.venv/bin/python -m unittest discover -s testet -v
```

Testet kontrollojnë inputin, vlefshmërinë, përplasjet, lidhjet e prishura, energjinë e katrorit me katër H, rrotullimet, rastet e shkurtra, rezervën, statistikat dhe riprodhueshmërinë e SA me të njëjtin seed.

## Struktura e projektit

```text
├── NIS_PROJEKTIN.cmd        # Nisja e shpejtë në Windows
├── main.py                 # Nisja e GUI-së: python main.py
├── kontrollo.py            # Kontrolli i plotë: python kontrollo.py
├── aplikacioni/            # GUI, algoritmet, importi/eksporti dhe matja
├── testet/                 # Të gjitha testet automatike
├── eksperimente/           # Eksperimentet, dataset-et dhe referenca ekzakte
├── dokumentacioni/         # Raporti, kërkesat dhe udhëzimi i dorëzimit
├── rezultate/              # Tabelat, historitë dhe grafikët ekzistues
├── shembuj/                # Shembuj CSV dhe FASTA
├── requirements.txt
└── README.md
```

Për të kuptuar kodin, fillo me `aplikacioni/proteina.py`, vazhdo me `aplikacioni/main.py`, pastaj lexo `aplikacioni/matja.py` dhe `eksperimente/eksperimente.py`. Skedari `main.py` në rrënjë shërben vetëm për nisjen e GUI-së. Analiza e kompleksitetit kohor dhe hapësinor është te [raporti](dokumentacioni/RAPORTI.md).

## Kufizimet

- Modeli HP nuk llogarit atomet, tretësin ose forcat reale fizike të proteinës.
- Cilësia varet nga sekuenca, buxheti, temperatura dhe gjerësia Beam; optimumi global nuk garantohet.
- Një kufi kohor mund të tejkalohet pak nga një hap që është duke u kryer.
- Matja me `tracemalloc` nuk përfshin çdo alokim native dhe nuk duhet interpretuar si memorie totale e procesit.
- Ndërfaqja shfaq rezultatet pasi përfundon ose ndalet krahasimi; konvergjenca e rezultatit të fundit hapet nga butoni përkatës. Nuk shfaqet animacion live i lëvizjeve.

## Versioni për dorëzim

Për nisje të shpejtë në Windows përdor `NIS_PROJEKTIN.cmd`. Në nisjen e parë krijohet mjedisi .venv dhe instalohen varësitë; nevojitet Python dhe internet për atë hap. Për instalim manual përdor komandat më sipër.

Memoria e serisë përfundimtare matet me të njëjtin buxhet propozimesh dhe të njëjtin seed; verifikohet që numri i kandidatëve dhe energjia përputhen. Afati 30 s shërben si kufi sigurie. Një propozim SA dhe një zgjerim Beam ende nuk janë njësi të barabarta pune; vlerësimet shtesë Beam ruhen veçmas. Ky protokoll nuk është studim me kohë të barabartë.

Verifikuesi kontrollon çelësat unikë, numëruesit, energjinë e pavarur, statistikat, pruning-un ekzakt, koordinatat/historitë e provave width dhe dekodimin e nëntë PNG-ve. Kontrollet mbeten aktive me `python -O`. SHA-256 i tekstit normalizohet për LF/CRLF/BOM, që shkarkimi/klonimi në Windows ose Linux të mos e bëjë serinë të pavlefshme vetëm nga fundet e rreshtave. Hash-et nuk janë nënshkrim sigurie.

Pas ndryshimit të kodit Python, rigjenero serinë në dosje të re përpara dorëzimit. Manifesti lidh rezultatet me versionin prodhues të kodit. `requirements-lock.txt` regjistron versionet e mjedisit të testuar Python 3.14; për instalim të përgjithshëm përdoret `requirements.txt`.

Shih [kontrollin përfundimtar](dokumentacioni/KONTROLLI_DOREZIMIT.md) për ndryshimet dhe provat reale.

## Referenca akademike

- Lau dhe Dill (1989), [A lattice statistical mechanics model of the conformational and sequence spaces of proteins](https://pubs.acs.org/doi/10.1021/ma00200a030): motivimi i modelit HP. Ndarja konkrete e 20 aminoacideve në këtë projekt është supozim i deklaruar i modelit edukativ.
- Kirkpatrick, Gelatt dhe Vecchi (1983), [Optimization by Simulated Annealing](https://doi.org/10.1126/science.220.4598.671).
- Lowerre (1976), [The HARPY Speech Recognition System, CMU](https://www.csd.cs.cmu.edu/academics/doctoral/degrees-conferred/bruce-lowerre): referencë historike për beam search. Heuristika e prefikseve dhe plotësimi i proteinës janë zgjedhje të këtij implementimi.
