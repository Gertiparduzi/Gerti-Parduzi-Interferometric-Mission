# Faza 8 — kompleksiteti i implementimit real

Shënim teknik për auditim, jo dokumentimi përfundimtar universitar. Analiza i referohet kodit të ruajtur në këtë paketë, jo vetëm emrit teorik të algoritmit.

## Variablat dhe modeli i kostos

| Simboli | Kuptimi |
|---|---|
| N | Numri i satelitëve: 5 ose 40 |
| d, D | d = 6 komponentë për satelit; D = dN variabla të kromozomit |
| M, G | M = 3 epoka; brinja e rrjetës G = 11 ose 21 |
| m | d + 3M = 15 kufizime lineare për satelit në STMGeometry |
| P, e | Popullata dhe numri i elitave; P = 40, e = 1 në GA bazë, e = 2 në STM GA |
| B | Buxheti i përgjithshëm i thirrjeve të objektivit, përfshirë inicializimin dhe restart-et |
| K | Numri real i gjeneratave të nisura, përfshirë gjeneratën e fundit të pjesshme |
| H | Numri i pikave të historikut; H ≤ B |
| C_ESA, S_ESA | Koha dhe memoria e një vlerësimi zyrtar |

Operacionet me float64 dhe një gjenerim scalar PRNG trajtohen me kosto konstante. Përzgjedhja e indeksave përdor NumPy 1.26.4. Për `choice(P, k, replace=False)` me k konstant 2 ose 3, implementimi përdor Floyd me tabelë të vogël hash; nuk ndërton një permutim të të gjithë P elementeve. Përzgjedhja ka kosto të pritur O(k), memorie O(k); k konstant jep O(1). Kjo vlen për parametrat konkretë. Për tournament_size të ndryshueshëm duhen shtuar kostot e tij; nuk pretendojmë O(1) për çdo konfigurim të API-së.

