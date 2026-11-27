# Faza 8 — raporti teknik i dorëzimit

**Baza:** faza 7, commit `34f6364ca41ca04f05e82c0e2e6bfa14cb282e74`, tree `7fbdeebfa0863bc4e39aee7dfcff41e89a8557ac`. ZIP-i përfundimtar i fazës 7 dhe branch-i GitHub `feat/advanced-optimization` përputheshin në të 451 skedarët e gjurmuar. Faza 8 vazhdon në `feat/final-verification`, duke ruajtur historinë e mëparshme. Commit-i përfundimtar i dorëzimit jepet te `verification/manifest.json` brenda ZIP-it.

## Rezultati i verifikimit

- **126 testet ekzistuese kaluan para ndryshimeve; 146 teste kalojnë pas fazës 8**, përfshirë 20 teste të reja. Ekzekutimi i ri është Linux/Python 3.12.15.
- **412 skedarë të mbrojtur mbetën identikë në bytes**: evidenca e fazës 7, evaluatori dhe licencat ESA, konfigurimi dhe `environment.yml`.
- Të **171 kandidatët historikë** përputhen saktësisht me rivlerësimin direkt ESA. Tre fituesit përputhen edhe wrapper↔UDP↔vlerë e ruajtur.
- Kontrolli i plotë prodhoi **177 thirrje zyrtare verifikimi, zero thirrje optimizimi**. Testet kanë thirrjet e tyre të veçanta; këto nuk paraqiten si pjesë e këtij numërimi.

| Instanca | Fitness i pandryshuar | Dimensioni | Burimi i fituesit |
|---|---:|---:|---|
| Beginner | -0.14285714285714285 | 30 | SAGE, pilot, seed 22, B=1,500 |
| Intermediate | -1.7233789411064842 | 240 | STM local, extended, seed 606, B=50,000 |
| Hard | -1.3723973825104105 | 240 | STM local, extended, seed 505, B=50,000 |

SHA256-të e tre kromozomeve janë të njëjta me fazën 7. Raporti i hollësishëm është `evidence/phase8/verification/best-recheck.json`.

## Çfarë u auditua dhe çfarë u korrigjua

| Pjesa | Përfundimi / ndryshimi minimal |
|---|---|
| Evaluatori ESA | Burimet dhe licencat të pandryshuara. U kontrolluan formulimi −min, crop-i strikt, inflacioni i vetëm në epokat e mëvonshme, kuantizimi dhe hash-et. Nuk u ndryshua fitness-i. |
| Kromozomi dhe bounds | Layout me gjashtë blloqe komponentësh, 6N vlera reale finite, kufij pozicioni ±1 dhe shpejtësie ±10. Kodimi/dekodimi ekzistues u ruajt. |
| RS, GA, DE | Nuk u gjet tejkalim buxheti në rrugët e kontrolluara. Inicializimi dhe gjeneratat e pjesshme janë të numëruara. Elitat ripërdorin fitness-in; donorët DE janë të vlefshëm. Implementimet bazë nuk u rishkruan. |
| STM | SVD, transformimet dhe kufijtë e mbijetesës u kontrolluan. U korrigjua pranimi i listave që përzienin `bool` me numra, para konvertimit automatik NumPy. Nuk ndryshon llogaritja për inputet numerike të eksperimenteve. |
| Hibridi/local | Një buxhet i përbashkët mbulon GA, propozimet lokale dhe restart-et. Barazimet mund të pranohen si gjendje aktuale; fituesi global ruhet veçmas. |
| Përmbledhja statistikore | Më parë mund të bashkonte të njëjtin solver me buxhete/parametra/stage të ndryshëm. Tani i refuzon këto përzierje dhe seed-et e dyfishuara. Të dhënat historike nuk e kishin këtë problem. |
| CLI e baseline-it | Tani refuzon folderin që ka `metadata.json`, për të mos mbishkruar një studim ekzistues. |
| Grafikët e vjetër | Etiketat e fiksuara “10,000” dhe “101,202,303” zëvendësohen nga buxheti/seed-et reale, me kontroll të përputhjes. Figurat e arkivuara të fazës 7 mbeten të pandryshuara. |
| JSON dhe evidenca | Ngarkuesi i ri refuzon çelësa të dyfishtë, NaN/Infinity, vektorë të ndryshëm, histori jo konsistente, run-e të munguar dhe source mismatch. Çdo skedar shkruhet atomikisht nga `write_json`; çifti record/vector nuk është transaksion i përbashkët, ndaj kontrollohet në lexim. |
| Riprodhueshmëria | Fingerprint-et për 16 versione burimesh historike u gjetën të gjitha në Git. Eksporti i ri Linux ka marker-in `@EXPLICIT`; eksporti historik ruhet i pandryshuar. |
| Fundet e rreshtave në Git | `.gitattributes` çaktivizon konvertimin automatik LF/CRLF. Testi me `core.autocrlf=true` ruan byte-t e JSON, CSV dhe burimeve Python. |
| Integrimi | U ripërdor integruesi ekzistues me një parametër për branch-in burim. Hyrja e fazës 8 kontrollon HEAD-in e fazës 7 dhe krijon vetëm worktree/branch të ri. Testet me Git real ruajnë staged/untracked files dhe branch-et e mbrojtura. |

