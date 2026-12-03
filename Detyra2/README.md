# Detyra e dytë semestrale – Inteligjenca Artificiale

**Studentja:** Valëza Sutaj  
**Data e dorëzimit:** 03.12.2026

Kjo detyrë përmban katër probleme të zgjidhura me Python 3. Programet përdorin libraritë standarde të Python-it. Vetëm opsioni shtesë `--solve` te detyra SAT kërkon paketën `python-sat`.

## Ekzekutimi

Nga folderi `Detyra2`:

| Problemi | Komanda |
|---|---|
| Blocked N-Queens | `python blocked_nqueens.py` |
| SAT | `python sat_guests.py` |
| Killer Sudoku | `python killer_sudoku.py` |
| Torso Decompositions | `python torso_decomposition.py` |
| Torso – graf shtesë | `python torso_decomposition.py graph_example.gr --output torso_example_results.json` |

Rezultatet e testimit gjenden në `rezultatet.txt`. Për inputet që nuk janë dhënë në detyrë, janë përdorur shembuj të krijuar për testim.

## 1. Blocked N-Queens Problem

Qëllimi është vendosja e N mbretëreshave në një tabelë N × N, pa i vendosur në fushat e bllokuara dhe pa lejuar që dy mbretëresha të jenë në të njëjtin rresht, kolonë ose diagonale.

**Modelimi:** Një gjendje është një tuple me kolonat e mbretëreshave të vendosura, sipas radhës së rreshtave. Gjendja fillestare është `()`. Gjenerohen vetëm vendosjet e lejuara në rreshtin e ardhshëm. Gjendja përfundimtare ka N mbretëresha. Çdo vendosje ka kosto 1.

**A\*:** Përdoret një priority queue (`heapq`), ku prioriteti është `f(s) = g(s) + h(s)`. Këtu `g(s)` është numri i mbretëreshave të vendosura. Në rast të barazimit të f, zgjidhet gjendja me më shumë mbretëresha të vendosura.

### Tri heuristikat

- **H1 – Mbretëreshat e mbetura:** `h1(s) = N − g(s)`. Është admissible sepse duhen të paktën aq vendosje për të arritur zgjidhjen.
- **H2 – Penalizimi i rreshtave të kufizuar:** `h2(s) = N − g(s) + numri i rreshtave të mbetur me vetëm një kolonë të lejuar`. Nëse një rresht nuk ka asnjë mundësi, kthehet pafundësi. Kjo heuristikë nuk është admissible: një rresht me vetëm një mundësi ende kërkon vetëm një vendosje, por penalizimi e rrit vlerën.
- **H3 – Relaksimi SAT (admissible):** Për çdo rresht të mbetur ndërtohet lista e kolonave të lejuara. Kontrollohet nëse mund t'i caktohet secilit rresht një kolonë e ndryshme. Nëse po, `h3(s) = N − g(s)`; nëse jo, `h3(s) = ∞` dhe gjendja nuk zgjerohet.

### Lidhja e H3 me problemin SAT (#2)

Te problemi SAT i mysafirëve, çdo mysafir caktohet në saktësisht një tavolinë dhe kapaciteti kufizon numrin e mysafirëve në tavolinë. E njëjta ide përdoret për rreshtat dhe kolonat: çdo rresht i mbetur duhet të ketë saktësisht një mbretëreshë, ndërsa çdo kolonë mund të ketë më së shumti një.

Le të jetë `y[r,c]` variabla Boolean për vendosjen në rreshtin r dhe kolonën c. Formula e relaksuar është:

1. Për çdo rresht të mbetur, të paktën një nga `y[r,c]` për kolonat e lejuara është true (OR).
2. Për çdo dy kolona të ndryshme c, d në të njëjtin rresht: `¬y[r,c] ∨ ¬y[r,d]`.
3. Për çdo dy rreshta të ndryshëm r, q në të njëjtën kolonë: `¬y[r,c] ∨ ¬y[q,c]`.
4. Për fushat e palejuara: `¬y[r,c]`.

