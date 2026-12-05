# Interferometric Mission — Fazat 1–3

Kodi është përgatitur mbi commit-in e publikuar `fd49bc4`, në branch-in e ri
`feat/esa-foundation`. Kaluan 41 teste në Linux me Python 3.12.15. U zgjidh me
sukses edhe grupi i varësive për Windows/Python 3.12.16, pa ekzekutuar Windows.
Instalimi dhe testet në laptopin e përdoruesit mbeten për t'u ekzekutuar.
Commit-et e reja janë në paketë; nuk janë publikuar në GitHub.

## 1. Specifikimi i verifikuar

Burimi: ESA SpOC3, revisioni `b45d23bb1950212510fde3d7b6159e9f9f6fbad4`.
Tre skedarët në `project/third_party/esa_spoc3/` janë kopje të pandryshuara,
me hash-et SHA-256 të verifikuara kundrejt konfigurimit.

| Rasti | ID | Orbita | N | Variablat | Rrjeta | Perioda P |
|---|---|---|---:|---:|---|---:|
| Beginner | tiny-observatory-in-dro | DRO | 5 | 30 | 11×11 | 2.6905181697222775 |
| Intermediate | large-observatory-in-dro | DRO | 40 | 240 | 21×21 | 2.6905181697222775 |
| Hard | large-observatory-in-halo | HALO | 40 | 240 | 21×21 | 2.383491010514447 |

- Kromozomi renditet në gjashtë blloqe: të gjitha `dx`, pastaj `dy`, `dz`,
  `dvx`, `dvy`, `dvz`. Çdo bllok ka N vlera. Forma sipas satelitëve ka N rreshta
  me nga gjashtë komponentë; kjo formë duhet koduar përpara dërgimit te ESA.
- Kufijtë fillestarë janë përfshirës: pozicionet në `[-1,1]`, shpejtësitë në
  `[-10,10]`. Të gjitha variablat janë të vazhdueshme (`get_nix() == 0`).
- Observimet janë në `0, P, 2P`. Parametri `T` i evaluatorit është `2P`.
- ESA integron orbitën referuese CR3BP dhe ekuacionet variacionale për të
  përgatitur matricat STM. Pozicionet relative llogariten nga gjendja fillestare
  gjashtëdimensionale me këto matrica. Edhe shpejtësitë fillestare ndikojnë në
  pozicionet e mëvonshme. Kodi ruan `mu` dhe `scaling_factor=1e-4` zyrtare.
- Një baseline është vektori i zhvendosjes mes dy qelizave të zëna. Golomb
  patterns synojnë zhvendosje të dallueshme. Projekcionet janë XY, XZ dhe YZ;
  disa satelitë në të njëjtën qelizë të një projekcioni japin një qelizë të zënë.
- Për çdo plan, fill factor është numri i elementeve jo zero të autokorrelacionit,
  pas pragut numerik ESA `1e-8`, pjesëtuar me `(2G-1)^2`. Përfshihen drejtimet
  e kundërta dhe zhvendosja zero kur ekziston të paktën një qelizë e zënë.
  Emëruesit janë 441 dhe 1681 për G=11 dhe G=21.
- Në çdo observim mblidhen tre fill factor-ët: `S_k = F_XY + F_XZ + F_YZ`.
  Kodi zyrtar minimizon `f(x) = -min(S_0, S_1, S_2)`. Kjo përmirëson vrojtimin
  më të dobët; një fitness më negativ është më i mirë.

**Mospërputhja e konfirmuar:** README zyrtar shkruan `-max(...)`, ndërsa të tre
evaluatorët ekzekutues kthejnë `[-min(fill_factor)]`. Integrimi ynë ndjek kodin
e pandryshuar të këtij revisioni. Vlerësimi në platformën online nuk është testuar.

Hollësi që ndikojnë në rezultat:

- Inflacioni 1.23 zbatohet një herë te observimi i dytë dhe një herë te i treti.
  Faktori i observimit të tretë mbetet 1.23.
- Pas këtij normalizimi, satelitët mbahen vetëm kur të tre koordinatat janë
  rreptësisht brenda `(-1,1)`. Filtrimi ndodh në 3D, përpara projekcioneve.
  Kështu, një vendim fillestar pikërisht në kufirin e lejuar mund të filtrohet
  gjatë vrojtimit; validimi i vektorit dhe mbijetesa hapësinore janë koncepte të ndryshme.
- Rrjetëzimi ndjek saktësisht `astype(int)` pas shumëzimit dhe zhvendosjes:
  `trunc(position*G/2 + floor(G/2))`. Ky rend veprimesh është ruajtur.
