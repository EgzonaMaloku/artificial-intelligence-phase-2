# Detyra 3 - Killer Sudoku me Constraint Programming (CSP)

## Problemi

[Killer Sudoku](https://sudoku.com/killer) është Sudoku pa numra të dhënë. Në vend të
tyre, tabela ndahet në kafaze dhe për çdo kafaz jepet shuma e qelizave. Kushtet:

- çdo rresht, kolonë dhe katror 3x3 përmban shifrat 1-9 nga një herë;
- shifrat brenda një kafazi nuk përsëriten;
- shuma e shifrave të një kafazi është e barabartë me shumën e dhënë.

## File-at

```
killer_sudoku.py   modeli CSP, zgjidhësi, gjeneruesi i puzzle-ave
puzzle.json        puzzle-i: lista e kafazeve me shumën dhe qelizat
```

```
python killer_sudoku.py
python killer_sudoku.py --compare
python killer_sudoku.py --generate --seed 7
python killer_sudoku.py --puzzle puzzle_im.json
```

Për të zgjidhur një puzzle nga sudoku.com, shkruhen kafazet e tij në të njëjtin format si
`puzzle.json`: `{"cages": [{"sum": 15, "cells": ["r1c1", "r1c2", "r2c1"]}, ...]}`.
Programi kontrollon që çdo qelizë të jetë në saktësisht një kafaz dhe që shuma e të
gjitha kafazeve të jetë 405.

`--generate` krijon një puzzle të ri: ndërton një Sudoku të plotë të rastit, e ndan në
kafaze me 2-5 qeliza ku shifrat nuk përsëriten, dhe e pranon vetëm nëse zgjidhësi
vërteton që ka saktësisht një zgjidhje.

## Modeli CSP

**Variablat.** 81 qeliza, `X(r,c)` për `r, c ∈ {1..9}`.

**Domenet.** `D(r,c) = {1, ..., 9}`. Në kod, domeni ruhet si bitmask (biti `d` = shifra
`d` është ende e mundshme), kështu që prerja e domeneve është një operacion i vetëm.

**Kufizimet.**

```
AllDifferent(rreshti r)                 për r = 1..9
AllDifferent(kolona c)                  për c = 1..9
AllDifferent(katrori 3x3 b)             për b = 1..9
AllDifferent(qelizat e kafazit k)       për çdo kafaz k
Σ X(r,c) për (r,c) në k  =  S(k)        për çdo kafaz k
```

## Zgjidhësi

Backtracking i kombinuar me propagim të kufizimeve.

**Zgjedhja e variablës: MRV** (minimum remaining values). Degëzohet gjithmonë te qeliza
me domenin më të vogël, sepse aty gabimi zbulohet më shpejt.

**Propagimi** ka dy nivele (`--compare` i krahason):

- `fc`, forward checking: kur një qelize i mbetet një shifër, ajo shifër hiqet nga
  domenet e të gjitha qelizave fqinje (rreshti, kolona, katrori, kafazi). Për shumat
  kontrollohet vetëm kufiri: shuma e minimumeve të domeneve ≤ S ≤ shuma e maksimumeve.
- `full`, përsëritet derisa asnjë domen të mos ndryshojë më:
  - forward checking si më lart;
  - **konsistenca e kombinimeve të kafazit.** Për çdo kafaz me `k` qeliza dhe shumë `S`
    llogariten paraprakisht të gjitha bashkësitë me `k` shifra të ndryshme që japin
    `S`. Për shembull, `S = 7` me 3 qeliza lejon vetëm `{1,2,4}`, dhe `S = 24` me 3
    qeliza vetëm `{7,8,9}`. Një kombinim mbetet i vlefshëm nëse çdo qelizë e kafazit ka
    të paktën një shifër të tij në domen dhe çdo shifër e tij gjendet në domenin e
    ndonjë qelize. Domeni i çdo qelize kufizohet te bashkimi i kombinimeve të
    vlefshme. Kjo është ajo që e bën Killer Sudoku-në të zgjidhshme pa numra fillestarë;
  - **hidden singles.** Nëse në një rresht, kolonë ose katror një shifër ka vetëm një
    vend të mundshëm, ajo vendoset aty.

Kur një domen mbetet bosh, ose një kafaz nuk ka asnjë kombinim të vlefshëm, dega
pritet dhe kërkimi kthehet mbrapa. Çdo zgjidhje e gjetur kontrollohet edhe një herë
direkt kundrejt të gjitha kushteve.

## Rezultati

Për `puzzle.json` (30 kafaze, gjeneruar me seed 5):

```
A A F | J J Y | G G S
A F F | T J J | G S S
U F T | T b B | B B S
------+-------+------
P Q X | O O O | O H H
P Q Q | Z K O | H H E
W D Q | Z K K | I V E
------+-------+------
W D D | Z L K | I V E
N N d | C L c | I V V
R N N | C C M | M M a

Shumat: A=15, B=16, C=18, D=11, E=13, F=20, G=8, H=22, I=19, J=19, K=24, L=6, M=13,
N=19, O=26, P=8, Q=22, R=7, S=24, T=12, U=9, V=14, W=9, X=8, Y=5, Z=12, a=4, b=7, c=9, d=6
```

| Propagimi | Nyje | Kthime mbrapa | Koha | Rezultati |
|---|---|---|---|---|
| `fc` | 200 000 (kufiri) | 114 302 | 20.1 s | nuk e zgjidh brenda kufirit |
| `full` | 94 | 59 | 0.1 s | zgjidhja unike |

Numrat përfshijnë edhe kërkimin e një zgjidhjeje të dytë, që vërteton se zgjidhja
është unike. Forward checking vetëm nuk mjafton, sepse pa numra fillestarë asnjë qelizë
nuk ka një vlerë të vetme në fillim, kështu që nuk ka çfarë të propagojë. Pjesën kryesore
të punës e bën konsistenca e kombinimeve të kafazit.

```
2 7 3 | 6 8 5 | 1 4 9
6 8 5 | 9 4 1 | 3 7 2
9 4 1 | 2 7 3 | 5 8 6
------+-------+------
5 2 8 | 1 6 4 | 7 9 3
3 9 7 | 5 2 8 | 4 6 1
1 6 4 | 3 9 7 | 8 2 5
------+-------+------
8 3 2 | 4 5 6 | 9 1 7
4 5 6 | 7 1 9 | 2 3 8
7 1 9 | 8 3 2 | 6 5 4
```
