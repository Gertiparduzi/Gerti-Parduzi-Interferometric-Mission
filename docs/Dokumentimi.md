# ESA SpOC-3 – Interferometric Mission

![Logoja e Universitetit të Prishtinës](figures/logo-up.png)

**Universiteti i Prishtinës**  
Fakulteti i Inxhinierisë Elektrike dhe Kompjuterike (FIEK)

**Lënda** Dizajni dhe Analiza e Algoritmeve  
**Profesori** Avni Rexhepi  
**Asistenti** Adrian Ymeri  
**Studenti** Gerti Parduzi  
**Email** gerti.parduzi@student.uni-pr.edu  
**Prishtinë, 2026**

[Repozitori i projektit](https://github.com/Gertiparduzi/Gerti-Parduzi-Interferometric-Mission)

## Përmbajtja

- [Abstrakti](#abstrakti)
- [1. Hyrje](#1-hyrje)
  - [1.1 Pyetjet kërkimore](#11-pyetjet-kërkimore)
  - [1.2 Kontributi dhe kufijtë e problemit](#12-kontributi-dhe-kufijtë-e-problemit)
- [2. Formulimi matematikor](#2-formulimi-matematikor)
  - [2.1 Instancat dhe gjendja fillestare](#21-instancat-dhe-gjendja-fillestare)
  - [2.2 Propagimi në tri epoka](#22-propagimi-në-tri-epoka)
  - [2.3 Nga koordinatat te funksioni objektiv](#23-nga-koordinatat-te-funksioni-objektiv)
- [3. Arkitektura dhe implementimi](#3-arkitektura-dhe-implementimi)
  - [3.1 Rruga e një kandidati](#31-rruga-e-një-kandidati)
  - [3.2 Kontrata e riprodhimit](#32-kontrata-e-riprodhimit)
- [4. Algoritmet bazë](#4-algoritmet-bazë)
  - [4.1 Kërkimi i rastësishëm](#41-kërkimi-i-rastësishëm)
  - [4.2 Algoritmi gjenetik me vlera reale](#42-algoritmi-gjenetik-me-vlera-reale)
  - [4.3 Evolucioni diferencial](#43-evolucioni-diferencial)
- [5. Optimizimi i avancuar](#5-optimizimi-i-avancuar)
  - [5.1 Ndërtimi i rajonit të mbijetesës](#51-ndërtimi-i-rajonit-të-mbijetesës)
  - [5.2 Operatorët që veprojnë mbi satelitë](#52-operatorët-që-veprojnë-mbi-satelitë)
- [6. Kompleksiteti kohor dhe hapësinor](#6-kompleksiteti-kohor-dhe-hapësinor)
  - [6.1 Kostoja e evaluatorit zyrtar](#61-kostoja-e-evaluatorit-zyrtar)
  - [6.2 Prej operatorëve te kufijtë](#62-prej-operatorëve-te-kufijtë)
  - [6.3 Krahasimi i optimizuesve](#63-krahasimi-i-optimizuesve)
- [7. Metodologjia eksperimentale](#7-metodologjia-eksperimentale)
  - [7.1 Projektimi dhe krahasimet e kontrolluara](#71-projektimi-dhe-krahasimet-e-kontrolluara)
  - [7.2 Statistikat dhe shpejtësia e konvergjencës](#72-statistikat-dhe-shpejtësia-e-konvergjencës)
- [8. Rezultatet dhe krahasimet](#8-rezultatet-dhe-krahasimet)
  - [8.1 Fituesit e rivlerësuar](#81-fituesit-e-rivlerësuar)
  - [8.2 Pse optimumi Beginner është i provueshëm](#82-pse-optimumi-beginner-është-i-provueshëm)
  - [8.3 Çfarë ndryshon vetëm inicializimi?](#83-çfarë-ndryshon-vetëm-inicializimi)
  - [8.4 Konfirmimi në Beginner](#84-konfirmimi-në-beginner)
  - [8.5 Konfirmimi në Intermediate](#85-konfirmimi-në-intermediate)
  - [8.6 Konfirmimi në Hard](#86-konfirmimi-në-hard)
  - [8.7 Fitimi i çiftuar, ablacione dhe zgjerimi](#87-fitimi-i-çiftuar-ablacione-dhe-zgjerimi)
- [9. Testimi dhe korrektësia](#9-testimi-dhe-korrektësia)
  - [9.1 Ndërfaqja, integriteti dhe rivlerësimi](#91-ndërfaqja-integriteti-dhe-rivlerësimi)
  - [9.2 Çfarë mbulojnë testet](#92-çfarë-mbulojnë-testet)
- [10. Diskutimi kritik](#10-diskutimi-kritik)
  - [10.1 Çfarë mbështesin krahasimet](#101-çfarë-mbështesin-krahasimet)
  - [10.2 Çfarë mbetet e pasigurt](#102-çfarë-mbetet-e-pasigurt)
- [11. Përfundimet dhe puna e ardhshme](#11-përfundimet-dhe-puna-e-ardhshme)
  - [11.1 Përgjigjet ndaj pyetjeve kërkimore](#111-përgjigjet-ndaj-pyetjeve-kërkimore)
  - [11.2 Eksperimente të ardhshme të dallueshme](#112-eksperimente-të-ardhshme-të-dallueshme)
- [Referencat](#referencat)
- [Shtojcë. Gjurmueshmëria e rezultateve](#shtojcë-gjurmueshmëria-e-rezultateve)

# Abstrakti

Sa mbulim interferometrik mund të garantojnë të njëjtët satelitë në tri momente të ndryshme të orbitës? Projekti optimizon pozicionet dhe shpejtësitë fillestare të një formacioni në sfidën *Interferometric Mission* të Agjencisë Evropiane të Hapësirës (ESA). Çdo zgjidhje vlerësohet nga kodi zyrtar. Rezultatin e përcakton epoka me mbulimin më të dobët. Kjo e bën të pamjaftueshëm një formacion me gjeometri të mirë vetëm në nisje.

U implementuan tri metoda bazë dhe pesë konfigurime për krahasim konfirmues që përdorin matricat e tranzicionit të gjendjes (STM). Transformimi i kufizimeve orbitale në një rajon të lejueshëm mundëson gjenerimin e kandidatëve të shpërndarë që mbijetojnë në të tria epokat. Prej aty, një kërkim lokal lëviz një ose dy satelitë në shkallën e qelizës së rrjetës. Një metodë hibride, SAGE, i paraprin këtij kërkimi me eksplorim gjenetik.

Analiza përfshin 171 ekzekutime dhe 1 182 000 vlerësime gjatë kërkimit. Në 300 inicializime STM për secilën instancë, çdo formacion i ruajti të gjithë satelitët brenda dritares së vëzhgimit. Në Beginner u arrit kufiri teorik $-1/7$. Në Intermediate dhe Hard, kërkimi lokal STM gjeti përkatësisht $-1.7233789411064842$ dhe $-1.3723973825104105$. Krahasimi i kontrolluar me 10 000 thirrje për metodë mbështet vlerën e inicializimit dhe të përmirësimit lokal. Vetëm tri përsëritje për konfigurim kufizojnë përfundimet mbi ndryshueshmërinë ndërmjet ekzekutimeve.

**Fjalë kyçe** Interferometri satelitore, optimizim diskret i induktuar, matricë e tranzicionit të gjendjes, algoritëm gjenetik, evolucion diferencial, kërkim lokal, kompleksitet algoritmik.



# 1. Hyrje

Një çift satelitësh që vëzhgon të njëjtin burim përcakton një vektor ndarjeje (*baseline*). Në modelin e ESA-s, dy çifte me të njëjtën ndarje të projektuar kontribuojnë në të njëjtën qelizë të mbulimit. Prandaj, largësia e madhe mes disa satelitëve nuk mjafton. Duhet larmi e diferencave në tri plane dhe kjo larmi duhet ruajtur përgjatë orbitës. Kjo lidh gjeometrinë e formacionit me problemin kombinator të modeleve Golomb [1].

## 1.1 Pyetjet kërkimore

1. Sa shpesh prodhon një vektor i lejueshëm fillestar një formacion të përdorshëm edhe në dy epokat pasuese?
2. Kur secila metodë mund ta thërrasë evaluatorin po aq herë, çfarë fitimi sjellin njohuria orbitale dhe lëvizjet lokale?
3. A mund të certifikohet një zgjidhje përmes një kufiri matematikor, përtej rivlerësimit numerik?

Njësia e krahasimit është një thirrje e funksionit objektiv. Në çdo thirrje, vektori i vazhdueshëm i vendimeve shndërrohet në bashkësi të fundme qelizash. Ndryshime të vogla mund të japin të njëjtin rezultat, kurse kalimi i një kufiri qelize ose i dritares së vëzhgimit mund ta ndryshojë atë papritur. Kjo motivon algoritme pa derivate dhe hapa të lidhur me rezolucionin e rrjetës [1, 5].

## 1.2 Kontributi dhe kufijtë e problemit

Projekti ndërthur kodimin dhe validimin e kromozomit, ndërfaqen e evaluatorit, operatorët që ruajnë strukturën e satelitit, inicializimin STM dhe eksperimentet e përsëritshme. Burimi i evaluimit është kopja zyrtare ESA [1]. GA dhe DE kanë origjinë në literaturë [3, 4]. Kontributi i projektit qëndron te zgjedhja dhe implementimi i operatorëve për këtë përfaqësim, kontrolli i buxhetit dhe lidhja e rezultateve me kandidatët e ruajtur [2].

Modeli mat një tregues diskret të mbulimit të interferometrit. Ai nuk simulon cilësinë përfundimtare të imazhit, zhurmën e instrumentit, koston e karburantit ose sigurinë e një misioni real. Certifikata e kapitullit 8 ka si objekt pikërisht modelin e fiksuar të ESA-s.



# 2. Formulimi matematikor

## 2.1 Instancat dhe gjendja fillestare

Për secilin nga $N$ satelitët zgjedhim gjendjen relative $s_i=(x_i,y_i,z_i,v_{x,i},v_{y,i},v_{z,i})^\mathsf{T}$. Pozicionet dhe shpejtësitë jepen në koordinatat e normalizuara të evaluatorit. Periudha $T$ raportohet në njësitë kohore të modelit. DRO është orbitë retrograde e largët (*distant retrograde orbit*), ndërsa HALO është familja tjetër e orbitave të referencës e përdorur në sfidë [1].

**Tabela 1. Instancat zyrtare.** $D$ është dimensioni i vendimit dhe $G$ numri i qelizave përgjatë një boshti.

| Instanca | Orbita | $N$ | $D=6N$ | $G$ | Periudha $T$ |
|---|---|---:|---:|---:|---:|
| Beginner | DRO | 5 | 30 | 11 | 2.6905181697222775 |
| Intermediate | DRO | 40 | 240 | 21 | 2.6905181697222775 |
| Hard | HALO | 40 | 240 | 21 | 2.383491010514447 |

**Tabela 2. Renditja dhe kufijtë përfshirës të vendimit.** Për indeksim nga zero, komponenti $j$ i satelitit $i$ gjendet në $jN+i$.

| Blloqet në kromozom | Madhësia | Kufiri për komponent |
|---|---:|---:|
| $x$, pastaj $y$, pastaj $z$ | $3N$ | $[-1,1]$ |
| $v_x$, pastaj $v_y$, pastaj $v_z$ | $3N$ | $[-10,10]$ |

## 2.2 Propagimi në tri epoka

Trajektorja referuese $X(t)$ ndjek fushën dinamike $F$ të problemit rrethor të kufizuar të tre trupave (CR3BP), me parametrin e masës $\mu=0.01215058560962404$. Matrica e tranzicionit $\Phi(t)$ transferon devijimin e vogël fillestar përgjatë kësaj trajektoreje. ESA integron gjendjen dhe ekuacionet variacionale me heyoka [1].

$$
\dot X=F(X),\qquad \dot\Phi=J_F(X)\Phi,\qquad \Phi(0)=I_6 .
$$

Për $t_k=kT$, $k\in\{0,1,2\}$, përdorim $E=[I_3\ \ 0]$, shkallën $\epsilon=10^{-4}$ dhe $a_0=1,\ a_1=a_2=1.23$. Pozicioni i përdorur për prerjen është

$$
r_{ik}=\frac{E\Phi(t_k)(\epsilon s_i)}{\epsilon a_k}=A_k s_i,\qquad A_k=\frac{E\Phi(t_k)}{a_k}.
$$

Faktori 1.23 zbatohet një herë në secilën nga dy epokat pasuese. Një satelit përfshihet në epokën $k$ vetëm kur $\lVert r_{ik}\rVert_\infty<1$. Kështu një vendim në skajin e intervalit mund të jetë ligjor dhe njëkohësisht të humbë një vëzhgim.



## 2.3 Nga koordinatat te funksioni objektiv

Për një koordinatë të mbijetuar $r$, ESA fillimisht shkallëzon, pastaj zhvendos dhe në fund e konverton në numër të plotë duke shkurtuar drejt zeros. Rendi i këtyre veprimeve ka rëndësi pranë kufirit të majtë.

$$
j(r)=\operatorname{trunc}\!\left(\frac{G}{2}r+\left\lfloor\frac G2\right\rfloor\right).
$$

Rezultati shënohet në një rrjetë binare me $G^3$ qeliza. Satelitët që bien në të njëjtën qelizë ndajnë të njëjtin shënim. Maksimumi përgjatë boshtit të tretë jep projeksionin XY. Për XZ dhe YZ hiqen përkatësisht boshtet $y$ dhe $x$. Për planin $p$ dhe epokën $k$, le të jetë $I_{p,k}(u)$ treguesi binar në qelizën $u$, i zgjeruar me zero jashtë rrjetës.

$$
C_{p,k}(h)=\sum_u I_{p,k}(u)\,I_{p,k}(u+h),\qquad
F_{p,k}=\frac{\big|\{h:C_{p,k}(h)>0\}\big|}{(2G-1)^2}.
$$

Zhvendosja $h$ numërohet vetëm një herë në mbështetje, edhe kur shumë çifte e prodhojnë. Autokorrelacioni i plotë ka brinjë $2G-1$. Për të hequr mbetjet nga rrumbullakimi numerik, implementimi zeron vlerat nën $10^{-8}$ përpara numërimit. Rrjeta bosh jep mbulim zero [1].

$$
f(\mathbf{x})=-\min_{k\in\{0,1,2\}}\left(F_{XY,k}+F_{XZ,k}+F_{YZ,k}\right).
$$

Secili faktor është pa njësi dhe i takon intervalit $[0,1]$. Prandaj $-3\le f\le0$ dhe **vlera më negative është më e mirë**. Për shembull, nëse tri shumat do të ishin 0.9, 0.6 dhe 0.8, objektivi do të ishte −0.6. Përmirësimi vetëm i epokës së parë nuk do ta ndryshonte atë. Ky shembull shpjegon formulën dhe nuk paraqet matje eksperimentale.

**Mospërputhja e burimit.** Përshkrimi tekstual në README të sfidës përdor maksimumin. Në tri modulet e fiksuara, funksioni zbaton `-min(fill_factor)`. Ndërfaqja, tabelat dhe interpretimi i këtij raporti ndjekin kodin ekzekutues [1, 2]. Për optimizimin, pllajat e shkaktuara nga kuantizimi dhe epoka kufizuese janë dy pengesa të dallueshme.



# 3. Arkitektura dhe implementimi

## 3.1 Rruga e një kandidati

Konfigurimi cakton instancën, parametrat orbitalë dhe gjurmën SHA-256 të skedarit referues. Optimizuesi propozon një formacion. Përfaqësimi i brendshëm shndërrohet në renditjen zyrtare të blloqeve përpara vlerësimit. Ndërfaqja kontrollon gjatësinë, tipin, vlerat e fundme dhe kufijtë e vendimit, pastaj merr komponentin skalar të fitness-it nga ESA. Asnjë diagnostikë vizuale nuk hyn në vendimin e pranimit të një kandidati.

**Tabela 3. Përgjegjësitë e moduleve të projektit [2].**

| Komponenti | Përgjegjësia dhe artefakti |
|---|---|
| `config/instances.json` | Orbita, përmasat, parametrat dhe burimi i fiksuar për çdo instancë. |
| `src/chromosome.py` | Konvertim ndërmjet rreshtave satelitorë dhe gjashtë blloqeve. Validimi strikt aktivizohet për evaluatorin. |
| `src/evaluator.py` | Ngarkim i referencës, kontroll i parametrave dhe vlerësim sipas instancës. |
| `src/optimization.py` | Hapësira e shkallëzuar, numërimi i thirrjeve, fituesi dhe historiku. |
| `src/stm_initialization.py` | Ndërtim i rajonit të lejueshëm, gjenerim, lëvizje dhe riparim. |
| `src/advanced_optimization.py` dhe `src/hybrid_optimization.py` | Operatorët STM, GA, DE dhe kërkimi hibrid. |
| `src/experiments.py` dhe `src/advanced_experiments.py` | Kombinim i instancave, metodave, buxheteve dhe farave të rastësisë (*seeds*). |
| `src/final_analysis.py` dhe `src/final_verification.py` | Agregim i historikëve, auditim dhe rivlerësim i kandidatëve. |

## 3.2 Kontrata e riprodhimit

Shndërrimi i kromozomit në matricë $N\times6$ është i barasvlershëm me `reshape(6,N).T`. Leximi si $N$ blloqe të njëpasnjëshme prej gjashtë numrash do t’i përziente satelitët. Validimi refuzon, ndër të tjera, vektorët me gjatësi të gabuar, vlerat booleane, NaN dhe pafundësinë. Funksionet e konvertimit lejojnë shembuj sintetikë pa kontroll kufijsh, ndërsa çdo hyrje për ESA i nënshtrohet kontrollit strikt.

Secili ekzekutim ruan seed-in, parametrat, numrin e thirrjeve, kromozomin fitues dhe historikun e përmirësimeve. Historiku mban përmirësimet strikte dhe pikën terminale. Nëse vlerësimi dështon, thirrja mbetet e numëruar dhe ekzekutimi ndërpritet. Kjo shmang një avantazh artificial nga thirrjet e dështuara. Vlerësimet e kontrollit pas kërkimit raportohen veçmas.



# 4. Algoritmet bazë

## 4.1 Kërkimi i rastësishëm

Random Search krijon një pikë të pavarur në çdo thirrje. Për kufijtë vektorialë $\ell,u$, kampioni formohet nga $q_j\sim U[0,1)$ dhe $x_j=\ell_j+(u_j-\ell_j)q_j$. Kjo siguron vlefshmërinë e vendimit. Mbajtja e satelitëve brenda dritares së vëzhgimit varet ende nga dinamika. Kjo metodë jep një pikë krahasimi për çmimin e mungesës së informacionit orbital.

~~~text
Përsërit B herë:
    Gjenero D komponentë uniformë dhe zbato kufijtë përkatës.
    Vlerëso formacionin një herë me ESA.
    Nëse fitness-i është më i vogël, ruaj kandidatin dhe thirrjen.
Kthe fituesin dhe historikun.
~~~

## 4.2 Algoritmi gjenetik me vlera reale

GA shfrytëzon përzgjedhjen dhe rikombinimin [3]. Secili prind zgjidhet me një turne prej dy individësh. Me probabilitet 0.9 zbatohet kryqëzimi. Për secilin satelit merret një peshë $w_i\sim U[-0.25,1.25]$ që ndahet nga gjashtë komponentët e tij. Fëmija interpolon ose ekstrapolon ndërmjet dy gjendjeve prindërore. Një komponent ndryshon me probabilitet $1/D$ duke shtuar zhurmë normale me devijim standard 0.05 në koordinatat njësi. Vlerat jashtë kufijve reflektohen.

$$
c_i=w_i a_i+(1-w_i)b_i,\qquad R(q)=1-\big|1-(q\bmod 2)\big|.
$$

~~~text
Inicializo deri në min(P, B) individë uniformë dhe vlerësoji.
Për çdo gjeneratë me buxhet të mbetur:
    Rendit prindërit dhe kopjo elitën me fitness-in e ruajtur.
    Deri në plotësimin e gjeneratës ose shterimin e buxhetit:
        Zgjidh dy prindër me turne. Kryqëzo dhe reflekto, ose kopjo prindin e parë.
        Muto, reflekto, vlerëso fëmijën dhe përditëso fituesin.
    Kalo në gjeneratën pasuese.
~~~

Me $P=40$ dhe një elitë, një gjeneratë e plotë pas inicializimit kërkon 39 vlerësime të reja. Prindërit e një gjenerate mbeten të fiksuar gjatë ndërtimit të saj. Elitizmi mbron zgjidhjen më të mirë, por përqendrimi rreth prindërve të ngjashëm mund të kufizojë eksplorimin në pllajë.



## 4.3 Evolucioni diferencial

Varianti bazë është DE/rand/1/bin [4]. Për një individ objektiv $q_i$, përzgjidhen tre indekse të ndryshme $a,b,c$, të gjitha të ndryshme nga $i$. Duke përdorur popullatën e ngrirë të gjeneratës ndërtohet mutanti $v$. Kryqëzimi binomial kopjon koordinata nga mutanti me probabilitet $CR$. Një indeks $j^\star$ detyrohet të vijë nga mutanti, edhe nëse maska rastësore do të ishte bosh.

$$
v=q_a+F(q_b-q_c),\qquad F=0.7,\quad CR=0.9 .
$$

~~~text
Vlerëso deri në min(P, B) individë uniformë.
Për çdo gjeneratë të nisur, ruaj një kopje të popullatës.
Për secilin objektiv i, sa kohë që ka buxhet:
    Merr tre donorë të ndryshëm nga popullata prindërore.
    Llogarit dhe reflekto mutantin. Kryqëzo me objektivin.
    Vlerëso provën një herë. Pranoje kur f(provë) ≤ f(objektiv).
    Përmirësimi strikt regjistrohet si fitues global.
Kthe zgjidhjen më të mirë të vëzhguar.
~~~

**Tabela 4. Çfarë mbart një hap i kërkimit bazë.**

| Metoda | Informacioni për kandidatin pasues | Sjellja te kufijtë dhe pllajat |
|---|---|---|
| Random Search | Kampion i ri i pavarur | Brenda kutisë fillestare. Nuk trashëgon një formacion premtues. |
| GA | Dy prindër dhe një peshë për satelit | Reflektim dhe elitizëm. Mutacioni mund të hapë qeliza të reja. |
| DE | Vektor diference ndërmjet donorëve | Reflektim. Barazimet mund ta lëvizin popullatën në një pllajë. |

Për $B<P$ përfundon vetëm pjesa e inicializimit. Për buxhete të tjera, gjenerata e fundit mund të jetë e pjesshme. Kjo ruan barazinë e numrit të thirrjeve edhe kur GA kopjon elitën pa rivlerësim. Vektori më i mirë global ndryshon vetëm kur rezultati përmirësohet rreptësisht. Kështu kandidati i parë ruhet edhe kur më vonë del një kandidat tjetër me po të njëjtin rezultat.

Në instancat e mëdha, forca e zakonshme e DE-së, ndërtimi i hapit nga dallimi mes individëve, kufizohet nga shpërndarja fillestare. Vektorët mund të jenë të largët në hapësirën e vendimeve dhe njëkohësisht pothuaj të padallueshëm sipas fitness-it. Kapitulli 8 e kontrollon këtë shpjegim përmes kampionimit të pavarur dhe rezultateve për secilin seed.



# 5. Optimizimi i avancuar

## 5.1 Ndërtimi i rajonit të mbijetesës

Për një satelit, të gjitha kushtet e vendimit dhe të vëzhgimit mund të shkruhen me një matricë $C$ me 15 rreshta dhe 6 kolona. Rreshtat e parë normalizojnë shpejtësitë me 0.1. Nëntë rreshtat pasues zbatojnë tri harta pozicioni $A_k$ të kapitullit 2. Zgjedhim një margjinë $\eta=0.995$, pak më të vogël se kufiri strikt i dritares.

$$
C=\begin{bmatrix}
\operatorname{diag}(1,1,1,0.1,0.1,0.1)\\ A_0\\ A_1\\ A_2
\end{bmatrix},\qquad \lVert Cs\rVert_\infty\le\eta .
$$

Drejtimet fizike nuk ndikojnë në mënyrë të barabartë te koordinatat e vëzhguara. Zbërthimi i hollë në vlera singulare $C=U\Sigma V^\mathsf{T}$ jep një ndryshim koordinatash. Në implementim nuk formohet inversi i një matrice të ekuacioneve normale [2, 5].

$$
W=V\Sigma^{-1},\qquad Q=CW,\qquad Q^\mathsf{T}Q=I_6,\qquad
s=Wz,\quad z=\Sigma V^\mathsf{T}s.
$$

Në koordinatat e reja, kushti është $\lVert Qz\rVert_\infty\le\eta$. Ndërtimi refuzohet kur numri i kondicionimit kalon $10^{10}$ ose kur gabimi maksimal elementar i ortogonalitetit kalon $10^{-6}$. Vlerat e vëzhguara të kondicionimit janë rreth 166.7 për DRO dhe 127.6 për HALO [2].

Për çdo satelit zgjidhen një drejtim Gaussian $g\sim\mathcal N(0,I_6)$ dhe një numër i pavarur $u\sim U[0,1)$. Kampioni radial është

$$
z=\frac{\eta\,u^{1/6}}{\lVert Qg\rVert_\infty}\,g .
$$

Çdo drejtim shkallëzohet sipas kufirit të vet. Kjo ndërton pika të lejueshme me shtrirje të ndryshme radiale, por nuk garanton shpërndarje uniforme në vëllimin e politopit. Një propozim i dalë jashtë riparohet duke shumëzuar $z$ me $\eta/\max(\eta,\lVert Qz\rVert_\infty)$. Satelitët kampionohen veçmas. Dallueshmëria e qelizave dhe cilësia interferometrike e të gjithë formacionit vazhdojnë të maten nga ESA.



## 5.2 Operatorët që veprojnë mbi satelitë

Lëvizja lokale zgjedh një drejtim njësi $v$ dhe gjen intervalin e skalarit $\tau$ që përmbush $|Q(z+\tau v)|\le\eta$ në çdo rresht. Nëse $Q_{\mathrm{obs}}$ përmban nëntë rreshtat e vëzhgimit, gjatësia e hapit kufizohet edhe nga madhësia e synuar $c$ në qeliza. Pastaj hapi merret uniformisht në prerjen e intervaleve.

$$
|\tau|\le\frac{c\,(2/G)}{\max(\lVert Q_{\mathrm{obs}}v\rVert_\infty,10^{-14})}.
$$

**Tabela 5. Variantet e vlerësuara dhe mënyra e eksplorimit [2].**

| Metoda | Operatorët dhe parametrat kryesorë |
|---|---|
| STM random / mixed | Kampionim i pavarur. Në variantin e përzier të pilotit, secili formacion zgjedh STM me probabilitet 0.8 dhe inicializim uniform me 0.2. |
| STM GA | Turne prej dy, dy elita, kryqëzim me probabilitet 0.9. Maska shkëmben satelitë të plotë. Varianti pilot *blend* përdor kombinime konvekse për satelit. |
| Mutacioni i STM GA | Një satelit, ose dy me probabilitet 0.25. Për secilin, rikampionim me 0.15 ose lëvizje me rreze 2–4 qeliza sipas stagnimit. Pas 20 gjeneratash pa përmirësim rigjenerohet gjysma e renditur e fundit. |
| STM DE | Skema *current-to-pbest/1*. Zgjedh rastësisht një nga 20% më të mirët (së paku dy). Riparon mutantin dhe kryqëzon satelitë të plotë, me të paktën një satelit të detyruar. |
| STM local | Nis nga një formacion STM. Në një hap prek dy satelitë me probabilitet 0.08, përndryshe një. Secilin e rikampionon me 0.15 ose e lëviz me shkallë të zgjedhur nga 0.5, 1, 2, 4 qeliza. |
| SAGE | *STM-Aware Genetic Exploration*. Përdor STM GA për pjesën e parë dhe vazhdon me kërkimin lokal nga fituesi gjenetik. |

Në STM DE, mutanti ka formën $z_i+F(z_p-z_i)+F(z_a-z_b)$. Dy donorët janë të ndryshëm dhe përjashtojnë objektivin dhe individin $p$ të zgjedhur. Varianti adaptiv fillon me $F=0.5$, $CR=0.6$. Secili parametër, në mënyrë të pavarur, rikampionohet me probabilitet 0.1 përkatësisht në $[0.2,0.9]$ dhe $[0.1,0.9]$. Parametrat trashëgohen vetëm nga prova e pranuar. Pas 20 gjeneratash stagnimi rigjenerohet çereku më i dobët.

SAGE ndan një buxhet të vetëm. Faza e parë merr $B_g=\max(1,\lfloor0.2B\rfloor)$ thirrje. Kërkimi lokal pranon edhe barazime, duke lejuar lëvizjen në pllajë. Pas 600 hapash pa përmirësim të rekordit, kthehet te fituesi dhe rikampionon $\max(1,\lfloor N/10\rfloor)$ satelitë. Kandidati i diversifikuar kushton një thirrje dhe mund të jetë më i dobët. Rekordi i ruajtur mbrohet veçmas.



# 6. Kompleksiteti kohor dhe hapësinor

## 6.1 Kostoja e evaluatorit zyrtar

Le të jenë $d=6$, $D=Nd$, $M=3$ epoka, $m=d+3M$ rreshta kufizues, $G$ brinja e rrjetës, $P$ popullata, $B$ buxheti, $K$ numri i gjeneratave të nisura dhe $H\le B$ numri i pikave të historikut. Llogaritjet skalare dhe gjenerimi i një numri të rastit trajtohen me kosto konstante. Analiza është e implementimit me aritmetikë float64 [2, 6].

Për çdo kandidat, propagimi me $M$ matrica të përmasës $d\times d$ kushton $O(MNd^2)$. Në secilën epokë inicializohet dhe projektohet rrjeta kubike, edhe kur mbijetojnë pak satelitë. Kjo shton $O(MG^3)$. Le të jetë $R(G)$ koha për një autokorrelacion 2D. Kërkohen tre të tillë për epokë.

$$
C_{\mathrm{ESA}}=O\!\left(MNd^2+MG^3+3M R(G)\right).
$$

Për metodën direkte ka $O(G^2)$ zhvendosje dhe deri në $O(G^2)$ terma për zhvendosje. Kështu $R(G)=O(G^4)$. Për transformim të shpejtë Fourier, $R(G)=O(G^2\log G)$. Në mjedisin e matur, SciPy 1.14.1 zgjodhi FFT për rrjetat 11 dhe 21. Thirrja përdor zgjedhjen automatike të SciPy [7]. Integrimi i orbitës dhe llogaritja e STM-ve bëhen gjatë inicializimit të modulit dhe varen nga orbita, toleranca dhe horizonti.

$$
S_{\mathrm{ESA}}=O\!\left(MNd+Md^2+G^3+G^2\right).
$$

Termat përfaqësojnë gjendjet në epoka, STM-të, rrjetën dhe autokorrelacionin. Me $d,M$ fiks, kjo jep $O(N+G^3)$. Për $B$ thirrje të përfunduara, kohës së optimizuesit i shtohen $B\,C_{\mathrm{ESA}}$ dhe, në kulm, memories i shtohet $S_{\mathrm{ESA}}$. Kjo ndarje shpjegon pse dy algoritme me të njëjtin buxhet mund të kenë kohë muri të ndryshme.

## 6.2 Prej operatorëve te kufijtë

Random Search krijon dhe shkallëzon $D$ numra në çdo hap. GA rendit $P$ rezultate, kopjon popullatën dhe përpunon $D$ koordinata për fëmijë. Për $B\ge P$ dhe $e$ elita, kemi $K\le\lceil(B-P)/(P-e)\rceil$. Te DE bazë mungon renditja. Kopja e gjeneratës shpërndahet mbi deri në $P$ objektiva. Me numër konstant donorësh dhe parametrat e NumPy të përdorur, përzgjedhja bazë ka kosto të pritur konstante për objektiv [2].



## 6.3 Krahasimi i optimizuesve

Për STM, SVD-ja fillestare kërkon $O(md^2+d^3)$ kohë dhe $O(md+d^2)$ memorie. Për një formacion, produktet me $N$ rreshta kushtojnë $O(Nmd+Nd^2)=O(Nmd)$ pasi $m\ge d$. Edhe kur lëviz vetëm një satelit, konvertimi dhe kontrolli përpunojnë formacionin e plotë. Asnjë hap nuk kërkon ndërtimin e një matrice të dendur $D\times D$ [2].

**Tabela 6. Kufijtë shtesë të optimizuesit.** $L=PD+P\log P$ përmbledh kopjimin dhe renditjen në një gjeneratë. Për metodat STM shtohet ndërtimi fillestar i gjeometrisë.

| Metoda | Koha shtesë | Memoria ndihmëse |
|---|---|---|
| Random Search | $\Theta(BD+H)$ | $O(D+H)$ |
| GA bazë | $O(BD+KL+H)$ | $O(PD+P+H)$ |
| DE bazë | $O(BD+KPD+H)=O(BD+H)$ | $O(PD+P+H)$ |
| STM random / local | $O(BNmd+H)$ | $O(Nm+Nd+md+H)$ |
| STM GA | $O(BNmd+KL+H)$ | $O(PD+Nm+md+H)$ |
| STM DE | $O(B(Nmd+P)+KL+H)$ | $O(PD+Nm+md+P+H)$ |
| SAGE | Shuma e STM GA për $B_g$ dhe local për $B-B_g$ | $O(PD+Nm+md+H)$ |

Lista e donorëve të STM DE ndërtohet duke përshkuar $P$ indekse për çdo objektiv. Ky është burimi konkret i termit $BP$. Dy fazat e SAGE ekzekutohen njëra pas tjetrës, ndaj kulmi i memories përcaktohet nga më e madhja. Historiku ruan deri në $H$ çifte thirrje–fitness dhe një kopje të fituesit. Për këtë arsye Random Search ka edhe një term memorieje që mund të rritet me buxhetin.

Një popullatë me 40 individë dhe 240 komponentë float64 zë 76 800 bajte për vlerat e saj. Ky numër nuk përfshin popullatën e ardhshme, bibliotekat dhe evaluatorin. Në një studim plotësues u përdorën 48 ekzekutime me objektivin sintetik $\sum_j x_j^2$, STM identitare dhe 400 thirrje secili. Intervalet e medianave të kohës për metodat ishin 6.12–59.79 ms për $N=5$ dhe 7.98–73.83 ms për $N=40$. Këto janë matje Linux të punës së optimizuesit. Memoria kulmore e procesit, rreth 39–41 MiB, përfshin importet. Matjet nuk përcaktojnë kohën e evaluatorit orbital dhe nuk provojnë një kufi asimptotik.



# 7. Metodologjia eksperimentale

## 7.1 Projektimi dhe krahasimet e kontrolluara

**Tabela 7. Ekzekutimet e optimizimit.** Popullata standarde është 40 aty ku zbatohet. Faza e inicializimit, diversifikimi dhe rifillimet konsumojnë të njëjtin buxhet.

| Grupi | Seed-et | Buxheti | Ekzekutime | Thirrje |
|---|---|---:|---:|---:|
| Baza historike, 3 metoda × 3 instanca | 11, 22, 33, 44, 55 | 2 000 | 45 | 90 000 |
| Pilot, 8 variante × 3 instanca | 11, 22 | 1 500 | 48 | 72 000 |
| Konfirmim, 8 metoda × 3 instanca | 101, 202, 303 | 10 000 | 72 | 720 000 |
| Zgjerim, STM local × 2 instanca | 404, 505, 606 | 50 000 | 6 | 300 000 |
| **Gjithsej** | | | **171** | **1 182 000** |

Piloti krahason zgjedhje operatorësh. Krahasimi kryesor përdor tri metoda bazë dhe pesë të informuara me të njëjtët seed-e, instancë dhe buxhet. Ky çiftim standardizon eksperimentin, megjithëse algoritmet konsumojnë numra të rastit në rende të ndryshme. Zgjerimi shqyrton sjelljen e STM local në një buxhet tjetër. Studimi i inicializimit përdor veçmas $3\times2\times3\times100=1\,800$ formacione, me seed-et 901, 902, 903. Ai nuk përfshihet te 171 ekzekutimet.

## 7.2 Statistikat dhe shpejtësia e konvergjencës

Le të jetë $y_i$ fitness-i më i mirë i ruajtur në fund të ekzekutimit $i$. Për secilin grup raportohen minimumi, mesatarja, mediana dhe devijimi standard kampionor. Diferenca e çiftuar $\Delta_i=y_{i,\mathrm{GA}}-y_{i,\mathrm{metodë}}$ është pozitive kur metoda e krahasuar jep rezultat më të mirë.

$$
\bar y=\frac1n\sum_{i=1}^{n}y_i,\qquad
s_y=\sqrt{\frac1{n-1}\sum_{i=1}^{n}(y_i-\bar y)^2}.
$$

Numri i vlerësimeve deri në një prag është një tregues i përdorur në krahasimin e optimizuesve pa derivate [8]. Për konvergjencën përdoret minimumi kumulativ pas çdo numri thirrjesh. Kurba qëndron konstante mes përmirësimeve të regjistruara. Pragjet përshkruese të zgjedhura pas eksperimenteve janë $-1/7$, $-1.6$ dhe $-1.3$. Kur pragu nuk arrihet, ekzekutimi censurohet te buxheti. Mediana e kohës së arritjes llogaritet vetëm mbi arritjet. Nuk përdoret për të deklaruar sukses për të gjitha përsëritjet. Me tri vëzhgime, diapazoni dhe secila pikë sipas seed-it kanë peshë më të madhe interpretuese sesa një renditje me shumë shifra dhjetore.




# 8. Rezultatet dhe krahasimet

## 8.1 Fituesit e rivlerësuar

**Tabela 8. Kandidatët e ruajtur.** Kolona e fundit tregon thirrjen në të cilën u regjistrua për herë të parë fituesi brenda atij ekzekutimi [2].

| Instanca | Fitness ESA | Metoda dhe seria | Seed | Buxheti | Thirrja |
|---|---:|---|---:|---:|---:|
| Beginner | −0.14285714285714285 | SAGE, pilot | 22 | 1 500 | 1 |
| Intermediate | −1.7233789411064842 | STM local, zgjerim | 606 | 50 000 | 12 968 |
| Hard | −1.3723973825104105 | STM local, zgjerim | 505 | 50 000 | 30 754 |

Fituesi Beginner u gjet në inicializimin e SAGE. Prandaj ky ekzekutim nuk mund t’ia atribuojë rezultatin fazës së tij gjenetike ose lokale. Në dy instancat e mëdha mbijetuan nga 40 satelitë në secilën epokë. Megjithatë, projeksionet kishin mbulime të ndryshme. Në Intermediate shumat e mbështetjeve ishin 2 899, 2 903 dhe 2 897 qeliza. Në Hard ishin 2 325, 2 309 dhe 2 307. Pjesëtimi i shumës më të vogël me $41^2$ jep madhësinë e fitness-it përkatës, me rrumbullakimin e aritmetikës float64.

Formacioni Hard në figurën 1 e bën të dukshëm dallimin ndërmjet mbijetesës dhe mbulimit. Të gjithë satelitët janë brenda dritares, por konfigurimi dhe orientimi relativ ndryshojnë mes epokave. Në epokën e mesme, për shembull, projeksioni XZ mbulon vetëm 283 zhvendosje, ndërsa XY arrin 1 099.

![Figura 1. Formacioni fitues Hard në tri epoka. Boshtet X, Y, Z janë koordinata relative të normalizuara. Kryqi shënon origjinën, ndërsa pikat paraqesin satelitët.](figures/formation-hard.png)

*Figura 1. Formacioni fitues Hard në tri epoka. Boshtet X, Y, Z janë koordinata relative të normalizuara. Kryqi shënon origjinën, ndërsa pikat paraqesin satelitët.*



## 8.2 Pse optimumi Beginner është i provueshëm

Në një projeksion me $q\le N$ qeliza të zëna ka deri në $q(q-1)$ çifte të renditura të qelizave të ndryshme dhe një zhvendosje zero. Çifte të ndryshme mund të japin të njëjtën diferencë. Rrjedhimisht mbështetja përmban maksimumi $q(q-1)+1$ zhvendosje. Për projeksionin bosh mbështetja është zero dhe kufiri mbetet i vlefshëm.

$$
F_{p,k}\le\frac{5(5-1)+1}{(2\cdot11-1)^2}=\frac{21}{441},
\qquad f(\mathbf{x})\ge-\frac{3\cdot21}{441}=-\frac17 .
$$

Titujt e nëntë paneleve të figurës 2 tregojnë nga 21 zhvendosje. Kjo është barazi në secilin kufi, prandaj edhe epoka më e dobët e arrin kufirin. Kandidati është optimal globalisht për instancën Beginner të këtij evaluatori. Figura paraqet qelizat e zëna nga satelitët, ndërsa numri në titull mat mbështetjen e autokorrelacionit.

![Figura 2. Projeksionet e fituesit Beginner. Rreshtat përfaqësojnë epokat dhe kolonat planet XY, XZ, YZ. Boshtet shënojnë indekset e qelizave.](figures/projections-beginner.png)

*Figura 2. Projeksionet e fituesit Beginner. Rreshtat përfaqësojnë epokat dhe kolonat planet XY, XZ, YZ. Boshtet shënojnë indekset e qelizave.*



## 8.3 Çfarë ndryshon vetëm inicializimi?

Figura 3 përdor formacione të pavarura përpara optimizimit. Në Beginner, Intermediate dhe Hard, kampionimi uniform dha përkatësisht 0, 4 dhe 0 formacione me fitness negativ ndër 300 prova për instancë. Metoda radiale STM dha 300 nga 300 në secilën instancë. Të nëntëqind formacionet STM ruajtën çdo satelit në çdo epokë. Katër rezultatet negative uniforme në Intermediate tregojnë se një pjesë e vogël e formacionit mund të japë mbulim edhe kur humbin satelitë të tjerë.

![Figura 3. Frekuenca e formacioneve me fitness negativ sipas inicializimit. Boshti vertikal jep përqindjen dhe etiketat japin numëruesin dhe emëruesin për tre seed-e.](figures/initialization-success.png)

*Figura 3. Frekuenca e formacioneve me fitness negativ sipas inicializimit. Boshti vertikal jep përqindjen dhe etiketat japin numëruesin dhe emëruesin për tre seed-e.*

Krahasimi mes Random Search dhe STM random në Tabelat 9–11 izolon shpërndarjen e kampionimit, me të njëjtin numër vlerësimesh dhe pa përzgjedhje prindërish. Në Intermediate, mediana ndryshon nga −0.005354 në −1.273647. Shtimi i kërkimit lokal mbi inicializimin e informuar e çon medianën në −1.693635. Të dy kontrastet ndriçojnë procese të ndryshme. I pari lidhet me mbijetesën dhe gjeometrinë fillestare, i dyti me përmirësimin e një formacioni që tashmë prodhon sinjal.

## 8.4 Konfirmimi në Beginner

**Tabela 9. Beginner, 10 000 thirrje, seed-et 101, 202 dhe 303.** Rezultati për një seed është rekordi final. Në tabelat 9–11 vlerat pa njësi jepen me gjashtë shifra pas presjes dhe $s$ është devijimi standard kampionor.

| Metoda | Minimumi | Mesatarja | Mediana | $s$ |
|---|---:|---:|---:|---:|
| Random Search | −0.006803 | −0.006803 | −0.006803 | 0.000000 |
| GA | −0.047619 | −0.024943 | −0.020408 | 0.020783 |
| DE | −0.006803 | −0.006803 | −0.006803 | 0.000000 |
| STM random | −0.142857 | −0.142857 | −0.142857 | 0.000000 |
| STM GA | −0.142857 | −0.142857 | −0.142857 | 0.000000 |
| STM DE | −0.142857 | −0.142857 | −0.142857 | 0.000000 |
| STM local | −0.142857 | −0.142857 | −0.142857 | 0.000000 |
| SAGE | −0.142857 | −0.142857 | −0.142857 | 0.000000 |



## 8.5 Konfirmimi në Intermediate

**Tabela 10. Intermediate, 10 000 thirrje për metodë dhe seed.** Minimumi është më i miri nga tre rezultatet.

| Metoda | Minimumi | Mesatarja | Mediana | $s$ |
|---|---:|---:|---:|---:|
| Random Search | −0.005354 | −0.005354 | −0.005354 | 0.000000 |
| GA | −0.300416 | −0.245687 | −0.274242 | 0.073304 |
| DE | −0.005354 | −0.005354 | −0.005354 | 0.000000 |
| STM random | −1.289114 | −1.276026 | −1.273647 | 0.012075 |
| STM GA | −1.676978 | −1.671029 | −1.676978 | 0.010304 |
| STM DE | −1.611541 | −1.596074 | −1.593694 | 0.014425 |
| STM local | −1.716240 | −1.686893 | −1.693635 | 0.033236 |
| SAGE | −1.720999 | −1.685703 | −1.682927 | 0.033994 |

STM local ka medianën më të mirë, ndërsa SAGE gjen minimumin më të mirë të grupit. Kjo ndarje mes rekordit dhe ekzekutimit tipik shihet në figurën 4. STM local kalon pragun −1.6 pas një mediane prej 2 288 thirrjesh, SAGE pas 2 978 dhe STM GA pas 4 052. Secila e arrin në të tria përsëritjet. STM DE e arrin vetëm për një seed, në thirrjen 9 332. Diapazoni i ngjyrosur në grafik është minimumi dhe maksimumi i vëzhguar, pa interpretim si interval besimi.

![Figura 4. Konvergjenca në Intermediate. Boshti horizontal numëron thirrjet dhe ai vertikal jep fitness-in më të mirë deri në atë thirrje. Paneli i poshtëm zmadhon krahasimin ndërmjet katër metodave të avancuara.](figures/convergence-intermediate.png)

*Figura 4. Konvergjenca në Intermediate. Boshti horizontal numëron thirrjet dhe ai vertikal jep fitness-in më të mirë deri në atë thirrje. Paneli i poshtëm zmadhon krahasimin ndërmjet katër metodave të avancuara.*



## 8.6 Konfirmimi në Hard

**Tabela 11. Hard, 10 000 thirrje për metodë dhe seed.** Rezultatet e secilit seed dhe medianat e tyre shfaqen në figurën 5.

| Metoda | Minimumi | Mesatarja | Mediana | $s$ |
|---|---:|---:|---:|---:|
| Random Search | −0.001785 | −0.001785 | −0.001785 | 0.000000 |
| GA | −0.012493 | −0.012493 | −0.012493 | 0.000000 |
| DE | −0.001785 | −0.001785 | −0.001785 | 0.000000 |
| STM random | −1.057109 | −1.046004 | −1.042832 | 0.009907 |
| STM GA | −1.325996 | −1.317271 | −1.317668 | 0.008930 |
| STM DE | −1.271267 | −1.265318 | −1.268888 | 0.008328 |
| STM local | −1.372397 | −1.344636 | −1.352171 | 0.032197 |
| SAGE | −1.359310 | −1.337894 | −1.347412 | 0.027442 |

STM local ka medianën më të mirë të këtij grupi. Megjithatë SAGE e kalon pragun −1.3 më herët sipas medianës, në thirrjen 2 759 kundrejt 3 238 për STM local. Të dyja metodat e kalojnë pragun në të tria përsëritjet. STM DE dhe STM random nuk e arrijnë brenda buxhetit. Ndryshimi ndërmjet këtyre dy treguesve ka rëndësi kur buxheti operacional mbaron sapo të arrihet një cilësi e caktuar.

![Figura 5. Fitness-i final për secilën metodë në Hard. Çdo pikë është një seed konfirmimi. Vija e shkurtër e zezë tregon medianën.](figures/seed-scores-hard.png)

*Figura 5. Fitness-i final për secilën metodë në Hard. Çdo pikë është një seed konfirmimi. Vija e shkurtër e zezë tregon medianën.*

Në Hard, rezultati i seed-it 202 në konfirmim është −1.3723973825104103. Ai ndryshon nga kandidati i ruajtur me rreth $2.22\times10^{-16}$. Sipas tolerancës përshkruese $10^{-12}$ kemi barazim praktik. Shifrat e plota në Tabelën 8 ruajnë identitetin e kandidatit.



## 8.7 Fitimi i çiftuar, ablacione dhe zgjerimi

Figura 6 krahason dy metoda mbi të njëjtin seed në Hard. Për STM local, mediana e fitimit kundrejt GA bazë është 1.339679 njësi fitness-i. Në Beginner dhe Intermediate medianat përkatëse janë 0.122449 dhe 1.393218. Diferenca llogaritet fillimisht për secilin çift. Mediana e diferencave mund të ndryshojë nga diferenca mes dy medianave.

![Figura 6. Fitimi ndaj GA bazë në Hard, me buxhet 10 000. Boshti vertikal jep fitness-in e GA minus fitness-in e metodës. Një pikë mbi zero tregon përmirësim për atë seed.](figures/baseline-gains-hard.png)

*Figura 6. Fitimi ndaj GA bazë në Hard, me buxhet 10 000. Boshti vertikal jep fitness-in e GA minus fitness-in e metodës. Një pikë mbi zero tregon përmirësim për atë seed.*

Piloti përdori vetëm dy seed-e. Në Intermediate, shkëmbimi i satelitëve të plotë në STM GA përmirësoi fitness-in kundrejt përzierjes konvekse me rreth 0.219 dhe 0.294. Në Hard fitimet ishin 0.206 dhe 0.167. Për DE, përshtatja e parametrave dha ndryshime në të dyja drejtimet ndër konfigurimet e pilotit. Kjo e kufizon forcën e një rekomandimi të përgjithshëm për adaptimin.

**Tabela 12. STM local, prefiksi dhe fundi i të njëjtit ekzekutim.** Fitimi është vlera në 10 000 minus vlerën në 50 000 thirrje.

| Instanca | Seed | Në 10 000 | Në 50 000 | Fitimi |
|---|---:|---:|---:|---:|
| Intermediate | 404 | −1.685306 | −1.685306 | 0.000000 |
| Intermediate | 505 | −1.638905 | −1.710291 | 0.071386 |
| Intermediate | 606 | −1.674598 | −1.723379 | 0.048780 |
| Hard | 404 | −1.353361 | −1.353361 | 0.000000 |
| Hard | 505 | −1.356930 | −1.372397 | 0.015467 |
| Hard | 606 | −1.330756 | −1.330756 | 0.000000 |

Në tre nga gjashtë trajektoret, 40 000 thirrjet shtesë e përmirësuan zgjidhjen përtej tolerancës. Ky është krahasim brenda së njëjtës trajektore. Metodat e tjera nuk janë matur me 50 000 thirrje në këtë eksperiment.



# 9. Testimi dhe korrektësia

## 9.1 Ndërfaqja, integriteti dhe rivlerësimi

**Tabela 13. Kontrollet dhe kuptimi i tyre.** Auditimi i ruajtur dhe konfirmimi lokal i studentit përputhen për rezultatet numerike.

| Kontrolli | Rezultati | Çfarë kontrollon |
|---|---|---|
| Integriteti i hyrjeve | 412 skedarë me SHA-256 të saktë | Përmbajtja e mbrojtur përputhet me manifestin. |
| Kandidatët historikë | 171 kandidatë | Kromozomi i ruajtur jep rezultatin e regjistruar brenda kontrollit të auditimit. |
| Fituesit | 3 nga 3, përputhje e saktë | Secili vlerësohet nga ndërfaqja dhe drejtpërdrejt nga ESA. |
| Auditimi i plotë Windows | 177 thirrje, zero gabime | 171 rivlerësime historike dhe dy thirrje për secilin fitues. |
| Testet Windows 11 | 146 teste, OK, 57.874 s | Rastet e implementuara kaluan në mjedisin lokal të studentit. |
| Analiza e rigjeneruar | 7 CSV, 8 JSON, 16 PNG, 16 SVG | Agregimi dhe vizualizimi përdorin historikun me zero vlerësime të reja të objektivit. |

**Tabela 14. Krahasimi i fituesve me thirrjen direkte ESA.** Rezultatet e plota dhe vektorët gjenden te `evidence/phase7/best/`.

| Instanca | Ndërfaqja e projektit | ESA direkt | Përputhja |
|---|---:|---:|---|
| Beginner | −0.14285714285714285 | −0.14285714285714285 | Po |
| Intermediate | −1.7233789411064842 | −1.7233789411064842 | Po |
| Hard | −1.3723973825104105 | −1.3723973825104105 | Po |

## 9.2 Çfarë mbulojnë testet

Testet kontrollojnë rendin e blloqeve, rikthimin kodim–dekodim, kufijtë përfshirës, tipat dhe format e gabuara. Testet e operatorëve mbulojnë përjashtimin e objektivit nga donorët, komponentin e detyruar në kryqëzim, buxhetet e pjesshme, përsëritjen me të njëjtin seed, gjeometrinë STM, pranimet në pllajë dhe mbrojtjen e fituesit. Testet e raportimit dhe auditimit kontrollojnë të dhënat përmbledhëse, diagnostikën dhe rastet me skedarë të ndryshuar [2].

Studenti konfirmoi në Windows 11 me Python 3.12.7 se `all_imports_ok` dhe `reference_api_compatible` ishin të dyja të vërteta. Auditimi Linux i ruajtur raporton gjithashtu 146 teste të kaluara. Kohët e këtyre ekzekutimeve i përkasin mjediseve të tyre. Përputhja direkte verifikon objektivin e një kandidati konkret. Për optimalitetin duhet një argument mbi të gjithë kandidatët e lejueshëm, si ai i seksionit 8.2.



# 10. Diskutimi kritik

## 10.1 Çfarë mbështesin krahasimet

**Tabela 15. Përparësitë dhe kufizimet e vëzhguara.**

| Metoda | Ku jep informacion ose përfitim | Kufizimi i dukshëm në të dhëna |
|---|---|---|
| Random Search | Kontroll i thjeshtë për shpërndarjen uniforme | Në konfirmim përsërit rezultate afër zeros. Ndryshueshmëria e vogël nuk nënkupton cilësi. |
| GA bazë | Në Intermediate shfrytëzon disa kombinime më të mira se DE bazë | Nis nga formacione me humbje satelitësh. Në Hard mediana mbetet −0.012493. |
| DE bazë | Ka një rregull të thjeshtë zëvendësimi dhe nuk rendit popullatën | Në tri instancat mediana e konfirmimit barazohet me Random Search. |
| STM random | Izolon efektin e kampionimit dhe arrin kufirin Beginner | Për Intermediate e Hard mungon përmirësimi i drejtuar pas inicializimit. |
| STM GA | Shkëmbimi i satelitëve ruan gjendje të vlefshme dhe fiton ndaj përzierjes në pilotin e dy instancave të mëdha | Dy seed-e nuk matin me saktësi përfitimin mesatar të një operatori. |
| STM DE | Kombinon drejtimin drejt individëve të mirë me diversitetin e donorëve | Për Hard nuk e arriti pragun −1.3 në tre seed-et e konfirmimit. |
| STM local | Mediana më e mirë në Intermediate dhe Hard, me 10 000 thirrje | Pas një pllaje të gjatë, edhe shtimi i buxhetit mund të mos sjellë fitim. |
| SAGE | Në Intermediate dha minimumin më të mirë në konfirmim. Në Hard arriti shpejt pragun | Ndarja 20%/80% ka kosto oportuniteti kur kërkimi lokal është tashmë efektiv. |

## 10.2 Çfarë mbetet e pasigurt

STM imponon një kusht të mjaftueshëm që i ruan të gjithë satelitët. Objektivi zyrtar në parim mund të favorizojë edhe një konfigurim ku një satelit humbet në një epokë, por të tjerët prodhojnë më shumë diferenca të dallueshme. Prandaj rajoni i ndërtuar e paragjykon kërkimin drejt mbijetesës. Kostoja e këtij kufizimi për optimumin e instancave të mëdha nuk është matur.

Krahasimi STM random kundrejt Random Search mbështet një interpretim të izoluar të inicializimit. STM GA dhe STM DE ndryshojnë njëherësh inicializimin, operatorët dhe rifillimet. Fitimi i tyre mbi versionet bazë nuk i atribuohet një ndryshimi të vetëm. Seed-et e pakta, përshtatja në pilot, pragjet retrospektive dhe zgjedhja e një metode të vetme për zgjerim kufizojnë përgjithësimin.



# 11. Përfundimet dhe puna e ardhshme

## 11.1 Përgjigjet ndaj pyetjeve kërkimore

**Vlefshmëria fillestare dhe mbijetesa janë dy kushte të ndryshme.** Me kampionim uniform, vetëm katër nga 900 formacione dhanë fitness negativ. Me kampionim STM, të 900 formacionet mbijetuan të plota dhe dhanë fitness negativ. Ndikimi i dinamikës shihet para zgjedhjes së ndonjë operatori evolucionar.

**Nën buxhet të barabartë, gjeometria dhe përmirësimi lokal japin kontribute të matshme.** Në Intermediate dhe Hard, mediana e STM local është më e mirë se medianat e metodave bazë dhe e STM random. SAGE tregon se një fazë eksploruese mund të prodhojë një rekord ose të ndihmojë arritjen e një pragu të caktuar. Tabelat nuk i japin të njëjtës metodë përparësi për çdo tregues.

**Vetëm Beginner ka një certifikatë globale.** Me pesë satelitë, numri maksimal i diferencave të orientuara, bashkë me origjinën, është 21 për projeksion. Kandidati e realizon këtë maksimum në të nëntë projeksionet. Për Intermediate dhe Hard mbeten rezultatet më të mira të gjetura dhe të rivlerësuara.

## 11.2 Eksperimente të ardhshme të dallueshme

1. **Efekti i një operatori.** Të niset nga të njëjtat popullata STM dhe të ndryshohet vetëm një element, si pranimi i barazimeve ose rifillimi. Kjo do të veçonte kontributin e tij nga inicializimi.
2. **Vlera e buxhetit.** Të ekzekutohen STM local, SAGE dhe STM GA në të njëjtat seed-e të reja deri në 50 000 thirrje dhe të ruhen prefikse të përbashkëta. Kjo do të lejonte krahasim të barabartë për horizontin e gjatë.
3. **Përgjithësimi.** Të caktohen pragjet dhe numri i përsëritjeve para kërkimit, të raportohen arritjet e censuruara dhe të vlerësohet pasiguria me më shumë seed-e.
4. **Kufijtë kombinatorë.** Për $N=40$ mund të studiohet nëse kufizimet e njëkohshme të tri projeksioneve dhe tri epokave japin kufi më të fortë se ai i numrit të çifteve. Një kufi i tillë do të ndihmonte në vlerësimin e boshllëkut mes rekordit dhe optimumit.

**Atribuimi dhe mjetet.** Tre evaluatorët ruhen me atribuimin dhe njoftimet origjinale të ESA-s. Literatura jep bazën e GA-së, DE-së dhe analizës algoritmike. Implementimi i kërkimit, organizimi i eksperimenteve dhe auditimi dokumentohen në repozitorin e projektit. ChatGPT Work u përdor si mjet ndihmës gjatë zhvillimit dhe përgatitjes së dokumentimit. Verifikimi lokal në Windows u raportua nga studenti.



# Referencat

[1] European Space Agency. *SpOC-3, Challenge 2: Interferometric Mission*. Konfigurimi i orbitave, ekuacionet variacionale, propagimi dhe funksioni objektiv. Revizioni `b45d23bb1950212510fde3d7b6159e9f9f6fbad4`. [Kodi dhe përshkrimi i sfidës](https://github.com/esa/SpOC3/tree/b45d23bb1950212510fde3d7b6159e9f9f6fbad4/Challenge%202%20Interferometric%20Mission).

[2] G. Parduzi. *ESA SpOC-3 – Interferometric Mission*. Kod, konfigurime, eksperimente dhe auditim, FIEK, 2026. Versioni i analizuar `d575db61ca881a571b3d9ac5ccb02a1e79aa36b6`. [Repozitori në versionin e studiuar](https://github.com/Gertiparduzi/Gerti-Parduzi-Interferometric-Mission/tree/d575db61ca881a571b3d9ac5ccb02a1e79aa36b6).

[3] J. H. Holland. *Adaptation in Natural and Artificial Systems: An Introductory Analysis with Applications to Biology, Control, and Artificial Intelligence*. MIT Press, 1992. [Botuesi](https://mitpress.mit.edu/9780262082136/adaptation-in-natural-and-artificial-systems/).

[4] R. Storn dhe K. Price. “Differential Evolution – A Simple and Efficient Heuristic for Global Optimization over Continuous Spaces”. *Journal of Global Optimization*, 11, 341–359, 1997. [DOI 10.1023/A:1008202821328](https://doi.org/10.1023/A:1008202821328).

[5] J. Nocedal dhe S. J. Wright. *Numerical Optimization*, botimi i dytë. Springer, 2006. [DOI 10.1007/978-0-387-40065-5](https://doi.org/10.1007/978-0-387-40065-5).

[6] T. H. Cormen, C. E. Leiserson, R. L. Rivest dhe C. Stein. *Introduction to Algorithms*, botimi i katërt. MIT Press, 2022. [Botuesi](https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/).

[7] SciPy Developers. *scipy.signal.correlate*. Dokumentimi, versioni 1.14.1. Autokorrelacioni i plotë dhe përzgjedhja e metodës direkte ose FFT. [Dokumentacioni teknik](https://docs.scipy.org/doc/scipy-1.14.1/reference/generated/scipy.signal.correlate.html).

[8] J. J. Moré dhe S. M. Wild. “Benchmarking Derivative-Free Optimization Algorithms”. *SIAM Journal on Optimization*, 20(1), 172–191, 2009. [DOI 10.1137/080724083](https://doi.org/10.1137/080724083).

# Shtojcë. Gjurmueshmëria e rezultateve

Vektorët e gatshëm për evaluatorin gjenden te `evidence/phase7/best/` me emrat `beginner.best.json`, `intermediate.best.json` dhe `hard.best.json`. Skedari `evidence/phase8/verification/best-recheck.json` lidh secilin me gjurmën SHA-256, ekzekutimin burimor dhe nëntë numërimet e mbështetjes.

Brenda `evidence/phase8/analysis/`, tabelat `summary.csv`, `paired-gains.csv`, `pilot-ablations.csv` dhe `extended-prefix.csv` mbështesin kapitullin 8. `provenance.json` deklaron buxhetet dhe kufizimet e interpretimit. Mjedisi riprodhohet nga `environment.yml` me NumPy 1.26.4, SciPy 1.14.1, Matplotlib 3.9.2, Pillow 10.4.0, heyoka.py 3.2.0 dhe pygmo 2.19.6. Versioni i heyoka ruan kontratën e kthimit të `propagate_grid` që lexon ESA. Komandat e riprodhimit gjenden në README të repozitorit.