Nuk përfshihen konfliktet diagonale ndërmjet mbretëreshave ende të pavendosura (konfliktet me mbretëreshat tashmë të vendosura kontrollohen). Formula e relaksuar është e kënaqshme pikërisht kur ekziston një matching që mbulon të gjithë rreshtat e mbetur. Prandaj përdoret matching bipartit, një mënyrë e thjeshtë për të kontrolluar këtë formulë pa SAT solver shtesë.

Nëse relaksimi është UNSAT, as problemi i plotë nuk ka zgjidhje nga ajo gjendje, prandaj kostoja reale është ∞. Përndryshe, numri i mbretëreshave të mbetura është kufi i poshtëm i kostos. Kështu H3 nuk e mbivlerëson asnjëherë koston reale. H3 përmirëson kontrollin e H2 duke zbuluar edhe raste kur disa rreshta kanë mundësi veçmas, por nuk mund të marrin kolona të ndryshme.

### Rezultatet

Numri i gjendjeve të nxjerra nga radha e prioritetit, duke përfshirë zgjidhjen:

| Instanca | H1 | H2 | H3 |
|---|---:|---:|---:|
| N=4, shembulli zyrtar | 8 | 6 | 6 |
| N=8, 5 fusha të bllokuara | 57 | 149 | 27 |
| N=4, rast pa zgjidhje | 2 | 1 | 0 |

H3 vizitoi më pak gjendje në këto teste, por kontrolli i matching kërkon më shumë kohë për gjendje. Nuk do të thotë se H3 është gjithmonë më i shpejtë. H2 nuk dha gjithmonë përmirësim.

Programi pranon edhe instanca në formatin `num(1). ... block(1,1).`, me komandën `python blocked_nqueens.py blocked_example.lp`. Indekset në skedarin hyrës dhe në rezultat fillojnë nga 1.

## 2. SAT Problem – Vendosja e mysafirëve

Kemi 100 mysafirë dhe 10 tavolina, secila me 10 karrige. Le të jetë `x[i,t]` një variabël Boolean, që është true nëse mysafiri i ulet në tavolinën t. Kemi 100 × 10 = 1000 variabla kryesore.

### Formula

- **Një tavolinë për secilin mysafir:** Për çdo i, `(x[i,1] ∨ ... ∨ x[i,10])`. Për çdo çift tavolinash t < u, `(¬x[i,t] ∨ ¬x[i,u])`.
- **Kapaciteti:** Për çdo t, `AtMost10(x[1,t], ..., x[100,t])`. Me 100 mysafirë të vendosur në saktësisht një tavolinë, të 10 tavolinat duhet të mbushen me nga 10 persona.
- **Balanca gjinore:** Nëse B dhe G janë numrat e burrave dhe grave, atëherë `B + G = 10` dhe `|B − G| ≤ 3`. Kjo jep `4 ≤ B ≤ 6` dhe `4 ≤ G ≤ 6`. Mjafton të vendosim `AtMost6` për burrat dhe `AtMost6` për gratë në çdo tavolinë, duke pasur kapacitetin 10.
- **Çiftet që nuk ulen bashkë:** Për çdo çift (i,j) dhe tavolinë t: `(¬x[i,t] ∨ ¬x[j,t])`.
- **Çiftet që duhet të ulen bashkë:** Për çdo çift (i,j) dhe tavolinë t: `(¬x[i,t] ∨ x[j,t]) ∧ (x[i,t] ∨ ¬x[j,t])`.

Formula përfundimtare është konjunksioni (AND) i të gjitha klauzolave të mësipërme.

### Shndërrimi në CNF

`AtMostK(a1,...,am)` kodohet me një numërues sekuencial. Variabla ndihmëse `s[i,j]` përfaqëson arritjen e të paktën j vlerave true deri te literali i-të. Për të ndaluar më shumë se k vlera true, përdoren këto klauzola (ku indekset kanë kuptim):