## Analiza dhe artefaktet

U analizuan **171 run-e historike**, gjithsej **1,182,000 vlerësime kërkimi**, në studime të ndara sipas buxhetit dhe seed-eve. Nuk u përsëritën optimizimet e shtrenjta. U përgatitën:

- 7 tabela CSV/JSON për çdo seed, statistikat, diferencat e çiftuara, ablacione, inicializimin, checkpoint-et dhe prefikset e run-eve të zgjatura.
- 16 grafikë në PNG dhe SVG, nga të dhënat reale, me shkallë të ndara sipas instancës.
- Analiza e nxjerrë nga kodi për kohën dhe memorien, me koston ESA të ndarë nga overhead-i i optimizuesit.
- Një studim i vogël shtesë për overhead: 48 procese, B=400, objektiv sintetik dhe STM identitet; 19,200 thirrje të lira sintetike, **0 ESA**. Kjo nuk paraqitet si eksperiment për cilësinë e zgjidhjeve.

STM local ka medianën më të mirë në konfirmimin Intermediate/Hard; SAGE është afër dhe ka best-in më të mirë të konfirmimit Intermediate. Me vetëm tri seed-e, nuk deklarohet epërsi statistikisht domethënëse mes tyre. Hard me 50,000 nuk përmirëson në mënyrë domethënëse best-in e confirmation: diferenca 2.22×10⁻¹⁶ është rrumbullakim. Brenda trajektoreve të zgjatura, prefiksi 10k→50k tregon përmirësim në 2/3 run-e Intermediate dhe 1/3 Hard; këto janë çiftime të sakta sipas të njëjtit seed/historik.

Për Beginner jepet prova e kufirit −1/7 nga maksimumi 21 diferenca për projeksion; kandidati e arrin në të tria epokat. Nuk pretendohet optimum global për dy instancat e tjera.

| Skedari / folderi | Përdorimi |
|---|---|
| `src/final_verification.py` | Një komandë për integritetin dhe fitness-in zyrtar |
| `src/final_analysis.py`, `src/final_plots.py` | Rigjenerimi i statistikave dhe figurave pa kërkim të ri |
| `src/overhead_study.py` | Studimi i vogël sintetik i kohës/RSS |
| `tools/check_source_provenance.py` | Përputhja e fingerprint-eve historike me Git |
| `evidence/phase8/analysis/` | 7 tabela CSV/JSON, provenance dhe 32 skedarë figurash |
| `evidence/phase8/verification/` | Teste, rivlerësime, mjedisi, kontrollet e integritetit |
| `docs/phase8-experiments.md` | Interpretimi i rezultateve dhe kufizimet e krahasimeve |
| `docs/phase8-complexity.md` | Derivimi i kompleksitetit kohor/hapësinor |
| `PHASE8_WINDOWS.md` | Integrimi dhe komandat PowerShell/PyCharm |

ZIP-i përmban projektin e plotë, `git/phase8.bundle`, udhëzuesin, këtë raport, manifestin dhe SHA256SUMS. Bundle-i ruan historinë; asnjë push, force push, reset destruktiv apo merge në main nuk u bë.

## Kufizimet që mbeten

Windows/Python 3.12.7 dhe 126 teste OK janë raportim i përdoruesit për **fazën 7**. Faza 8 është kontrolluar në Linux; verifikimi i ri në laptopin Windows mbetet për t'u ekzekutuar sipas udhëzuesit. Kohët Linux nuk janë premtim për laptopin. RSS historik është kumulativ, jo memorie e izoluar e çdo run-i.

Implementimet përdorin ide standarde algoritmike dhe kodin zyrtar ESA me atribuim të ruajtur. Nuk u mor kod nga projekte të studentëve të tjerë; pa i pasur ato projekte nuk mund të garantohet mungesa e çdo ngjashmërie. Kjo paketë është përgatitje teknike e verifikueshme, **jo dokumentim përfundimtar universitar, prezantim ose garanci note**.
