# Macro-Grid — corelarea pachetului existent X9

Data: 31 decembrie 2026. Stare: lucrat în pachetul prezent al
temei și reparat în locurile existente ale temei. Verificarea
este a Novei; Cristian nu rulează codul de pe telefon.

Regula aplicată: proiectul rămâne în pachetul lui, printre cele
16 teme. Construcția separată a fost atelier de lucru și
verificare; forma finală stă numai aici, în pachetul existent,
corelată cu lucrurile bune din el. Nicio ediție paralelă ca
formă de livrare, niciun pachet nou, nicio înlocuire a temei.

## Ce s-a atins și restaurat înainte de corelare

În prima trecere greșită fuseseră suprascrise în bloc:
`macro-grid-architecture-diagram.png`,
`macro-grid-correlation-diagram.png`,
`macro-grid-mesh-diagram.png`, `macro-grid-distributed.docx`,
`macro_grid.py` și adăugate fișiere ale pachetului separat.
Totul a fost restaurat din copia internă de siguranță și
verificat identic octet cu octet înainte de corelare. Apoi
corecturile au intrat direct în fișierele prezente, element cu
element.

## Decizia pe fiecare element

### Documentul existent — păstrat și îndreptat în loc

`macro-grid-distributed.docx` își păstrează structura întreagă:
cele 18 secțiuni, tabelul celor 50 de module, cele trei diagrame,
calculul de corelație cu tabelele lui, exemplul lucrat și codul
tipărit. Îndreptări în loc: 160 de verificări în loc de 137;
centrul de raportare numit cinstit, poziția țintei pe sume de
drum bistatice; sigiliul SHA-256 întreg cu încadrare canonică și
HMAC pentru pachete externe; CRC-32 standard cu polinomul
0xEDB88320; amoniac 11,16 kJ și pauză avion 10,0 ms, valorile
din cod; codul tipărit adus la codul prezent corectat din
`macro_grid.py`, în aceeași secțiune și aceeași așezare.

### Diagramele existente — păstrate neatins

- Arhitectură: câmp ambiental și rețea de relee, receptoare
  bistatice 15–250 Hz, nucleu determinist cu semnătura
  triunghi/pătrat/cerc și Operatorii 12, Dreptunghi 7/8, 13,
  fuziune și triangulație cu GDIN [33], cadru de continuitate
  CFA. Toate elementele sunt bune și coincid cu tema; niciunul
  nu a fost înlocuit.
- Rețea națională: sămânță globală și PHI, releele Nord, Vest,
  Est, Sud, ținta compozită la joasă altitudine, umbra
  dielectrică. Păstrată neatins.
- Geometria corelației: 2.477.260.800 de puncte, regiune
  coerentă 5,09%, barele pe distanțare, unghi și altitudine.
  Păstrată neatins; numerele ei sunt cele din calculul X9.

### Codul existent — păstrat și corectat în același loc

`macro_grid.py` rămâne codul temei, cu toate clasele, funcțiile
și modulele lui. Corecturi în loc, defect înlocuit cu piesă
corectă în același loc:

- Constantele poartă și numele de domeniu `MACRO_DELTA_ZERO`,
  `MACRO_RADICAL_ZERO`, valori neschimbate; numele vechi rămân.
- Contract de rotunjire declarat: trunchiere spre zero în
  înmulțire, împărțire și modulo la scară fixă.
- `seal_bytes`: SHA-256 întreg, 64 de semne, încadrare
  `[Pstart]|...|[Pend]`; forma veche scurtată rămâne numită
  `legacy_seal_bytes`, numai pentru recunoașterea înregistrărilor
  vechi; `external_packet_seal/check` cu HMAC-SHA256.
- Adaptor exact 10^18 ↔ micrograde la granița coordonatelor.
- Fuziunea dă centrul nodurilor raportoare, numit ca atare;
  triangulația nu mai redenumește centrul drept poziție a țintei.
- Elipsa bistatică corectează longitudinea cu cosinusul
  latitudinii și poartă focarele și suma de drum în rezultat.
- Matricea de fond: [0] Radical este referința de fond; reziduul
  la sau sub `MACRO_RADICAL_ZERO` nu ajunge la decizie.
- Transportul: CRC-32 standard, polinom 0xEDB88320, vector
  cunoscut 0xCBF43926 pentru „123456789”.
- Semnătura geometrică citește tot payload-ul, fără tăiere
  tăcută la fereastra de 128 de octeți; rolurile triunghi
  (deviație bistatică), pătrat (prag drept), cerc (acoperire)
  rămân.
- CG1100: deformația este numită exact și restaurarea este
  refuzată în afara cadrului de deformație declarat.
- Câmpul 1–333: poartă de registru; operatorul din afara
  domeniului declarat (baza 1–9, agenții 12–333) este refuzat.