- Mothership-i është referenca qendrore; kodi nuk e shton automatikisht si
  satelit shtesë në autokorrelacion.

## 2. Integrimi i evaluatorit

`src/evaluator.py` verifikon hash-et dhe konfigurimin, validon kandidatin dhe
thërret UDP-në origjinale. `fitness(x)` kthen listën zyrtare `[f]`;
`evaluate(x)` kthen të njëjtën vlerë si numër. Nuk implementohet formulë e re
fitness-i, riparim kandidatësh ose rirenditje e fshehtë.

U gjet dhe u provua një papërputhshmëri reale e bibliotekës: nga heyoka.py 4.0,
`propagate_grid()` përfshin callback-un në tuple dhe e vendos matricën e
rezultateve në indeksin 5. ESA lexon indeksin 4. Për të ekzekutuar burimin
e pandryshuar, `environment.yml` fikson versionet e përshtatshme:

| Paketë | Versioni |
|---|---:|
| Python | 3.12 |
| NumPy | 1.26.4 |
| SciPy | 1.14.1 |
| Matplotlib | 3.9.2 |
| Pillow | 10.4.0 |
| heyoka.py | 3.2.0 |
| pygmo | 2.19.6 |

Mjedisi Linux i testuar përdor `matplotlib-base` me të njëjtin version të modulit.
Zgjidhja e varësive Windows përfshin `matplotlib` dhe Python 3.12.16.
Varësitë tranzitive trajtohen nga Conda. Zhvillimi ynë është në Python;
bibliotekat shkencore përmbajnë komponentët e tyre binarë.

Njoftimet ESA dhe licenca MPL-2.0 janë ruajtur. Është përfshirë edhe licenca
GPL-3.0 nga rrënja e repozitorit zyrtar, me emër të veçantë. `.gitattributes`
ruan bajtet e burimeve gjatë checkout-it në Windows me `autocrlf`.

## 3. Kromozomi dhe testet

Janë përfunduar `encode_chromosome()`, `decode_chromosome()`,
`validate_chromosome()` dhe `chromosome_bounds()`.

Validimi kontrollon N pozitiv dhe të plotë, gjatësinë 6N, vlera reale dhe të
fundme, si dhe kufijtë ESA. Refuzon booleans, NaN, infinit, strings, complex,
forma të gabuara dhe vlera të pareprezentueshme. Kodimi dhe dekodimi ruajnë
vlerat numerike dhe nuk ndryshojnë input-in, përfshirë pamje NumPy read-only.

`validate_chromosome()` kontrollon kufijtë si parazgjedhje. `encode`/`decode`
kanë `check_bounds=False` si parazgjedhje për të ruajtur shembullin fillestar
me `range(1,13)`. Për kandidatët realë përdoret `check_bounds=True`;
wrapper-i ESA e imponon gjithmonë këtë kontroll.

Kaluan 41 teste, pa teste të anashkaluara: përfshihen pesë testet fillestare,
round-trip për të tre rastet, kufijtë dhe gabimet e tipeve, hash-et dhe
parametrat, vlerësime reale ESA, krahasimi me thirrjen direkte, një rezultat
analitik për vektorin zero dhe një kontroll i pavarur me bashkësi zhvendosjesh
në vend të autokorrelacionit. Dy teste me STM sintetike izolojnë rrjetëzimin
dhe inflacionin; ato dallohen qartë nga testet me orbitat reale.

Ekzekutimi i 41 testeve përfundoi me `OK` në 6.348 sekonda. Matjet e ndara:

| Rasti / kandidati | Fitness | Inicializimi (s) | Vlerësimi i parë (s) |
|---|---:|---:|---:|
| Beginner / fixture me pozicione jo zero | -0.006802721088435375 | 5.798727 | 0.263639 |
| Intermediate / vektori zero | -0.001784651992861392 | 5.520735 | 0.234048 |
| Hard / vektori zero | -0.001784651992861392 | 5.781575 | 0.216033 |

Rezultatet e plota janë në `verification/`. Matja e thirrjes së parë përfshin
ngarkimin e vonuar të `scipy.signal`; nuk përfaqëson kohën e vlerësimeve të
mëvonshme gjatë optimizimit. Këto matje janë të këtij mjedisi Linux.

Nuk janë implementuar Random Search, GA ose DE. Kandidati Beginner është
fixture testimi. Nuk ka eksperimente optimizimi ose dorëzim në leaderboard.
Objektivi 16+/25+ nuk është rezultat i matur i kësaj pakete.

