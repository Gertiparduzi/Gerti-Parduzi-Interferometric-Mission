# Kontrolli i dokumentimit të fazës 9

**Projekti** ESA SpOC-3 – Interferometric Mission, Gerti Parduzi, FIEK.  
**Baza** `feat/final-verification`, `d575db61ca881a571b3d9ac5ccb02a1e79aa36b6`.  
**Data** 5 dhjetor 2026.

| Kontrolli i kryer gjatë dokumentimit | Rezultati |
|---|---|
| Burimi | U lexuan implementimet e bazës, tre evaluatorët ESA, raportet historike dhe rezultatet e fazave 7–8. Raportet mbështetëse janë arkivuar në `docs/reports`. |
| Integriteti | U kontrolluan sërish SHA-256 për të 412 skedarët e mbrojtur dhe për 171 skedarët burimorë të ekzekutimeve. |
| Fituesit | Për secilin u krahasuan gjurma e vektorit, kromozomi i ekzekutimit burimor, vlerat e auditimit sipas ndërfaqes dhe sipas ESA-s, dhe fitness-i i nxjerrë nga numërimet për plan e epokë. |
| Analiza | Nga historikët u rigjeneruan 7 CSV, 8 JSON dhe 16 figura në secilin nga formatet PNG e SVG. Të gjitha tabelat CSV dhe përmbajtja e të 8 skedarëve JSON u përputhën me arkivin. Numëruesi regjistroi 171 ekzekutime, 1 182 000 thirrje historike dhe zero thirrje të reja ESA. |
| Statistikat | Minimumi, mesatarja, mediana dhe devijimi standard kampionor u rillogaritën në mënyrë të pavarur për të 59 grupet e tabelës përmbledhëse. Tabelat e konfirmimit përdorin vetëm grupin me 10 000 thirrje. |
| Word | Dokumenti ka 15 tabela, 6 figura shkencore, logon nga shablloni dhe 179 objekte matematike native OMML, prej tyre 15 ekuacione të veçuara. Përmbajtja është fushë Word e përditësueshme me dy nivele. |
| PDF | 24 faqe A4. U kontrollua paraqitja e të gjitha faqeve, numërimi, tabela e përmbajtjes me 44 lidhje, ekuacionet, titrat, kufijtë e tekstit dhe vlerat e plota të tre fituesve. |
| Markdown dhe README | U kontrolluan destinacionet e lidhjeve të brendshme, ankorat e përmbajtjes dhe ekzistenca e figurave. Çdo figurë e raportit ka edhe titër të dukshëm. Formulat janë në LaTeX për GitHub. |
| Git | Commit-i i dokumentimit prek vetëm README dhe `docs/`. Bundle-i vazhdon commit-in e fazës 8 dhe u importua në një kopje prove me Git. |

**Shtrirja e verifikimit.** Rezultatet e plota ESA për fituesit janë −0.14285714285714285, −1.7233789411064842 dhe −1.3723973825104105. Në fazën 9 u rilexuan evidencat dhe u riprodhua analiza pa optimizim ose rivlerësim orbital. Rezultati i 146 testeve në 57.874 s dhe auditimi me 177 thirrje në Windows janë konfirmimi lokal i raportuar nga studenti. Skedari i vjetër `user-reported-windows.json` i referohet fazës 7 me 126 teste. Ai ruhet si evidencë historike. Auditimi Linux i fazës 8, i arkivuar veçmas, mbështet të njëjtat rezultate për kandidatët.

**Përpara dorëzimit.** PDF-ja është versioni me faqosje të kontrolluar. Paraqitja pas hapjes ose redaktimit në Microsoft Word varet nga fontet dhe versioni lokal. Rishikimi në Word për Windows dhe kontrolli pas publikimit në GitHub mbeten te studenti. Rezultatet janë përshkruese për tri përsëritjet e konfirmimit. Vetëm për Beginner është provuar optimumi i modelit diskret.
