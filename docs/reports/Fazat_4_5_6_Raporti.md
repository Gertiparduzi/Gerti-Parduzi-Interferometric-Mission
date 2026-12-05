# Interferometric Mission — Rezultatet e fazave 4, 5 dhe 6

**Gjendja:** të tre optimizuesit janë implementuar dhe testuar. Kaluan
**89 teste** në **10.146 sekonda**, në Linux/Python 3.12.15. Studimi real ESA
përmban 45 ekzekutime dhe 90,000 vlerësime kërkimi. Nuk ka dorëzim në leaderboard
ose provë për një numër pikësh/renditje në platformë.

Puna nis nga `6c5b3e7` dhe përfundon në `355adee126cff1ab9c4d2ece368e25042b542b7f`.
Branch-i përgatitor është `work/phases-4-6`; synimi i integrimit është branch-i
lokal ekzistues `feat/random-search`. Nuk është bërë push ose Pull Request.

## Implementimi

**Faza 4 — Random Search.** Çdo kandidat merret në mënyrë uniforme nga i gjithë
kufiri zyrtar 6N. Gjeneratori PCG64 me seed është lokal; gjendja globale NumPy
nuk ndryshohet. Ruhet kandidati më i mirë i vrojtuar dhe numri i saktë i thirrjeve.

**Faza 5 — GA.** Përzgjedhje me turne me dy kandidatë; crossover me probabilitet
0.9 dhe koeficient përzierjeje nga `[-0.25,1.25]`; mutacion Gaussian me sigma
0.05 të intervalit të normalizuar dhe probabilitet `1/(6N)` për gjen; një elitë
ruhet pa rivlerësim. Në ESA, gjashtë komponentët e të njëjtit satelit ndajnë
koeficientin e crossover-it. Kjo respekton renditjen sipas komponentëve dhe
është një zgjedhje projektimi për lidhjen pozicion–shpejtësi, jo pretendim risie shkencore.

**Faza 6 — DE.** Strategjia `DE/rand/1/bin`, me `F=0.7`, `CR=0.9`, popullatë
minimumi katër. Tre donorët janë të dallueshëm dhe përjashtojnë target-in.
Donorët merren nga gjenerata e ngrirë; crossover-i merr të paktën një komponent
nga mutanti, edhe kur CR=0. Pranohen trial-et me fitness më të vogël ose të
barabartë, për të lejuar lëvizje neutrale në pllajat diskrete të ESA-s.

**Kontrata e përbashkët.** Minimizimi, kufijtë dhe fitness-i ESA janë ruajtur.
Operatorët punojnë në `[0,1]` dhe përdorin reflektim në kufij; objektivi merr
vektorin në njësitë dhe renditjen zyrtare. Inicializimi numërohet në buxhet.
Buxheti pozitiv harxhohet saktësisht; buxheti më i vogël se popullata kryen vetëm
aq mostra inicializuese. Elitat dhe indekset e historikut nuk shtojnë thirrje.
NaN, Infinity, tipe/parametra të pavlefshëm ose gabime të objektivit ndalin
ekzekutimin me mesazh, pa u shndërruar në rezultate të pretenduara.

Historiku ruan përmirësimet strikte dhe pikën përfundimtare të buxhetit.
Kjo ul memorien në rastet me pllaja; grafiku plotëson intervalet pa rivlerësime.
Popullata 40×240 përdor rreth 77 KB për një matricë float64. Nuk kërkohet GPU.

## Skedarët

| Skedari | Qëllimi |
|---|---|
| `src/optimization.py` | Bounds, transformimi, buxheti, rezultati dhe historiku |
| `src/random_search.py` | Random Search i pavarur |
| `src/genetic_algorithm.py` | GA dhe operatorët |
| `src/differential_evolution.py` | DE dhe operatorët |
| `src/experiments.py` | Krahasimi, JSON/CSV dhe grafikët |
| `main.py` | Shtimi i `--optimize`, duke ruajtur komandat e fazave 1–3 |
| `tools/integrate_delivery.py` | Integrimi i sigurt i bundle-it në worktree ekzistuese |

U shtuan gjashtë skedarë testesh. Lista e plotë është te
`verification/changed-files.txt`. Evaluatori, kromozomi i fazës 3, konfigurimet,
varësitë, licencat dhe pesë skedarët e testeve fillestare janë të pandryshuar.
`docs/` dhe rezultatet e gjeneruara nuk janë përfshirë në commit-e.

## Testimi real

- 41 testet fillestare vazhdojnë të kalojnë; u shtuan 48 teste.
- Testet sintetike përdorin Sphere dhe objektiva të kontrolluara për seed,
  bounds, buxhete të pjesshme, historik monoton, elitism, donorë dhe crossover.
- Të tre algoritmet u testuan me evaluatorin real për Beginner, Intermediate
  dhe Hard. U kontrolluan riprodhueshmëria, buxheti dhe fitness-i i kandidatit.
- Integrimi Git u testua për skedar bosh staged/untracked, skedar me kod,
  ndryshime lokale, branch të gabuar, divergjencë dhe përsëritje idempotente.
- U provua bundle-i real edhe në një Git worktree të lidhur, nga baza reale
  `6c5b3e7`: branch-i mbeti `feat/random-search`, placeholder-i u ruajt si
  kopje dhe shënimet lokale `docs/` u ruajtën.