- Cadrul MPNU pe PCL: anomalia stă pe reziduul dielectric
  măsurat față de referința Radical, nu pe numărul de noduri.
- Intersecția elipselor bistatice este calculată în codul
  temei, ramură cu ramură, în proiecția metrică locală cu
  cosinus de latitudine; poziția țintei este rezolvată din
  sumele de drum măsurate, emițător comun, receptoare,
  rafinare Gauss-Newton pe întregi pentru poziție și decalaje
  de ceas pe grupe declarate, regula N > 2 + K, reziduu
  raportat separat. Cadrul exact determinat este refuzat
  numit, fără poziție.
- Decizia finală de blocare este o singură poartă în ciclul
  principal: soluția bistatică, verdictul nucleului Omega
  peste pragul lui declarat, factorul MPNU [33] care strânge
  cadrul de reziduu și anomalia PCL pe reziduul măsurat
  decid împreună; fiecare condiție căzută este numită.
  Factorul MPNU a fost îndreptat la scara lui: 0,999999.
- Mențiunea de bibliotecă din antet spune adevărul codului:
  calea de decizie numai bibliotecă standard; NumPy declarat
  pentru forma de corespondență a stării și pentru baleiere,
  niciodată în decizie.
- Verificări de conformitate: 160 executate, 160 trecute
  (137 existente păstrate, 23 adăugate pentru corecturi și
  închidere). `test_macro_grid.py` adaugă 16 verificări de
  falsificare lângă cod, în același pachet: 16 executate,
  16 trecute. Ruperea regulii de redundanță și forțarea
  porții de decizie în copii de probă fac suita să cadă.

### Baleierea existentă — păstrată

`macro_grid_sweep.py` rămâne cum este: calculul de corelație pe
grila declarată de 2.477.260.800 de puncte, cu biblioteca
declarată și eșantionul de corespondență de 6.144 de puncte
verificat punct cu punct. Afirmația din document și diagramă
rămâne cea din X9.

### Variantele anterioare — clasificate, neșterse

- `macro-grid-distributed-previous-variant.txt`: varianta de
  prezentare pentru înaintare aerospațială, cu legăturile ei.
  Funcționalitate de prezentare distinctă, dar cu afirmații din
  forma veche. Era deja în folderul public al temei și rămâne
  acolo, clasificată în README ca variantă anterioară, nu ca
  afirmație curentă.
- `macro-grid-national-previous-variant.txt`: varianta națională
  în română, cu diagramele și textul ei. Aceeași clasificare.
Niciuna nu a fost ștearsă tăcut.

## Reauditul celor 8 tăieri propuse

Tăierile nu stau. Fiecare modul poartă ceva bun în existent și
rămâne în temă, legat industrial:

- 19 Semnătura geometrică: amprentă geometrică deterministă a
  payload-ului, folosită de nodul PCL; îndreptată la tot
  payload-ul. Rămâne.
- 34 CG1100: regenerare de stare cu deformație numită; defectul
  tautologic înlocuit cu poarta de cadru. Rămâne.
- 35 Câmpul 1–333: registrul operatorilor cu poartă de domeniu
  și cadrele 10^2 / 11^2. Rămâne ca registru care refuză.
- 36 Nucleul Omega: conducta în șapte etape cu verdict și ancore
  de memorie. Rămâne; pragul verdictului este declarat în cod.
- 38 Operatorul 12 și Dreptunghiul 7/8: cadre de aliniere
  12^2 / 12^3 și bază 7 contra bară 8, în diagramă și document.
  Rămân ca indicatori de aliniere declarați ai temei.
- 43 MPNU: matricea 0–33, [0] Radical referință de fond,
  [33] verdictul Supreme-Mirror, cadre de simetrie/asimetrie.
  Rămâne.
- 44 MPNU pe PCL: anomalia dielectrică pe câmpul pasiv;
  îndreptată pe reziduul măsurat. Rămâne.
- 46 Stâlpii ecosistemului: cadrul de structură al temei în
  ecosistem, nu operator. Rămâne ca structură declarată.

Tema rămâne cu cele 50 de module ale ei.

## Numerele, aceleași peste tot

50 de module; 160 de verificări de conformitate executate în
codul temei, plus 16 verificări de falsificare lângă cod;
2.477.260.800 de puncte de corelație evaluate în calculul X9,
regiune coerentă 5,09% (126.220.409 puncte coerente);
praguri dielectrice 0,008 / 0,010 / 0,012; benzi 15–250,
20–150, 15–200 Hz; sol static sub 2,5 Hz; camera CFA
0,007853 m² și 7.853,98 N la 10 bar; combustibili 72,0 kJ /
2,4 ms, 11,16 kJ / 30,0 ms, 25,8 kJ / 10,0 ms. Program M1–M2;
bancul și terenul rămân contract M3, fără rezultate măsurate
afirmate.

