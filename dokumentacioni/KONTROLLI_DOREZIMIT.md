# Kontrolli përfundimtar i dorëzimit

Data e përgatitjes: 6 dhjetor 2026.

## Çfarë u korrigjua

| Problemi i provuar | Zgjidhja | Prova |
|---|---|---|
| Verifikuesi pranonte pruning/width të gabuar dhe PNG të dëmtuar | Validim eksplicit i skemës, kombinimeve unike, energjisë, statistikave, pruning-ut ekzakt dhe dekodim PNG | Gjashtë teste kundërshtuese refuzojnë artefaktet e ndryshuara edhe me hash të përditësuar |
| Dështimi i memories hidhte rezultatet | Matja ndihmëse raporton gabimin veçmas; strukturat ruhen në GUI/CLI/dataset | Teste që injektojnë gabim dhe kontrollojnë rezultatet reale të ruajtura |
| Sekuenca e gjatë tejkalonte komandën Windows | Kërkesa JSON dërgohet përmes stdin | Test me 40000 aminoacide |
| CSV mund të ngrinte gabim të pakapur | csv.Error kthehet në ValueError me shpjegim | Test me fushë mbi kufirin e parserit |
| Memoria dhe rezultati kryesor kishin sasi të ndryshme pune | Seri e riekzekutuar me buxhet 3000 dhe afat sigurie 30 s; kontroll i kandidatëve dhe energjisë | 0 mospërputhje në 180 matje |
| Provat e gjerësisë nuk ruanin strukturat | CSV përmban koordinata, histori, validë/invalidë dhe thellësi | Kontroll i pavarur i 18 strukturave width |
| Mund të përziheshin seri të ndërprera | Dosje pune dhe publikim vetëm pas verifikimit; pa mbishkrim | Gjenerimi i serisë kaloi para zëvendësimit të artefakteve |
| Dokumentacioni përmendte butonat e hequr | GUI pa import/eksport; mjetet mbeten në CLI; udhëzimet u përditësuan | Test i etiketave të GUI-së |
| Teksti LF/CRLF mund të prishte gjurmët pas Git | SHA-256 i tekstit normalizohet për fundet e rreshtave dhe BOM | Test LF/CRLF/BOM dhe verifikim i paketës së nxjerrë |

Nuk janë ndryshuar formula e energjisë, rrotullimet, kriteri i pranimit SA ose vendimet e përzgjedhjes Beam. Thellësia maksimale është metrikë e re diagnostike. Algoritmet janë implementimet e projektit, jo bibliotekë protein-folding.

## Testimi real

- Mjedis i ri lokal .venv, Python 3.14.4 dhe varësitë e requirements.txt. Versionet e sakta ruhen te requirements-lock.txt.
- Kontrolli AST i sintaksës kaloi.
- `python -B kontrollo.py`: **60 teste kaluan**, pa dështim/gabim dhe pa anashkalime; unittest përfundoi në 10.496 s në provën e regjistruar.
- `python -B -O -m unittest -q testet.test_dorezimi.TestVerifikuesit`: gjashtë testet e verifikuesit kaluan edhe me optimizimin -O, ku assert nuk mbron validimin.
- U verifikuan 180 struktura/energji, 36 përmbledhje, 18 referenca ekzakte, 18 prova gjerësie dhe nëntë PNG.
- Testet mbulojnë inputet e pavlefshme, përplasjet, kontaktet, overflow, seed-et, buxhetet, ndalimin, eksportin, importuesit dhe mbylljen e GUI-së.
- Testi i pamjes kontrollon që vija 3D përputhet me koordinatat e algoritmit dhe që zoom-i ndryshon kamerën.
- Dalja e kontrollit real ruhet te [TESTIMI_DOREZIMIT.txt](TESTIMI_DOREZIMIT.txt).

## Eksperimentet e reja

180 matje = 3 familje × 6 gjatësi × 5 përsëritje × 2 algoritme. Gjatësitë janë 6,10,18,30,60,100; seed-et SA 1–5; B=20, w=1, buxheti 3000 propozime dhe afati 30 s si siguri. Memoria riekzekutohet veçmas me të njëjtat parametra. Të gjitha 180 matjet kanë të njëjtin numër kandidatësh dhe të njëjtën energji në ekzekutimin kryesor dhe atë të memories.

Nuk pretendohet që një propozim SA kushton sa një zgjerim Beam. Plotësimet shtesë Beam numërohen veçmas; koha dhe memoria maten realisht. Ky është krahasim me buxhet propozimesh, jo eksperiment me kohë të barabartë.

Rezultatet e n=100:

| Familja | Algoritmi | E më e mirë | E mesatare | Koha mesatare (s) | Peak Python mesatar (KiB) | Plotësime rezervë / 5 |
|---|---|---:|---:|---:|---:|---:|
| hidrofobike | SA | -66 | -60.00 | 0.8181 | 61.5 | 0 |
| hidrofobike | Beam | -30 | -30.00 | 0.2337 | 294.0 | 5 |
| përzier | SA | -27 | -23.40 | 0.7438 | 62.1 | 0 |
| përzier | Beam | -14 | -14.00 | 0.1953 | 312.4 | 5 |
| polare | SA | 0 | 0.00 | 1.0967 | 55.9 | 0 |
| polare | Beam | 0 | 0.00 | 0.1999 | 318.9 | 5 |

Grafikët janë në [rezultate](../rezultate/), tabelat dhe historitë janë evidenca numerike. Pasqyra e plotë metodologjike dhe kompleksiteti janë te [RAPORTI.md](RAPORTI.md).

## Përputhja me detyrën

| Kërkesa kryesore | Gjendja përfundimtare |
|---|---|
| Përfaqësimi i sekuencës | Koordinata të plota 3D, rend i ruajtur |
| Eksplorimi i konfigurimeve | SA dhe Beam |
| Funksioni i energjisë | Kontakte H–H jo radhazi, pa numërim të dyfishtë |
| Dy qasje të ndryshme | SA mbi struktura të plota; Beam konstruktiv mbi prefikse |
| Teknikë e avancuar | Të dyja qasjet lejohen shprehimisht nga detyra |
| Reduktimi i hapësirës | Beam width, përplasjet dhe fiksimi i lidhjes së parë |
| Kompleksiteti | SA O(I·n), memorie O(n+I); Beam kufi i sipërm O(B·n²·log(B+1)), memorie O(B·n+I) |
| Eksperimentet | Gjatësi dhe përbërje të ndryshme, përsëritje dhe statistikë |
| Krahasimi | Energji, kohë, memorie, numërues, konvergjencë dhe referencë ekzakte |

Inputet, outputet, përmirësimi lokal, grafiku 3D dhe arsyetimi për kufizimet janë të dokumentuara. Kufizimet strukturore shtesë dhe hibridi janë opsionale dhe nuk janë shtuar.

## Kufizime që duhen shpjeguar në prezantim

1. Është model edukativ HP; nuk vërtetohet struktura biologjike reale e proteinës.
2. SA dhe Beam nuk garantojnë optimum global për rastet e përgjithshme. Të 18 rastet e zgjedhura të vogla kanë hendek zero nga optimumi ekzakt.
3. Në 45/90 ekzekutime Beam, për gjatësitë 30,60,100, rezultati vjen nga inicializimi/plotësimi heuristik. Struktura është e plotë dhe valide; kjo nuk është përfundim i gjithë zgjerimit deri në thellësinë n. Thellësia raportohet.
4. Peak Python i tracemalloc nuk është RAM/RSS i tërë procesit. Afati kohor kontrollohet ndërmjet hapave dhe nuk është garanci real-time.
5. Kampioni është sintetik, pa pretendim për Kaggle, trajnim ML ose vlerësim biologjik. Përsëritjet Beam matin performancën; nuk janë kërkime të pavarura rastësore.
6. Nuk është bërë provë në çdo version Python ose sistem operativ. Versioni i regjistruar është Windows/Python 3.14.4.

## Nisja dhe dorëzimi

- GUI: `NIS_PROJEKTIN.cmd` ose `python main.py` pas instalimit të varësive.
- Kontrolli: `python kontrollo.py`.
- Matje të reja: `python -m eksperimente.eksperimente --dalja dosje_e_re`.
- ZIP-i përmban kodin, testet, dokumentacionin, shembujt dhe rezultatet; nuk përmban .git, .venv ose cache.

Vlerësimi përfundimtar: projekti plotëson detyrën në fushën e modelit HP të deklaruar dhe është i përshtatshëm për dorëzim akademik me kufizimet e mësipërme. Testet dhe referencat janë evidencë konkrete, jo garanci e mungesës absolute të çdo gabimi ose e një note të caktuar.

## Pastrimi pas heqjes së butonave

U hoqën vetëm metodat `importo()`/`eksporto()` të GUI-së, moduli `aplikacioni/importimi.py` dhe importet/gjendja që përdornin. Pamja, kontrollet e mbetura, vizatimi 3D, zoom-i, algoritmet dhe mjetet e terminalit nuk u ndryshuan. Krahasimi AST konfirmoi që ndërtimi vizual dhe metodat e pamjes/kontrollit mbetën të njëjta.

Testet e vjetra të metodave GUI të hequra u zëvendësuan me kontrolle të gjatësisë automatike, refuzimit të inputit të pavlefshëm dhe ruajtjes së parametrave të ekzekutimit. Testet e eksportit CSV/JSON dhe leximit CSV/FASTA nga terminali ruhen. Seria eksperimentale u riekzekutua që manifesti të përputhet me kodin e pastruar.