Burimi i kontrolluar: [NumPy v1.26.4, _generator.pyx, dega choice pa zëvendësim](https://github.com/numpy/numpy/blob/v1.26.4/numpy/random/_generator.pyx). Kur madhësia e përzgjedhjes është pjesë e konsiderueshme e një popullate shumë të madhe, biblioteka mund të krijojë vargun O(P). Për hash-e nuk pretendohet kufi determinist O(k) në çdo konfigurim.

## Evaluatori zyrtar

Në `third_party/esa_spoc3/golomb_*.py`, `fitness()` delegon në `fitness_impl()`. Për çdo thirrje:

1. Dekodohen D komponentë dhe ruhen gjendjet N × d: O(D).
2. Formacioni shumëzohet me M matrica d × d: O(MNd²). STM-të janë llogaritur kur importohet moduli, jo gjatë çdo kandidati.
3. Për çdo epokë bëhen shkallëzimi, crop-i strikt dhe kuantizimi: O(N).
4. Krijohet rrjeta 3D G³ dhe nxirren tri projeksione me `np.max`: O(G³), edhe kur shumë satelitë janë larguar.
5. Bëhen tri autokorrelacione 2D dhe numërohet mbështetja. Le të jetë R(G) kostoja e një autokorrelacioni.

Prandaj:

`C_ESA = O(MNd² + M G³ + 3M R(G))`.

Për korrelacion direkt, R(G) = O(G⁴); me FFT, R(G) = O(G² log G). ESA përdor `scipy.signal.correlate(..., method='auto')`; nuk garantohet një metodë e vetme për çdo version ose madhësi. Në mjedisin e matur SciPy 1.14.1 zgjodhi FFT për rrjetat float64 11×11 dhe 21×21; rezultati ruhet në `evidence/phase8/verification/correlation-method.json`.

`S_ESA = O(MNd + Md² + G³ + G²)` për gjendjet në epoka, STM-të, rrjetën dhe korrelacionet. Me d = 6 dhe M = 3 konstantë, kjo thjeshtohet në O(N + G³). Memoria e bibliotekave të ngarkuara është veçmas nga këto struktura.

Dokumentimi primar: [SciPy 1.14.1 correlate](https://docs.scipy.org/doc/scipy-1.14.1/reference/generated/scipy.signal.correlate.html). Zgjedhja direct/FFT verifikohet; formulat asimptotike nxirren nga shuma direkte dhe FFT 2D. Kostoja e importimit/integrimit orbital Taylor varet edhe nga toleranca, orbita dhe horizonti kohor; nuk futet fshehurazi si O(1) brenda çdo vlerësimi.

## Algoritmet: koha shtesë dhe memoria

Në tabelë **nuk** është përfshirë `B × C_ESA`. Ajo i shtohet çdo algoritmi, kur B vlerësimet përfundojnë normalisht. Memorisë së tabelës i shtohet `S_ESA` dhe memoria e bibliotekave.

| Metoda | Koha shtesë, parametrat konkretë | Memoria ndihmëse |
|---|---|---|
| Uniform Random Search | Θ(BD + H) | O(D + H) |
| GA bazë | O(BD + K(PD + P log P) + H) | O(PD + P + H) |
| DE/rand/1/bin bazë | O(BD + KPD + H), pra O(BD + H) | O(PD + P + H) |
| STM random | O(BNmd + H), plus një setup STM | O(Nm + Nd + md + H) |
| STM GA | O(BNmd + K(PD + P log P) + H), plus setup | O(PD + Nm + md + H) |
| STM DE | O(B(Nmd + P) + K(PD + P log P) + H), plus setup | O(PD + Nm + md + P + H) |
| STM local | O(BNmd + H), plus setup | O(Nm + Nd + md + H) |
| SAGE | GA për B_g, local për B−B_g, një setup | Maksimumi i dy fazave, O(PD + Nm + md + H) |

**GA bazë (`src/genetic_algorithm.py`).** Inicializohen min(P,B) individë. Çdo gjeneratë rendit rezultatet O(P log P), rezervon popullatën pasuese O(PD) dhe kopjon elitat. Çdo fëmijë kërkon dy turne me madhësi 2 dhe operacione D-dimensionale për crossover, mutacion, reflektim e validim. Elitat nuk rivlerësohen. Për B ≥ P, K ≤ ceil((B−P)/(P−e)); kur B = P nuk ka gjeneratë. Me e konstant dhe P−e = Θ(P), kufiri bëhet O(B(D + log P) + H). Nëse dikush e vendos e = P−1, ky thjeshtim nuk vlen; formula me K mbetet e saktë.

**DE bazë (`src/differential_evolution.py`).** Gjenerata prindërore mbetet e ngrirë. Kopjohen P×D dhe P vlera; për secilin target merren tre donorë të ndryshëm, ndërtohet mutanti, reflektimi dhe crossover D-dimensional. Nuk ka renditje. K ≤ ceil((B−P)/P) kur B > P. Pranimi i barazimeve nuk shton thirrje objektivi.

**Setup STM (`src/stm_initialization.py`).** C ka m×d elemente. SVD e hollë dhe kontrolli i ortogonalitetit kushtojnë O(md² + d³), memoria O(md + d²). Për N satelitë, `sample`, `repair` dhe konvertimi në kromozom përdorin produkte N×d me d×m ose d×d: O(Nmd + Nd²). Me m ≥ d, shkruajmë O(Nmd). Vargu i përkohshëm N×m është pjesë e memories; nuk ruhet ndonjë matricë D×D. Me d=6, M=3 konstantë, këto operacione janë lineare në N.

**STM GA (`src/advanced_optimization.py`).** Përveç renditjes/kopjimit të popullatës, crossover-i shkëmben satelitë të plotë. Zakonisht lëvizin 1 ose 2 satelitë. Megjithatë çdo propozim konverton dhe kontrollon të gjithë formacionin; kostoja nuk është O(1). Restart-i rivlerëson individët e zëvendësuar përmes të njëjtit buxhet. Me e=2 konstant, K ka të njëjtin kufi të sipërm si GA, sepse restart-et shpenzojnë vlerësime shtesë brenda B.

**STM DE.** `donors = [i for i in range(size) ...]` ndërton realisht një listë O(P) për çdo target. Prandaj kjo pjesë nuk mund të hiqet nga analiza si për DE bazë. Shtohen renditja për pbest, kopjet, përshtatja F/CR O(1) dhe repair/conversion O(Nmd). Me d,M konstantë dhe K=O(B/P), kufiri i thjeshtuar është O(B(D+P)+H). Kjo është një zgjedhje e lexueshme për P=40, jo një implementim optimal për popullata shumë të mëdha.

**Local dhe SAGE (`src/hybrid_optimization.py`).** Çdo hap kopjon formacionin dhe kryen kontrollin e plotë, edhe pse ndryshon pak satelitë. Restart-i kthehet te kandidati global dhe zëvendëson afërsisht N/10 satelitë, me një vlerësim të numëruar. SAGE përdor `B_g=max(1,floor(B*genetic_fraction))`; faza gjenetike dhe ajo lokale ndajnë të njëjtin `EvaluationBudget`. `genetic_fraction=0` do të thotë një inicializim dhe B−1 hapa lokalë. Nuk jepen dy buxhete B. Popullata gjenetike lirohet kur përfundon `_ga_search`; memoria kulmore është maksimumi, jo dy popullata të ruajtura përgjithmonë.

**Buxheti, historiku dhe JSON.** `EvaluationBudget.evaluate()` kontrollon buxhetin para thirrjes dhe e rrit numëruesin para vlerësimit; dështimi numërohet dhe ndërpret kërkimin. Ruhet fituesi global me kopje O(D). Historiku ruan përmirësimet strikte dhe pikën terminale: H≤B, jo B kromozome. `finish()` dhe `to_dict()` kopjojnë O(D+H); JSON-ja ka madhësi O(D+H). Nuk mund të pretendohet memorie O(D) për Random Search nëse H rritet bashkë me B.

## Analiza dhe grafikët janë jashtë optimizimit

`history_average()` integron segmentet e historikut në O(H), pa krijuar një varg me gjatësi B. `convergence_values()` përdor bashkimin U të pikave të ndryshimit: renditja O(U log U), kërkimet O(R U log H_max) dhe matrica O(RU), për R përsëritje të një metode. Moduli i vjetër `history_curve()` zgjeron B pika dhe kushton O(B log H) me kërkim binar, memorie O(B). Leximi i të gjitha rezultateve ruan edhe kromozomet/historikët: O(Σ(D_r+H_r)). Këto kosto të raportimit nuk i ngarkohen fshehurazi një algoritmi.

`observe_formation()` ndërton bashkësi diferencash për diagnostikë. Me q pika të dallueshme në një projeksion, q≤min(N,G²), ka O(q²) çifte dhe deri O(min(q²,(2G−1)²)) diferenca të dallueshme, me insertime hash me kosto të pritur konstante. Kjo **nuk** është funksioni i fitness-it që optimizon projekti.

## Matje empirike të vogla

`src.overhead_study` ekzekuton 8 metoda × N∈{5,40} × 3 seed-e, B=400: 19,200 thirrje të lira të objektivit sintetik `sum(x*x)`, **0 thirrje ESA**. STM-të janë identitete. Çdo përsëritje është proces i ri; koha mat vetëm kërkimin, ndërsa peak RSS përfshin importet dhe setup-in. Tabelat e plota janë te `evidence/phase8/overhead/`.

Në këtë Linux, medianat për B=400 ishin 6.12–59.79 ms për N=5 dhe 7.98–73.83 ms për N=40. RSS kulmor i proceseve ishte rreth 39–41 MiB; dominuar nga importet, nuk mat vetëm popullatën. Ky studim tregon overhead të arsyeshëm, jo shpejtësinë e orbitave, një provë të Big-O-së apo garanci performance për Windows.

Për ESA përdoren kohët historike reale, veçmas nga ky studim. Me P=40,D=240, një popullatë float64 zë 40×240×8 = 76,800 byte; disa kopje mbeten të vogla. Bibliotekat, evaluatori dhe të dhënat e raportimit e rrisin procesin në shumë më tepër. RSS historik ~334 MiB është high-water kumulativ i procesit; nuk është memorie e izoluar për një algoritëm. GPU-ja nuk nevojitet nga ky implementim.