- `¬a[i] ∨ s[i,1]`
- `¬s[i−1,j] ∨ s[i,j]`
- `¬a[i] ∨ ¬s[i−1,j−1] ∨ s[i,j]` për j ≥ 2
- `¬a[i] ∨ ¬s[i−1,k]`

Këto implikime janë të mjaftueshme për kodimin e kufirit. Në vend të shumë kombinimeve, përdoren O(m·k) variabla dhe klauzola. Programi gjeneron skedarin DIMACS `guests.cnf`.

### Rezultati

Për testim janë marrë 50 burra dhe 50 gra, 5 çifte që duhet të ndahen dhe 5 çifte që duhet të ulen bashkë. Formula ka **17 000 variabla** (1000 kryesore dhe 16 000 ndihmëse) dhe **38 310 klauzola**. Një model shembull u kontrollua në të gjitha klauzolat dhe në të gjitha kufizimet. Gjithashtu, formula u kontrollua në mënyrë të pavarur me Z3: rezultati ishte SAT (`sat_solver_test.txt`).

Programi normal kontrollon një model shembull, jo një kërkim automatik të uljes. Për të zgjidhur automatikisht edhe lista të tjera, ndryshohen `MEN`, `WOMEN`, `APART`, `TOGETHER` dhe përdoret:

```bash
python -m pip install python-sat
python sat_guests.py --solve
```

Ky opsion përdor Glucose3 për zgjidhjen e formulës; paketa nuk ishte në dispozicion në mjedisin e testimit. Kërkesa e detyrës është definimi i formulës SAT, ndaj gjenerimi dhe verifikimi i CNF funksionojnë edhe pa të.

## 3. Killer Sudoku – CSP

**Variablat:** 81 qeliza `X[r,c]`.

**Domeni:** Numrat nga 1 deri në 9.

**Kufizimet:** Të gjithë numrat janë të ndryshëm në secilin rresht, kolonë dhe bllok 3 × 3. Në secilin grup (cage), numrat janë gjithashtu të ndryshëm dhe shuma e tyre duhet të jetë e barabartë me shumën e dhënë.

**Algoritmi:** Për secilin cage, në fillim gjenerohen të gjitha permutimet pa përsëritje që japin shumën e kërkuar. Përdoret backtracking me MRV (Minimum Remaining Values), që zgjedh qelizën me më pak vlera të mundshme, dhe forward checking, që largon kombinimet në konflikt me vlerat e vendosura. Nëse një cage nuk ka më kombinime të mundshme, algoritmi kthehet prapa.

Te `CAGES` ruhet një shembull i krijuar për testim me 32 cages dhe pa numra të dhënë në tabelë. Koordinatat janë nga 1 deri në 9. Për verifikimin e unicitetit kërkohen deri në dy zgjidhje. Programi gjeti saktësisht një zgjidhje pas 1206 nyjeve; të gjitha shumat, rreshtat, kolonat dhe blloqet u verifikuan. Tabela e zgjidhur është te `rezultatet.txt`.

## 4. Torso Decompositions – Metaheuristics

Grafi është i padrejtuar dhe përfaqësohet me listën e fqinjëve për secilën nyje. Zgjidhja është një permutim `p` i n nyjeve dhe një prag t nga 0 deri në n−1. Vektori i vendimit është `[p1, ..., pn, t]`.

Sipas përshkrimit të ESA, nyjet eliminohen nga e majta në të djathtë. Para se të eliminohet një nyje, lidhen mes vete të gjithë fqinjët e saj të mbetur. Këto janë brinjët shtesë (fill edges). Për çdo pozicion ruhet numri i fqinjëve të mbetur në momentin e eliminimit.

**Objektivat:**

- Maksimizimi i madhësisë së torso-s: `size = n − t` (pra minimizimi i t).
- Minimizimi i gjerësisë: `width = max(degrees[t:])`.

