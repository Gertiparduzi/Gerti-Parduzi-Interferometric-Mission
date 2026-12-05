# Faza 8 — analiza e eksperimenteve të ruajtura

Shënim teknik për krahasimin e metodave. Nuk janë kryer optimizime të reja ESA në fazën 8. Tabelat më poshtë janë nxjerrë nga JSON-et ekzistuese, pas kontrollit të integritetit, historikut dhe çifteve record/flat-vector.

## Dizajni eksperimental

| Studimi | Buxheti për run | Seed-et | Metodat × instancat × përsëritjet | Run-e | Thirrje kërkimi |
|---|---:|---|---|---:|---:|
| previous-baseline | 2,000 | 11,22,33,44,55 | 3 × 3 × 5 | 45 | 90,000 |
| pilot | 1,500 | 11,22 | 8 × 3 × 2 | 48 | 72,000 |
| confirmation | 10,000 | 101,202,303 | 8 × 3 × 3 | 72 | 720,000 |
| extended-intermediate | 50,000 | 404,505,606 | STM local × 1 × 3 | 3 | 150,000 |
| extended-hard | 50,000 | 404,505,606 | STM local × 1 × 3 | 3 | 150,000 |
| Gjithsej, pa i bashkuar statistikat | — | — | — | 171 | 1,182,000 |

Studimi i inicializimit ka veçmas 1,800 thirrje: 3 instanca × 2 metoda × 3 seed-e × 100 mostra. Këto nuk janë run-e optimizimi. 126 run-et e fazës 7 kanë nga një kontroll zyrtar shtesë të regjistruar, jashtë buxhetit të kërkimit. Kontrollet e tjera historike, testet dhe kontrollet e reja të fazës 8 nuk numërohen si kërkim.

`confirmation` është krahasimi kryesor: buxhet i barabartë, të njëjtat seed-e, P=40 dhe i njëjti evaluator. Seed-i i njëjtë nuk nënkupton të njëjtat tërheqje rastësore pas divergjencës së algoritmeve. Pilot-i shërben për zgjedhje/ablacione; nuk është provë e pavarur konfirmuese. Baseline-i i vjetër ruhet veçmas sepse ka buxhet dhe seed-e të tjera.

Të 16 versionet e skedarëve të burimit që figurojnë në fingerprint-et historike u gjetën si blob-e në historinë Git. Pilot-i/confirmation kishin edhe skedarë të papërfshirë ende në commit në momentin e ekzekutimit; fingerprint-et e bytes, jo vetëm etiketa e commit-it, dokumentojnë kodin real. Shih `verification/source-provenance.json`.

## Statistikat

Fitness më negativ është më i mirë. `best=min(f)`, ndërsa `sample_std` është devijimi standard i mostrës me emërues n−1. Nuk llogaritet devijimi standard mbi seed-e të bashkuara nga buxhete të ndryshme. CSV/JSON ruajnë float-et pa rrumbullakimin e tabelave më poshtë.

Përmirësimi i çiftuar është `f_baseline(seed) − f_candidate(seed)`: pozitiv do të thotë përmirësim. Përqindja pjesëton me `abs(f_baseline)` dhe lihet bosh kur baseline është zero. Përqindjet shumë të mëdha pranë zeros nuk janë shumëfishim i notës, shpejtësisë ose mbulimit fizik; përdorim kryesisht diferencën absolute.

`mean_history_fitness` është mesatarja diskrete e fituesit pas çdo vlerësimi 1..B, jo mesatarja e të gjithë kandidatëve. Objektivat retrospektivë janë −1/7, −1.6, −1.3 për tri instancat. `first_target_call` është arritja e parë; kur mungon, run-i është censuruar në B. Mediana e kohës deri te objektivi llogaritet vetëm mbi arritjet dhe jepet bashkë me numrin e run-eve të censuruara. Këto pragje janë për përshkrim pas eksperimentit, jo kritere ndalimi të përdorura gjatë kërkimit.

## Konfirmimi me 10,000 vlerësime

Çdo rresht më poshtë përmbledh pikërisht seed-et 101,202,303. SD=0 mund të nënkuptojë bllokim në të njëjtin plateau të dobët; nuk nënkupton automatikisht metodë të mirë.

### Beginner

| Metoda | Best | Mean | Median | SD e mostrës | Mediana e kohës (s) |
|---|---:|---:|---:|---:|---:|
| random-search | -0.006802721 | -0.006802721 | -0.006802721 | 0.000000 | 6.842 |
| ga | -0.047619048 | -0.024943311 | -0.020408163 | 0.020783 | 7.959 |
| de | -0.006802721 | -0.006802721 | -0.006802721 | 0.000000 | 7.526 |
| stm-random | -0.142857143 | -0.142857143 | -0.142857143 | 0.000000 | 7.723 |
| stm-ga | -0.142857143 | -0.142857143 | -0.142857143 | 0.000000 | 9.220 |
| stm-de | -0.142857143 | -0.142857143 | -0.142857143 | 0.000000 | 8.378 |
| sage | -0.142857143 | -0.142857143 | -0.142857143 | 0.000000 | 8.658 |
| stm-local | -0.142857143 | -0.142857143 | -0.142857143 | 0.000000 | 9.128 |

