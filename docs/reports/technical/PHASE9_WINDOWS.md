# Vendosja e dokumentimit të fazës 9 në Windows

Përdore këtë udhëzues nga PowerShell ose nga terminali PowerShell i PyCharm. Paketa përmban një commit dokumentimi që vazhdon drejtpërdrejt fazën 8. Git e hap në një dosje të re të lidhur me repozitorin ekzistues. Kështu mund t’i krahasosh dokumentet edhe nëse ke ndryshime lokale te Phase8.

## 1. Gjej projektin dhe paketën

Nxirre përmbajtjen e ZIP-it në një dosje, p.sh. `Downloads\Faza9`. Skedari `phase9.bundle` ndodhet në rrënjë të paketës së nxjerrë. Rregullo vlerën e `$bundle` nëse e ke vendosur diku tjetër.

~~~powershell
$phase8 = 'C:\Users\vesa-\PycharmProjects\Interferometric-Mission-Phase8'
$phase9 = 'C:\Users\vesa-\PycharmProjects\Interferometric-Mission-Phase9'
$bundle = "$env:USERPROFILE\Downloads\Faza9\phase9.bundle"
$base = 'd575db61ca881a571b3d9ac5ccb02a1e79aa36b6'
git -C "$phase8" status --short --branch
git -C "$phase8" log -1 --oneline
git -C "$phase8" worktree list
~~~

## 2. Verifiko bazën dhe importo commit-in në një worktree

Ekzekuto bllokun në të njëjtën dritare. Ai kontrollon parakushtin e bundle-it, prindin dhe fushën e ndryshimeve. Nëse dosja ose branch-i ekziston, `git worktree add -b` ndalon. Përdor `git worktree list` për të gjetur një import të mëparshëm. Kur dëshiron një kopje të dytë të ndarë, zgjidh një emër të lirë si për dosjen, ashtu edhe për branch-in.

~~~powershell
if (!(Test-Path -LiteralPath $bundle -PathType Leaf)) { throw 'Kontrollo rrugën e bundle-it.' }
git -C "$phase8" cat-file -e "$base^{commit}"
if ($LASTEXITCODE -ne 0) { throw 'Në këtë repozitor mungon commit-i i fazës 8.' }

git -C "$phase8" bundle verify "$bundle"
if ($LASTEXITCODE -ne 0) { throw 'Verifikimi i bundle-it dështoi.' }

git -C "$phase8" fetch "$bundle" refs/heads/docs/academic-report
if ($LASTEXITCODE -ne 0) { throw 'Importimi i objekteve Git dështoi.' }
$tip = (git -C "$phase8" rev-parse FETCH_HEAD).Trim()
$parent = (git -C "$phase8" rev-parse "$tip^").Trim()
if ($parent -ne $base) { throw 'Prindi i commit-it nuk përputhet me fazën 8.' }
$files = @(git -C "$phase8" diff --name-only "$base" "$tip")
if ($LASTEXITCODE -ne 0) { throw 'Krahasimi Git dështoi.' }
if ($files | Where-Object { $_ -ne 'README.md' -and $_ -notlike 'docs/*' }) {
    throw 'Paketa përmban ndryshime jashtë dokumentimit.'
}
$files
git -C "$phase8" worktree add -b docs/academic-report "$phase9" "$tip"
if ($LASTEXITCODE -ne 0) { throw 'Kontrollo dosjen dhe branch-in me git worktree list.' }
git -C "$phase9" status --short --branch
git -C "$phase9" log -2 --oneline
~~~

Nëse `cat-file` raporton se mungon commit-i, kontrollo së pari adresën me `git -C "$phase8" remote -v`. Kur `origin` i përket këtij projekti dhe ke qasje në GitHub, merr referencën me `git -C "$phase8" fetch origin feat/final-verification` dhe përsërit kontrollin. Një HEAD lokal më i ri se baza nuk pengon rishikimin në dosjen e re. Për të parë dokumente të ndryshuara lokalisht pas fazës 8, përdor `git -C "$phase8" diff "$base" -- README.md docs` dhe `git -C "$phase8" status --short` para se të vendosësh për integrimin e tyre.

## 3. Rishiko në PyCharm dhe Word

1. Në PyCharm zgjidh **File → Open** dhe hap dosjen `Interferometric-Mission-Phase9`. Për lexim të dokumenteve mjafton dosja. Për ekzekutimin e projektit zgjidh mjedisin ekzistues Conda `interferometric-mission`.
2. Hap `docs\Dokumentimi.pdf` për paraqitjen e verifikuar për printim. Në Word hap `docs\Dokumentimi.docx`. Kliko mbi një formulë për ta redaktuar. Pas ndryshimit të tekstit përditëso përmbajtjen me klik të djathtë → **Update Field → Update entire table**. Fontet e përdorura në eksport janë Liberation Sans dhe Liberation Serif. Word mund të përdorë zëvendësues kur ato mungojnë.
3. Lexo `docs\Dokumentimi.md` me figurat në `docs\figures` dhe hap README nga rrënja e projektit. Udhëzuesit e mëparshëm dhe raportet historike janë te `docs\reports`.
4. Nëse dëshiron të ripërsëritësh verifikimin e kodit në Windows, ndiq komandat e README. Përdor një dosje të re për rezultatet. Pjesa e dokumentimit mund të rishikohet pa kryer kërkim orbital.

Pas rishikimit në Windows, vendos se cilat ndryshime dëshiron të publikosh dhe në cilin branch. Për dorëzimin në Google Form përdoret URL-ja e plotë e repozitorit: https://github.com/Gertiparduzi/Gerti-Parduzi-Interferometric-Mission. Kontrollo që dokumentimi të jetë i dukshëm për profesorin në branch-in e zgjedhur për dorëzim.