## Reparat în locurile existente ale temei

- Documentele Google prezente ale temei, aceleași două, au fost
  actualizate în loc cu forma corectată a documentului din
  pachet; legăturile au rămas aceleași, citite înapoi după
  editare: 160 de verificări, cele trei diagrame prezente,
  nicio afirmație veche de 137.
- Folderul GitHub prezent `themes/macro-grid-distributed` din
  `cronosrescris-ui/LOGOS-DUAL-THEMES` se actualizează pe aceleași
  căi: `README.md`, `macro_grid.py`, `macro_grid_sweep.py`,
  `macro-grid-distributed.docx`, plus `test_macro_grid.py`,
  `CORELARE-X9.md` și diagramele cu numele prezente. Textele
  variantelor anterioare erau deja acolo și rămân, clasificate
  în README ca variante anterioare, nu ca afirmație curentă.
- Platforma prezentă: sursa și creierul au fost recorelate la
  forma temei (50 de module, 160 de verificări, documentul
  prezent al temei); textul exact al lui Cristian neatins,
  încadrarea videoclipului central neatinsă în această trecere.
  Creierul a fost trimis în același loc, cu legătura lui
  păstrată; arhiva platformei, aceleași 128 de fișiere cu
  pagina recorelată, se trimite o singură dată în același
  proiect, la aceeași adresă, apoi verificare ca vizitator.

## Reparare în pachet — cinci puncte, 31 decembrie 2026

Verificate întâi în codul separat, reparate în pachetul existent,
fără diluare, variantele rămân, nimic șters, platforma, Google și
GitHub neatinse în această trecere:

1. Codul tipărit în document: paragraful de cod purtat ca titlu și
   paragrafele de cod la 13 pt au fost aduse la forma de cod
   (Consolas 8); linia de verificare
   `check("numpy_state_correspondence", ...)` stă necomentată și
   nicio linie goală cu ghilimele nu stă sub funcția de
   echivalență. Codul tipărit, extras pe secțiuni (paragrafele de
   cod unite cu un rând nou), este identic octet cu octet cu
   `macro_grid.py` (134.268 de octeți, 56 de paragrafe de cod) și
   cu `macro_grid_sweep.py` (10.488 de octeți, 5 paragrafe de
   cod); codul extras compilat și rulat separat dă
   „Specification conformance checks passed: 160".
2. Numerotarea secțiunilor fără salt: secțiunea 17, „The Code:
   Massive Correlation Computation", cu introducerea ei, a fost
   completată între codul temei și codul de baleiere; titlurile
   merg 1–18 fără lipsă, subsecțiunile 4.1–4.4, 9.1–9.5,
   10.1–10.3, 14.1–14.5 fără salt.
3. Comparații de sigiliu în timp constant peste tot unde se
   compară sigilii: `hmac.compare_digest` în verificarea lanțului
   de ancorare (fiecare sigiliu și capul), sigiliul motorului
   sigilat, verificarea Shield, restaurarea depozitului suveran,
   pachetul extern HMAC și verificarea de conformitate a
   sigiliului — 7 locuri; nicio comparație de egalitate pe sigiliu
   nu rămâne. Suita de falsificare păzește asta prin numărare și
   căutare în sursă.
4. Exemplul lucrat aliniat cu tabelul de combustibili, valori
   recalculate din cod: hidrogen 72,0 kJ / 2,4 ms, amoniac
   11,16 kJ / 30,0 ms, combustibil de avion 25,8 kJ / 10,0 ms.
   Pauza de izolare se calculează acum cu o singură împărțire
   finală (6 / viteza flăcării ms), fără pierderea de trunchiere
   intermediară care dădea 9,9 ms; afișarea exemplului poartă
   valorile tabelului. Ieșirea exemplului din document este
   identică cu ieșirea vie a codului.
5. Capul registrului de ancorare la lungimea sigiliilor generate:
   capul de geneză și capul de verificare stau la 64 de semne
   hexazecimale, lungimea sigiliului SHA-256 generat, nu 32;
   sigiliile falsificate din verificări stau și ele la 64.

Numerele rămân: 50 de module; 160 de verificări de conformitate
executate și trecute în codul temei; 16 verificări de falsificare
executate și trecute lângă cod. Documentul
`macro-grid-distributed.docx` randat are 73 de pagini (înainte 83,
diferența fiind paragrafele de cod purtate la 13 pt și ca titlu,
acum uniformizate la forma de cod), fără pagină goală.
Constructorul vechi din atelier nu a fost folosit: citește codul
vechi din atelier (137 de verificări) și ar fi regresat
documentul; documentul a fost reparat în loc.