Renditjet me gjerësi të plotë më të madhe se 500 nuk përdoren, sipas rregullit të vlerësimit të ESA.

**Gjendja fillestare:** Renditja min-degree: eliminohet çdo herë nyja me më pak fqinjë të mbetur.

**Fqinjësia:** Shkëmbehen dy nyje në pozicione të rastësishme të permutimit.

**Hill Climbing:** Pranon lëvizjen nëse funksioni i kostos përmirësohet ose mbetet i njëjtë.

**Simulated Annealing:** Pranon përmirësimet, por mund të pranojë edhe një zgjidhje më të keqe me probabilitet `exp((kosto_vjetër − kosto_re)/T)`. Temperatura T ulet me kalimin e iteracioneve.

Për të marrë kompromise të ndryshme përdoret kostoja `width + λ*t` me tri pesha (`1/n`, `5/n`, `20/n`). Për çdo renditje, programi kontrollon të gjitha pragjet t. Ruhet zgjidhja më e mirë për çdo t, pastaj hiqen zgjidhjet e dominuara. Rezultati është një përafrim i frontit Pareto, jo garanci e optimumit global. Nëse fronti ka mbi 20 pika, përzgjidhen deri në 20 sipas kufirit të ESA.

### Rezultatet

Në grafin ilustrues zyrtar (10 nyje, 9 brinjë), renditja e shembullit të ESA me t=6 dha gjerësi 2, siç pritej. Min-degree dhe dy metaheuristikat gjetën pikat (madhësia 10, gjerësia 1) dhe (madhësia 1, gjerësia 0).

Në grafin shtesë të krijuar për demonstrimin e përmirësimit (14 nyje, 22 brinjë), me seed 42 dhe 60 iteracione për secilën peshë:

| Gjerësia | Madhësia fillestare | Hill Climbing | Simulated Annealing |
|---:|---:|---:|---:|
| 4 | 14 | 14 | 14 |
| 3 | 4 | 6 | 6 |
| 2 | 3 | 5 | 5 |
| 1 | 2 | 2 | 3 |
| 0 | 1 | 1 | 1 |

Në këtë shembull, Simulated Annealing arriti torso me 3 nyje për gjerësi 1, ndërsa renditja fillestare kishte vetëm 2 nyje për atë gjerësi. Ky është një demonstrim i funksionimit, jo një krahasim statistikor i përgjithshëm.

Programi punon edhe me grafet zyrtare të ESA. Për shembull, për instancën e vogël të garës:

```bash
python torso_decomposition.py --download easy --iterations 60 --output esa_easy.json
```

Ose shkarko [easy.gr](https://api.optimize.esa.int/data/spoc3/torso/easy.gr) dhe përdor:

```bash
python torso_decomposition.py easy.gr --problem small-graph --output esa_easy.json
```

Për grafet e tjera mund të përdoren `--download medium` ose `--download hard`. Kur përcaktohet `--problem` ose `--download`, JSON-i prodhohet në formatin e dorëzimit të ESA. Grafet e mëdha mund të kërkojnë më shumë kohë; mund të ulet numri i iteracioneve për testim.

**Kufizimi i testimit:** Shkarkimi i grafit të garës nuk ishte i mundur në mjedisin e testimit. Prandaj rezultatet e raportuara janë vetëm për dy grafet e vogla, jo për benchmark-un e plotë të ESA.

## Referencat

- [Kërkesat e detyrës – Adrian Ymeri](https://github.com/adrianymeri/Artificial-Intelligence-2026/blob/main/Detyra2.md)
- [Blocked N-Queens – KU Leuven](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml)
- [Killer Sudoku – Sudoku.com](https://sudoku.com/killer)
- [Torso Decompositions – ESA SpOC3](https://github.com/esa/SpOC3/blob/main/Challenge%201%20Torso%20Decompositions/README.md)