### Intermediate

| Metoda | Best | Mean | Median | SD e mostrës | Mediana e kohës (s) |
|---|---:|---:|---:|---:|---:|
| random-search | -0.005353956 | -0.005353956 | -0.005353956 | 0.000000 | 11.717 |
| ga | -0.300416419 | -0.245687091 | -0.274241523 | 0.073304 | 12.830 |
| de | -0.005353956 | -0.005353956 | -0.005353956 | 0.000000 | 12.236 |
| stm-random | -1.289113623 | -1.276026175 | -1.273646639 | 0.012075 | 13.673 |
| stm-ga | -1.676977989 | -1.671029149 | -1.676977989 | 0.010304 | 15.225 |
| stm-de | -1.611540750 | -1.596073766 | -1.593694230 | 0.014425 | 14.632 |
| sage | -1.720999405 | -1.685702955 | -1.682926829 | 0.033994 | 14.723 |
| stm-local | -1.716240333 | -1.686892723 | -1.693634741 | 0.033236 | 14.756 |

### Hard

| Metoda | Best | Mean | Median | SD e mostrës | Mediana e kohës (s) |
|---|---:|---:|---:|---:|---:|
| random-search | -0.001784652 | -0.001784652 | -0.001784652 | 0.000000 | 11.842 |
| ga | -0.012492564 | -0.012492564 | -0.012492564 | 0.000000 | 13.252 |
| de | -0.001784652 | -0.001784652 | -0.001784652 | 0.000000 | 12.400 |
| stm-random | -1.057108864 | -1.046004362 | -1.042831648 | 0.009907 | 13.311 |
| stm-ga | -1.325996431 | -1.317271465 | -1.317668055 | 0.008930 | 14.973 |
| stm-de | -1.271267103 | -1.265318263 | -1.268887567 | 0.008328 | 13.960 |
| sage | -1.359309935 | -1.337894111 | -1.347412255 | 0.027442 | 14.524 |
| stm-local | -1.372397383 | -1.344636129 | -1.352171327 | 0.032197 | 14.584 |

Kohët janë wall-time historik në Linux. Metodat STM përfshijnë setup-in e gjeometrisë; të gjitha përjashtojnë inicializimin/importin ESA dhe verifikimin pas kërkimit. Ekzekutimet nuk ishin një studim i randomizuar i rendit të timing-ut: dallime të vogla në kohë nuk janë prova se një metodë është më e shpejtë në përgjithësi ose në Windows.

STM local ka medianën më të mirë në Intermediate dhe Hard, por diferenca nga SAGE është e vogël krahasuar me luhatjen prej tri seed-esh. SAGE ka kandidatin më të mirë të konfirmimit për Intermediate. STM GA ka luhatje më të vogël në këto prova, por medianë më të dobët. Nuk shpallet fitues statistikisht domethënës mes këtyre metodave nga n=3.

Për STM local ndaj GA bazë, mediana e **diferencave të çiftuara** është 0.122448980 (Beginner), 1.393218322 (Intermediate), 1.339678763 (Hard). Diferenca e medianave nuk është në përgjithësi e njëjtë me medianën e diferencave; CSV-ja përdor çiftet reale sipas seed-it.

## Çfarë izolon inicializimi STM

Në 300 mostra për secilën metodë/instancë, uniform dha fitness negativ në 0/300, 4/300, 0/300; STM dha 300/300 për të tria. STM ruajti të gjithë satelitët në të tria epokat në çdo mostër. Këto janë frekuenca empirike, jo pohim se probabiliteti uniform është matematikisht zero.

Krahasimi `random-search` kundrejt `stm-random` në confirmation izolon ndryshimin e shpërndarjes së kampionimit, pasi të dy bëjnë kërkim të pavarur pa evolucion. GA dhe DE të avancuara ndryshojnë edhe operatorët, repair-in dhe restart-et; përmirësimi i tyre i plotë nuk mund t'i atribuohet vetëm inicializimit.

STM përdor C që bashkon kufijtë e gjendjes me hartat e pozicioneve në tri epoka. SVD jep W=V S⁻¹ dhe C W me kolona ortonormale. Kampionimi radial me margin 0.995 shmang gjendjet që largohen nga kubi i vëzhgimit. Ky është kufizim heuristik në një nënbashkësi të hapësirës zyrtare. Drejtim normal i normalizuar + rreze radiale nuk prodhon shpërndarje uniforme në politop; kjo nuk pretendohet.

## Pilot-i dhe zgjatjet

