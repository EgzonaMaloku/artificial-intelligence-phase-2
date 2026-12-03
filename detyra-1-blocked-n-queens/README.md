# Detyra 1 - Blocked N-Queens me A*

## Problemi

Sipas [përshkrimit të ASP Competition](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml):
jepet një tabelë NxN ku disa qeliza janë të bllokuara. Duhet të vendosen N mbretëresha
vetëm në qelizat jo të bllokuara, ashtu që asnjë çift të mos jetë në të njëjtin rresht,
kolonë apo diagonale.

Hyrja është në formatin ASP (1-indexed):

```
num(1). num(2). num(3). num(4).
block(1,1). block(2,2). block(4,3).
```

Dalja është një bashkësi `queen(i,j)`. Për shembullin e mësipërm:
`queen(1,3). queen(2,1). queen(3,4). queen(4,2).`

## Struktura

```
detyra-1-blocked-n-queens/
  blocked_queens.py       modeli i problemit, heuristikat (kërkesa 2 dhe 3), A* (kërkesa 1)
  main.py                 zgjidh një instancë, ose krahason heuristikat (--experiments)
  results.md              rezultatet e eksperimenteve
  instances/              instanca në formatin ASP (shembulli i detyrës, 8x8, 12x12, një pa zgjidhje)
```

## Si ekzekutohet

Kërkohet Python 3.8 ose më i ri, pa paketa shtesë.

```
python main.py instances/example.lp
python main.py instances/blocked_8x8.lp --heuristic all
python main.py -n 8 --block 1,1 2,2 4,3 --heuristic admissible --all
python main.py --experiments
```

Opsionet e `main.py`: `--heuristic remaining|critical_rows|lost_cells|admissible|all`,
`--tie-breaker <heuristike>`, `--all` (të gjitha zgjidhjet), `--max-expansions N`.

## Kërkesa 1: A*

**Hapësira e gjendjeve.** Një gjendje `s` është vendosja e mbretëreshave në rreshtat
`0..k-1`, p.sh. `(2, 0)` do të thotë mbretëresha në rreshtin 1 kolona 3 dhe rreshtin 2
kolona 1. Gjendja fillestare është `()`.

**Veprimet.** Vendos një mbretëreshë në rreshtin e ardhshëm `k`, në një kolonë që nuk
është e bllokuar dhe nuk sulmohet nga mbretëreshat e vendosura. Çdo veprim kushton 1.

**Qëllimi.** `k = N`. Meqë në çdo rresht vendoset saktësisht një mbretëreshë, një gjendje
qëllim është gjithmonë zgjidhje.

**A\*.** `f(s) = g(s) + h(s)`, ku `g(s) = k`. Frontier-i është një heap i renditur sipas
`(f, -g, heuristika dytësore, radha e gjenerimit)`: kur `f` është e barabartë, zgjidhet
gjendja më e thellë. Një gjendje me `h = inf` nuk futet në frontier, sepse nga ajo nuk
arrihet qëllimi. Hapësira është pemë (çdo gjendje ka një prind), prandaj nuk nevojitet
lista e mbyllur.

Kostoja e vërtetë nga një gjendje `s` me `k` mbretëresha është:

```
h*(s) = N - k   nëse s mund të plotësohet në zgjidhje
h*(s) = inf     përndryshe
```

## Kërkesa 2: tri heuristikat

Në formulat më poshtë, `R` janë rreshtat pa mbretëreshë dhe `avail(r)` janë kolonat në
rreshtin `r` që nuk janë të bllokuara dhe nuk sulmohen.

| | Formula | Ideja | Admissible? |
|---|---|---|---|
| h1 `remaining` | `N - k` | sa mbretëresha kanë mbetur | Po, `h1 = h*` për gjendjet e zgjidhshme |
| h2 `critical_rows` | `N - k + #{r in R : \|avail(r)\| <= 1}` | rreshtat me 0 ose 1 opsion janë aty ku kërkimi dështon | Jo |
| h3 `lost_cells` | `N - k + ceil(L / N)`, `L = Σ (N - \|avail(r)\|)` | sa rreshta të plota zënë qelizat e humbura (të bllokuara ose të sulmuara) | Jo |