## 4. Hapja në PyCharm dhe vazhdimi në Windows

Çkompresoje ZIP-in. `project/` përmban kodin e plotë; `git/mission.bundle`
ruan historinë Git. Ndiq rrugën me bundle për t'i ruajtur commit-et. Dosja e
paketës në komandat më poshtë duhet të jetë ajo që përmban `project/` dhe `git/`.

Në terminalin PowerShell të PyCharm:

```powershell
$paketa = 'C:\Users\vesa-\Downloads\Interferometric_Mission_Fazat_1_3'
Set-Location 'C:\Users\vesa-\PycharmProjects\Gerti-Parduzi-Interferometric-Mission'
git status --short --branch
git bundle verify "$paketa\git\mission.bundle"
git fetch "$paketa\git\mission.bundle" 'refs/heads/feat/esa-foundation:refs/heads/feat/esa-foundation'
git worktree add '..\Interferometric-Mission-fazat-1-3' feat/esa-foundation
Set-Location '..\Interferometric-Mission-fazat-1-3'
```

Worktree-ja e veçantë lejon shqyrtimin e kodit duke ruajtur dosjen aktuale,
ndryshimet lokale eventuale dhe `docs/` në vendin e tyre. Hap këtë dosje të re
në PyCharm dhe zgjidh interpretuesin ekzistues:
`C:\Users\vesa-\miniconda3\envs\interferometric-mission\python.exe`.

Kontrollo fillimisht zgjidhjen e paketave në mjedisin ekzistues, pastaj instalo:

```powershell
conda install -n interferometric-mission -c conda-forge --strict-channel-priority --dry-run python=3.12 numpy=1.26.4 scipy=1.14.1 matplotlib=3.9.2 pillow=10.4.0 heyoka.py=3.2.0 pygmo=2.19.6
conda env update -n interferometric-mission -f environment.yml
conda run -n interferometric-mission python main.py --check-environment
conda run -n interferometric-mission python -m unittest discover -s tests -p 'test_*.py' -v
conda run -n interferometric-mission python main.py --instance beginner --evaluate --chromosome examples/beginner_candidate.json --report results/beginner-windows.json
```

Priten 41 teste `OK`; te kontrolli i mjedisit priten `all_imports_ok: true`
dhe `reference_api_compatible: true`. Ky rezultat duhet konfirmuar nga Windows.
Nuk krijohet mjedis i ri Conda dhe nuk përdoret `--prune`.

Tre commit-et e përgatitura:

| Commit | Përmbajtja |
|---|---|
| 1f7f104 | Burimet ESA, versionet, licencat, konfigurimi dhe .env ignore |
| 7564c08 | Kodimi, dekodimi dhe validimi me teste |
| 6c5b3e7 | Wrapper-i ESA, CLI, kandidati dhe testet e integrimit |

Pasi t'i shqyrtosh dhe të kalojnë testet në Windows, publikimi nga Git-i lokal:

```powershell
git status --short --branch
git log -4 --oneline --decorate
git push -u origin feat/esa-foundation
```

Nuk nevojitet `git add .`: ndryshimet janë tashmë në tre commit-e. `docs/`,
rezultatet e gjeneruara dhe ndryshimet e README-së nuk janë përfshirë në to.

## Burimet kryesore

- [ESA — kodi Beginner](https://github.com/esa/SpOC3/blob/b45d23bb1950212510fde3d7b6159e9f9f6fbad4/Challenge%202%20Interferometric%20Mission/problems/golomb_simple.py)
- [ESA — kodi Intermediate](https://github.com/esa/SpOC3/blob/b45d23bb1950212510fde3d7b6159e9f9f6fbad4/Challenge%202%20Interferometric%20Mission/problems/golomb_medium.py)
- [ESA — kodi Hard](https://github.com/esa/SpOC3/blob/b45d23bb1950212510fde3d7b6159e9f9f6fbad4/Challenge%202%20Interferometric%20Mission/problems/golomb_hard.py)
- [README zyrtar ESA](https://github.com/esa/SpOC3/blob/b45d23bb1950212510fde3d7b6159e9f9f6fbad4/Challenge%202%20Interferometric%20Mission/README.md)
- [heyoka.py — ndryshimet e API-së](https://bluescarni.github.io/heyoka.py/breaking_changes.html)
- [Conda — heyoka.py](https://anaconda.org/conda-forge/heyoka.py/files)
- [Conda — pygmo](https://anaconda.org/conda-forge/pygmo/files)
