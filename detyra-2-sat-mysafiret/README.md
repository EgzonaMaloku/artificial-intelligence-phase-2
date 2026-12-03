# Detyra 2 - SAT: ulja e mysafirëve në tavolina

## Problemi

100 mysafirë duhet të ulen në 10 tavolina me nga 10 karriga, ashtu që:

- çiftet nga lista e konflikteve, p.sh. (M1, M5), të mos ulen në të njëjtën tavolinë;
- çiftet nga lista "bashkë" të ulen në të njëjtën tavolinë;
- në çdo tavolinë dallimi mes numrit të meshkujve dhe femrave të jetë së shumti ±3.


## Formula SAT

Shënime: `G = {1..100}` mysafirët, `T = {1..10}` tavolinat, `M ⊆ G` meshkujt, `F ⊆ G`
femrat, `K` lista e konflikteve, `B` lista "bashkë".

**Variablat.** Për çdo mysafir `g` dhe tavolinë `t`:

```
x(g,t) = 1  ⇔  mysafiri g ulet në tavolinën t          (100 · 10 = 1000 variabla)
```

**1. Çdo mysafir ulet në të paktën një tavolinë**

```
∀g ∈ G:   x(g,1) ∨ x(g,2) ∨ ... ∨ x(g,10)
```

**2. Çdo mysafir ulet në të shumtën një tavolinë**

```
∀g ∈ G, ∀t < t':   ¬x(g,t) ∨ ¬x(g,t')
```

**3. Çdo tavolinë ka të shumtën 10 mysafirë**

```
∀t ∈ T:   Σ_g x(g,t) ≤ 10
```

Mjafton "të shumtën": 100 mysafirë, secili në saktësisht një tavolinë (1 dhe 2), dhe
10 tavolina me ≤ 10, japin domosdoshmërisht saktësisht 10 në çdo tavolinë.

**4. Gjinia: dallimi ≤ ±3**

Në një tavolinë me 10 vende, me `m` meshkuj dhe `10 - m` femra, kushti
`|m - (10 - m)| ≤ 3` jep `|2m - 10| ≤ 3`, pra `m ∈ {4, 5, 6}`. Meqë dallimi është gjithmonë
çift, ±3 në praktikë do të thotë ±2. Kushti shkruhet si dy kufizime "të shumtën":

```
∀t ∈ T:   Σ_{g ∈ M} x(g,t) ≤ 6     dhe     Σ_{g ∈ F} x(g,t) ≤ 6
```

(të shumtën 6 femra = të paktën 4 meshkuj).

**5. Konfliktet**

```
∀(a,b) ∈ K, ∀t ∈ T:   ¬x(a,t) ∨ ¬x(b,t)
```

**6. Duhet të ulen bashkë**

```
∀(a,b) ∈ B, ∀t ∈ T:   x(a,t) ↔ x(b,t)   =   (¬x(a,t) ∨ x(b,t)) ∧ (x(a,t) ∨ ¬x(b,t))
```

Kalimtaria del vetvetiu: nëse (a,b) dhe (b,c) janë në B, atëherë a, b, c ulen bashkë.

**7. Thyerja e simetrisë**

```
x(1,1)
```

Tavolinat janë të njëjta, prandaj çdo zgjidhje ka 10! kopje që ndryshojnë vetëm në
numrin e tavolinës. Fiksimi i mysafirit të parë në tavolinën 1 nuk humb asnjë zgjidhje.
Pa këtë fiksim, kur instanca nuk ka zgjidhje, solver-i do t'i provonte të gjitha këto
kopje para se ta vërtetonte.

**Formula e plotë** është konjunksioni i 1-7. Kushtet 3 dhe 4 nuk janë klauzola
drejtpërdrejt, prandaj kodohen në CNF si më poshtë.

### Kodimi i "të shumtën k" në CNF

Për `x_1 + ... + x_n ≤ k` përdoret numëruesi sekuencial (Sinz, 2005). Për çdo
`i < n` dhe `j ≤ k` shtohet variabla ndihmëse `s(i,j)`, që do të thotë "të paktën `j`
nga `x_1..x_i` janë të vërteta":

```
¬x_1 ∨ s(1,1)
¬s(1,j)                                  për 1 < j ≤ k
¬x_i ∨ s(i,1)                            për 1 < i < n
¬s(i-1,1) ∨ s(i,1)
¬x_i ∨ ¬s(i-1,j-1) ∨ s(i,j)              për 1 < j ≤ k
¬s(i-1,j) ∨ s(i,j)
¬x_i ∨ ¬s(i-1,k)                         x_i nuk mund të jetë i (k+1)-ti
¬x_n ∨ ¬s(n-1,k)
```

Kjo jep `O(n·k)` klauzola dhe variabla. Kodimi i drejtpërdrejtë, ku ndalohet çdo
nënbashkësi me `k+1` elemente, do të kërkonte `C(100, 11) ≈ 1.4 · 10^14` klauzola për
çdo tavolinë.

## Rezultati

Për `guests.json` (seed 1, 49 meshkuj, 150 konflikte, 40 çifte "bashkë"):

| Grupi i klauzolave | Klauzola |
|---|---|
| 1 të paktën një tavolinë | 100 |
| 2 të shumtën një tavolinë | 4 500 |
| 3 kapaciteti (numërues sekuencial) | 20 690 |
| 4 gjinia (numërues sekuencial) | 12 620 |
| 5 konfliktet | 1 500 |
| 6 bashkë | 800 |
| 7 simetria | 1 |
| **Gjithsej** | **40 211** |

Formula ka 16 780 variabla: 1 000 `x(g,t)` dhe 15 780 ndihmëse. CaDiCaL e zgjidh në
0.16 s. Programi e kontrollon zgjidhjen në mënyrë të pavarur nga formula: numëron
mysafirët dhe gjininë në çdo tavolinë dhe kontrollon çdo çift. Të gjitha kushtet
plotësohen:

```
Tavolina  1 (6M/4F): M1 M2 M3 M6 M7 M29 M65 M77 M83 M92
Tavolina  2 (5M/5F): M4 M5 M8 M10 M11 M22 M53 M81 M93 M97
...

## File-at

```
guests_sat.py   ndërtimi i formulës CNF, zgjidhja me CaDiCaL, kontrolli i zgjidhjes
guests.json     instanca: mysafirët me gjini, lista e konflikteve, lista "bashkë"
```

```
pip install python-sat
python guests_sat.py
python guests_sat.py --dimacs guests.cnf
python guests_sat.py --generate --seed 3 --conflicts 200 --together 50
```

`--dimacs` e ruan formulën në formatin standard DIMACS, që mund ta lexojë çdo SAT solver.
`--generate` krijon një instancë të re: fillimisht ndërton fshehurazi një ulje të vlefshme,
pastaj zgjedh konfliktet mes personave në tavolina të ndryshme dhe çiftet "bashkë" mes
personave në të njëjtën tavolinë. Kështu instanca ka gjithmonë zgjidhje.
Tavolina 10 (4M/6F): M13 M32 M33 M39 M41 M42 M62 M63 M78 M95
```