- Të 45 vektorët e eksportuar nga studimi u rivlerësuan drejtpërdrejt me ESA:
  **45/45 përputhje**. Këto 45 thirrje verifikimi janë shtesë, jashtë 90,000
  thirrjeve të kërkimit, dhe janë shënuar veçmas.

Log-u i plotë është `verification/tests.txt`. Mjedisi dhe versionet janë te
`verification/environment.json`; burimet ESA kontrollohen me hash-et ekzistuese.
Testet e reja dhe studimi nuk janë ekzekutuar në Windows-in tënd. Baza jote e
raportuar përdor Python 3.12.7; varësitë e saj nuk kërkojnë ndryshim nga kjo paketë.

## Krahasimi ESA

Paracaktimi i studimit: 2,000 vlerësime për ekzekutim, popullatë 40 për GA/DE,
seed-et `11,22,33,44,55`, të tre rastet dhe i njëjti inicializim uniform në
kufijtë zyrtarë. Nuk u injektua vektori zero apo një zgjidhje e gatshme. RS dhe
popullatat fillestare ndajnë të njëjtin prefiks mostrash për të njëjtin seed.
Ka një evaluator për rast, të ripërdorur në ekzekutime. Nuk ka thirrje fitness-i
ngrohjeje të fshehura në buxhet.

**Mediana e fitness-it më të mirë për pesë seed-e; më negativ është më mirë:**

| Rasti | Random Search | GA | DE |
|---|---:|---:|---:|
| Beginner | -0.0068027211 | **-0.0204081633** | -0.0068027211 |
| Intermediate | -0.0017846520 | **-0.0553242118** | -0.0053539560 |
| Hard | -0.0017846520 | **-0.0053539560** | -0.0017846520 |

Vlerat më të mira GA të vrojtuara ishin **-0.02040816326530612** për Beginner,
**-0.15645449137418205** për Intermediate dhe **-0.0232004759071981** për Hard.
GA fitoi në 13 nga 15 çiftet rast/seed dhe barazoi në dy, kundrejt secilit
kundërshtar. Në këto konfigurime GA është drejtimi më premtues. Pesë seed-e
nuk provojnë epërsi universale; variacioni Intermediate është i madh dhe
statistikat e plota, përfshirë devijimin standard, janë te `summary.csv/json`.

Koha e mbledhur vetëm për kërkimin ishte **150.78 sekonda** në mjedisin Linux.
Inicializimi i evaluatorit regjistrohet veçmas. Kjo nuk është matje e laptopit Windows.
Tre grafikët tregojnë medianën e historikut, jo vetëm ekzekutimin më të mirë.

## Pse mbetet hapësirë për përmirësim?

RS/DE dhanë fitness zero në mesatarisht rreth 97.48–99.95% të vlerësimeve,
varësisht rastit. GA e uli këtë përqindje në rreth 21.67–47.31%. Objektivi është
determinist dhe i kuantizuar nga rrjeta; këto janë pllaja, jo zhurmë rastësore.
Kufijtë fillestarë të lejuar nuk garantojnë që satelitët mbeten brenda rrjetës
në P dhe 2P. Kërkimi uniform harxhon shumë kandidatë që humbin gjithë formacionin
në të paktën një vrojtim.

Hapat e ardhshëm me më shumë potencial:

1. Inicializim i informuar nga STM: gjenerim gjendjesh gjashtëdimensionale që
   respektojnë dritaret hapësinore në të tre vrojtimet, pastaj vlerësim ESA.
   Kjo synon reduktimin e pllajës zero duke ruajtur fitness-in zyrtar.
2. Krahasim i kontrolluar i crossover-it për satelit me variantin për gjen,
   sigma-ve të mutacionit dhe koeficientëve, me seed/buxhete të përbashkëta.
3. Për DE, operatorë që ruajnë lidhjen pozicion–shpejtësi dhe studim të F/CR;
   pastaj më shumë seed-e dhe buxhete më të mëdha. Rezultatet e këtyre varianteve
   ende nuk janë matur dhe nuk paraqiten si përmirësime të provuara.

## Origjinaliteti dhe integrimi

Algoritmet, kontratat dhe testet e reja janë zhvilluar në mënyrë të pavarur.
Përdoren ide standarde; nuk është kopjuar kod i studentëve ose i një zgjidhjeje
të garës. Kodi zyrtar ESA mbetet i atribuar me licencat ekzistuese. Kjo nuk
përbën garanci për një përqindje të caktuar në një kontroll ngjashmërie.

Tre commit-et janë `d18561a`, `2c45315`, `355adee`. Bundle-i kërkon bazën
`6c5b3e7`; patch-et janë përfshirë. Udhëzimet e sakta të PyCharm, komandat dhe
ruajtja e placeholder-it bosh janë te **`LEXO_FILLIMISHT.md`**.

Referencë matematikore DE: [Storn dhe Price, 1997](https://doi.org/10.1023/A:1008202821328).
Referenca e evaluatorit: [ESA SpOC3, revisioni i fiksuar](https://github.com/esa/SpOC3/tree/b45d23bb1950212510fde3d7b6159e9f9f6fbad4).