`pilot-ablations.csv` mban çiftet me B=1,500 dhe seed-et 11,22. Satellite crossover del më mirë se convex blend në Intermediate/Hard; përshtatja F/CR nuk jep përfitim të qëndrueshëm kundrejt DE me parametra fiks. Përzierja 80% STM/20% uniform nuk jep avantazh të qartë. Dy seed-e mjaftojnë për eksplorim, jo për pretendim universal.

Zgjatjet 50,000 përdorin seed-e të reja. Për t'i krahasuar drejt me 10,000, kemi nxjerrë prefiksin **nga i njëjti historik 50,000**, pa e krahasuar si të barasvlershëm me seed-et e confirmation. STM local ka genetic_fraction=0 dhe operatorë që nuk ndryshojnë sipas buxhetit të mbetur; pra prefiksi është vazhdimi i të njëjtës trajektore.

| Instanca | Seed | Fitness pas 10,000 | Fitness pas 50,000 | Përmirësimi absolut |
|---|---:|---:|---:|---:|
| intermediate | 404 | -1.685306365 | -1.685306365 | 0.000000000 |
| intermediate | 505 | -1.638905413 | -1.710291493 | 0.071386080 |
| intermediate | 606 | -1.674598453 | -1.723378941 | 0.048780488 |
| hard | 404 | -1.353361095 | -1.353361095 | 0.000000000 |
| hard | 505 | -1.356930399 | -1.372397383 | 0.015466984 |
| hard | 606 | -1.330755503 | -1.330755503 | 0.000000000 |

Nga 40,000 thirrjet shtesë për run, 2/3 trajektore të Intermediate dhe 1/3 të Hard përmirësohen. Kjo është evidencë për këto gjashtë trajektore të përzgjedhura, jo pritje statistikore e përgjithshme.

Best-i Hard i confirmation është −1.3723973825104103, kurse kandidati i ruajtur është −1.3723973825104105. Diferenca 2.22×10⁻¹⁶ është rrumbullakim; të dy kanë minimumin e njëjtë 2307 qeliza mbështetjeje totale me emërues 1681. Vlerat ESA ruhen pa ndryshim, ndërsa krahasimet përshkruese trajtojnë |delta|≤10⁻¹² si barazim. Kjo tolerancë nuk ndryshon as evaluatorin, as përzgjedhjen historike të fituesit.

## Kufiri i provuar për Beginner

Me N=5 pika, një projeksion ka maksimumi N(N−1)+1=21 diferenca të dallueshme duke përfshirë zeron. Rrjeta e autokorrelacionit ka (2×11−1)²=441 qeliza. Shuma e tri projeksioneve është ≤63/441=1/7 në çdo epokë. Prandaj objektivi zyrtar −min(shumave) është ≥−1/7. Kandidati i ruajtur ka [21,21,21] në secilën prej tri epokave dhe e arrin këtë kufi. Ky është optimum global për objektivin diskret Beginner të këtij evaluatori. Nuk bëhet pretendim i tillë për Intermediate apo Hard, as për një model fizik tjetër.

## Skedarët e analizës

- `runs.csv/json`: çdo run, seed, buxhet, best_found_at, kohë, target/censorim dhe hash i burimit.
- `summary.csv/json`: statistikat për secilin studim/instancë/metodë, parametrat dhe seed-et.
- `paired-gains.csv/json`: 135 çifte kundrejt tri baseline-ve brenda confirmation.
- `pilot-ablations.csv/json`: 24 çifte brenda pilot-it.
- `initialization.csv/json`: përmbledhja e 1,800 mostrave, pa kërkim të ri.
- `convergence-checkpoints.csv/json`: incumbent-i në buxhete të ndërmjetme të vëzhguara realisht.
- `extended-prefix.csv/json`: 6 krahasime 10k→50k brenda së njëjtës trajektore.
- `provenance.json`: buxhetet, seed-et, versionet, kufizimet dhe integriteti i hyrjeve.

16 grafikët në `plots/` kanë kopje PNG dhe SVG: 3 konvergjenca, 3 shpërndarje seed-esh, 3 diferenca kundrejt GA, 1 inicializim, 3 projeksione dhe 3 formacione 3D. Bandat janë diapazone të vëzhguara, jo intervale besimi. Shkallët e tri instancave mbahen të veçanta. Grafikët e formacioneve përdorin gjendjet reale të kandidatëve të ruajtur; diagnostika e tyre u krahasua sërish me fitness-in zyrtar.

Analiza rigjenerohet me `python -m src.final_analysis --output results/phase8-analysis --plots`, me **zero** thirrje të reja objektivi. Nuk është marrë kod optimizimi nga projekte të studentëve; të dhënat dhe fingerprint-et janë të këtij projekti. Nuk kemi një koleksion projektesh të tjera për të garantuar mungesën e çdo ngjashmërie; algoritmet standarde dhe referencat ESA mbeten të atribuuara.