**h1.** `f = k + (N - k) = N` për çdo gjendje, pra heuristika nuk i dallon gjendjet.
A\* drejtohet vetëm nga rregulli i barazimit (më e thella e para), që e bën kërkim në
thellësi të verbër.

**h2.** Nuk është admissible. Në tabelën klasike 4x4, pas `queen(1,2)` rreshti 2 ka vetëm
kolonën 4, por gjendja plotësohet në zgjidhjen `(2,4,1,3)`. Aty `h* = 3` ndërsa `h2 = 4`.
Megjithatë i shtyn më vonë gjendjet e rrezikshme, dhe një rresht me 0 opsione tregon me siguri një gjendje
pa zgjidhje.

**h3.** Nuk është admissible. Në shembullin e detyrës, në gjendjen fillestare `h* = 4`,
ndërsa tre qelizat e bllokuara japin `h3 = 5`. Qelizat e humbura nuk e
zgjasin rrugën deri te zgjidhja; e bëjnë vetëm më të vështirë gjetjen e saj.

### Rezultatet

Tabela e plotë është në [results.md](results.md) (`python main.py --experiments`, seed 7,
kufi 200 000 nyje). Disa rreshta, numri i nyjeve të zgjeruara deri te zgjidhja e parë:

| Instanca | N | X | h1 | h2 | h3 | h_adm |
|---|---|---|---|---|---|---|
| example (detyra) | 4 | 3 | 7 | 5 | 7 | 5 |
| unsat_4x4 (pa zgjidhje) | 4 | 2 | 9 | 9 | 9 | 5 |
| classic_8x8 | 8 | 0 | 113 | 233 | 32 | 41 |
| blocked_12x12 | 12 | 18 | 516 | 20 726 | 459 | 162 |
| random_12_10% | 12 | 14 | 241 | 29 987 | 185 | 61 |
| random_14_10% | 14 | 20 | 3 169 | > 200 000 | 975 | 762 |
| random_14_20% | 14 | 39 | 389 | 141 655 | 898 | 120 |

Për të gjitha zgjidhjet (N <= 10), h1, h2 dhe h3 zgjerojnë saktësisht të njëjtin numër
nyjesh, p.sh. 1 965 në 8x8 klasik, ndërsa h_adm zgjeron 945. Në 10x10 me 10% qeliza
të bllokuara raporti është 16 226 kundrejt 6 295.

Çfarë tregojnë rezultatet:

- **h1** gjen zgjidhje, por vetëm falë rregullit të barazimit; vetë heuristika nuk
  kontribuon asgjë.
- **h2** është më e keqja. Sa më shumë mbretëresha vendosen, aq më shumë rreshta mbeten
  me një opsion, pra h2 rritet me thellësinë. A\* i preferon gjendjet e cekëta dhe
  kërkimi kthehet në kërkim në gjerësi: në 14x14 nuk gjen zgjidhje brenda 200 000
  nyjeve, ndërsa h1 e gjen pas 3 169.
- **h3** ndonjëherë është më e mira (8x8 klasik, 10x10 dhe 8x8 me 20% bllokim), sepse
  kur mbushet një rresht, humbjet e tij dalin nga shuma. Por nuk është e qëndrueshme:
  në 14x14 me 20% zgjeron më shumë nyje se h1.
- Kur kërkohen të gjitha zgjidhjet, asnjëra nga h1-h3 nuk kursen asgjë, sepse çdo
  gjendje duhet zgjeruar sido që të renditet. Kursen vetëm një heuristikë që i pret
  gjendjet pa zgjidhje.

## Kërkesa 3: heuristika admissible

Nga kërkesa 2 dalin tri përfundime:

1. Sa i përket gjatësisë së rrugës, h1 është e saktë, por nuk e dallon një gjendje të
   mirë nga një e keqe, sepse të gjitha zgjidhjet kanë kosto N. E vetmja mënyrë që një
   heuristikë admissible të jetë më informuese se h1 është të dallojë gjendjet pa
   zgjidhje, ku `h* = inf`.
2. h2 dhe h3 mbivlerësojnë sepse ndëshkojnë gjendje që janë të vështira, jo të pamundura.
   Kjo i bën të paqëndrueshme (h2 shpërthen, h3 herë fiton e herë humbet). Pjesa e
   informacionit të tyre që është e sigurt është rasti ekstrem: rreshti me 0 opsione
   (nga h2) dhe mungesa e kolonave të lira (nga h3).
3. Në kërkimin e të gjitha zgjidhjeve, renditja nuk ndihmon fare; ndihmon vetëm prerja.

Propozimi:

```
h_adm(s) = inf     nëse ndonjë rresht r në R ka avail(r) bosh
h_adm(s) = inf     nëse |union e avail(r) për r në R| < |R|
h_adm(s) = N - k   përndryshe
```

Kushti i dytë është parimi i Dirichlet-it: çdo mbretëreshë e mbetur kërkon një kolonë
të vetën, prandaj nëse rreshtat e mbetur kanë së bashku më pak kolona të lira se sa
mbretëresha mungojnë, gjendja nuk ka zgjidhje. Për shembull, në tabelën 3x3 ku kolona 3
është e bllokuar në çdo rresht, asnjë rresht nuk është bosh, por kanë mbetur vetëm 2
kolona për 3 mbretëresha.

**Pse është admissible.** Nëse `s` ka zgjidhje, çdo rresht i mbetur ka të paktën një
kolonë të lirë dhe rreshtat e mbetur përdorin kolona të ndryshme, prandaj asnjë kusht
nuk plotësohet dhe `h_adm(s) = N - k = h*(s)`. Nëse `s` nuk ka zgjidhje, `h*(s) = inf`
dhe çdo vlerë është `<= h*(s)`. Pra `h_adm(s) <= h*(s)` për çdo `s`.

**Është edhe konsistente.** Pas vendosjes së një mbretëreshe në kolonën `c`, opsionet e
rreshtave të mbetur vetëm zvogëlohen dhe `c` del nga union-i. Prandaj një gjendje që ka
`h_adm = inf` i kalon këtë vlerë të gjithë pasardhësve. Kur të dyja vlerat janë të
fundme, `h_adm(s) = 1 + h_adm(s')`, dhe kur pasardhësi ka `inf` mosbarazimi
`h_adm(s) <= 1 + h_adm(s')` vlen gjithashtu.

**Pse është më e mirë se h1.** Gjendjet pa zgjidhje priten sapo gjenerohen, para se të
zgjerohen, dhe bashkë me to pritet e gjithë nën-pema e tyre. Në rezultate, h_adm ka
numrin më të vogël të nyjeve të zgjeruara në shumicën e instancave: 162 kundrejt 516
në 12x12, 120 kundrejt 389 në 14x14 me 20%. Te të gjitha zgjidhjet zgjeron 50-60% më
pak nyje se h1-h3, dhe në instancën pa zgjidhje vërteton mungesën e zgjidhjes me 5 nyje
në vend të 9.

Kostoja është koha për nyje: h_adm shqyrton të gjithë rreshtat e mbetur, prandaj në
instancat e vogla, në milisekonda, h1 mbetet më e shpejtë edhe pse zgjeron më shumë
nyje.

h2 mund të përdoret edhe si rregull barazimi (`--heuristic admissible --tie-breaker critical_rows`).
Kjo nuk e prish admissibility-n, sepse `f` llogaritet vetëm nga `h_adm`, por në
eksperimente ndryshimi është i papërfillshëm (p.sh. 56 kundrejt 61 nyjeve në
random_12_10%).
