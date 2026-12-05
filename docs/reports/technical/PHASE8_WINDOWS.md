# Faza 8 — integrimi në Windows/PyCharm

Paketa vazhdon commit-in autoritativ të fazës 7:
`34f6364ca41ca04f05e82c0e2e6bfa14cb282e74`.

Branch-i i ri është `feat/final-verification`. Bundle-i përmban historinë e plotë të këtij branch-i. Skripti e hap atë në një **folder të ri linked worktree**; projekti i fazës 7 dhe ndryshimet lokale mbeten në vend. Nuk bëhet merge në main ose push në GitHub.

## 1. Nxirre ZIP-in dhe kontrollo fazën 7

Nxirre `Interferometric_Mission_Faza_8.zip` në folderin më poshtë. Brenda tij duhet të shohësh `project`, `git`, `verification` dhe këtë udhëzues. Ndrysho vetëm `$package` nëse e ke nxjerrë diku tjetër.

```powershell
$package = "C:\Users\vesa-\Downloads\Interferometric_Mission_Faza_8"
$phase7 = "C:\Users\vesa-\PycharmProjects\Interferometric-Mission-Phase7"
$phase8 = "C:\Users\vesa-\PycharmProjects\Interferometric-Mission-Phase8"
git -C "$phase7" status --short --branch
git -C "$phase7" rev-parse HEAD
git -C "$phase7" branch --show-current
```

HEAD duhet të jetë commit-i i plotë më sipër, normalisht në `feat/advanced-optimization`. Nëse është tjetër, ndalo këtu dhe krahasoje; mos përdor reset. Skripti refuzon automatikisht HEAD tjetër. Folderi `$phase8` dhe branch-i i ri duhet të jenë të lirë. Nëse ekzistojnë, skripti ndalon pa mbishkruar; një import identik i përfunduar më parë pranohet si i tillë.

## 2. Kontrollo bundle-in, pastaj krijo worktree-n

```powershell
conda run -n interferometric-mission python "$package\project\tools\integrate_phase8.py" --repo "$phase7" --bundle "$package\git\phase8.bundle" --worktree "$phase8" --check-only
```

Ky kontroll verifikon bundle-in dhe merr objektet Git në databazën lokale, por nuk krijon branch/worktree dhe nuk prek skedarët ekzistues. Nëse komanda ka sukses:

```powershell
conda run -n interferometric-mission python "$package\project\tools\integrate_phase8.py" --repo "$phase7" --bundle "$package\git\phase8.bundle" --worktree "$phase8"
git -C "$phase8" status --short --branch
git -C "$phase8" log -4 --oneline
```

HEAD i paketës dhe tree hash gjenden te `verification/manifest.json`. Përdoret kodi i `project/tools/integrate_phase7.py` si ndihmës; mos e lëviz vetëm skriptin e fazës 8 jashtë paketës. Mos kopjo gjithë `project/` sipër folderit të vjetër: kjo do të anashkalonte integrimin Git.

## 3. Hape në PyCharm

File → Open → zgjidh `$phase8`. Përdor interpreter-in ekzistues Conda `interferometric-mission`; nuk nevojitet mjedis i ri nëse kontrolli më poshtë kalon. Vendose working directory te folderi Phase8. Meqë worktree është i lidhur, folderi origjinal me databazën Git duhet të vazhdojë të ekzistojë.

```powershell
Set-Location "$phase8"
conda run -n interferometric-mission python main.py --check-environment
```

Python 3.12.7 në Windows është versioni i raportuar nga ti; verifikimet e reja të paketës janë bërë me Python 3.12.15 në Linux. Kërkohen NumPy 1.26.4, SciPy 1.14.1, Matplotlib 3.9.2, Pillow 10.4.0, heyoka.py 3.2.0 dhe pygmo 2.19.6. Nëse kontrolli tregon varësi që mungojnë, përdor konfigurimin ekzistues:

```powershell
conda env update -n interferometric-mission -f environment.yml
```

Mos përdor eksportin `environment-linux-explicit.txt` në Windows. Faza 8 ruan `environment.yml` të pandryshuar. `.gitattributes` ruan byte-t e skedarëve gjatë checkout-it edhe kur `core.autocrlf=true`; nuk ke nevojë të ndryshosh konfigurimin global të Git-it. `verification/environment-linux-explicit.txt` është për Linux dhe fillon me marker-in e saktë `@EXPLICIT`.

## 4. Testet dhe kandidatët

```powershell
conda run -n interferometric-mission python -m unittest discover -s tests -v
conda run -n interferometric-mission python -m src.final_verification --all-runs --output results/phase8-windows-verification.json
```

Priten **146 teste OK**. Verifikimi i plotë kontrollon 412 skedarë të mbrojtur, tre fituesit dhe 171 kandidatët historikë: 177 thirrje ESA, pa optimizim. Për kontrollin më të shkurtër hiqe `--all-runs`; ai bën vetëm 6 thirrje. `passed: true` dhe lista `errors: []` tregojnë sukses.

| Instanca | Fitness i pandryshuar |
|---|---:|
| Beginner | -0.14285714285714285 |
| Intermediate | -1.7233789411064842 |
| Hard | -1.3723973825104105 |

CLI-ja e vjetër vazhdon të punojë, për shembull:

```powershell
conda run -n interferometric-mission python main.py --instance hard --evaluate --chromosome evidence/phase7/best/hard.best.json --report results/phase8-hard-recheck.json
```

## 5. Rigjenero tabelat dhe grafikët pa kërkim të ri

```powershell
conda run -n interferometric-mission python -m src.final_analysis --output results/phase8-analysis --plots
```

Dalja përmban 7 tabela në CSV/JSON, `provenance.json` dhe 16 grafikë në PNG/SVG. Komanda refuzon një folder rezultatesh që ekziston: për përsëritje përdor, për shembull, `results/phase8-analysis-2`. Mos e drejto daljen te `evidence/phase7`. Fontet dhe byte-t e figurave mund të ndryshojnë ndërmjet platformave; numrat e tabelave duhet të përputhen.

Studimi i vogël sintetik është opsional për laptopin; të dhënat e tij janë tashmë në paketë:

```powershell
conda run -n interferometric-mission python -m src.overhead_study --output results/phase8-overhead
```

Ai nuk vlerëson ESA-n dhe nuk përdor GPU. Kohët do të varen nga laptopi; në Windows peak RSS shënohet `null`, sepse `resource` është API Unix. Kjo nuk është dështim.

## 6. Kontrolli përfundimtar lokal

```powershell
git status --short --branch
git -C "$phase7" status --short --branch
```

Rezultatet e reja te `results/` janë të injoruara nga Git. Faza 7 ruan gjendjen e mëparshme. Paketa nuk bën push; publikimi në GitHub mund të shqyrtohet pas këtij verifikimi në laptopin tënd. Kontrolli i integrimit të dorëzimit është kryer me Git real në Linux, përfshirë skedarë staged/untracked; hapat e rinj në Windows duhen ekzekutuar ende nga ti.
