# Detyra 4 - Metaheuristika: SpOC 3 Torso Decompositions

## Problemi

Nga [ESA SpOC 3](https://optimise.esa.int/challenge/spoc-3-torso-decompositions/About):
jepet një graf i padrejtuar `G` me `n` kulme. Zgjidhja është një vektor
`x = [p1, ..., pn, t]`: një permutacion i kulmeve dhe një prag `t ∈ {0..n-1}`.

1. Permutacioni i orienton brinjët: `{u,v}` bëhet `(u,v)` nëse `u` vjen para `v`.
2. Permutacioni skanohet nga e majta në të djathtë. Për çdo kulm `u`, çdo dy fqinjë
   dalës të tij `v` dhe `w` lidhen me një brinjë të re, nëse nuk janë të lidhur.
3. **Torso** janë `n - t` kulmet e fundit. **Gjerësia** e torsos është shkalla dalëse
   maksimale e një kulmi të torsos, duke numëruar edhe brinjët e reja.

Dy objektiva, në konflikt me njëri-tjetrin:

- **maksimizo madhësinë e torsos** `n - t`;
- **minimizo gjerësinë** e torsos.

Dorëzohen deri në 20 vektorë që përafrojnë frontin e Pareto-s. Cilësia matet me
hypervolume; gjerësia mbi 500 llogaritet si 501.

| Graf | Kulme | Brinjë | ID në ESA |
|---|---|---|---|
| easy | 1 357 | 2 280 | small-graph |
| medium | 1 399 | 13 799 | medium-graph |
| hard | 2 426 | 253 895 | large-graph |

## File-at

```
torso.py                vlerësimi, metaheuristikat, zgjedhja e 20 pikave, dorëzimi
data/                   tre grafet nga github.com/esa/SpOC3
submission_<graf>.json  zgjidhjet në formatin e dorëzimit të ESA-s
```

```
python torso.py --check-example
python torso.py easy --time 60
python torso.py easy medium hard --time 120
```

## Vlerësimi i një zgjidhjeje

Nëse brinjët e reja shtohen drejtpërdrejt, kostoja është `O(n · w²)`, që për grafin
hard (`w ≈ 500`) del rreth 600 milion operacione për çdo vlerësim. Prandaj `out_degrees`
përdor një formë ekuivalente: fqinjët dalës të `u` nuk lidhen të gjithë me njëri-tjetrin
menjëherë, por i kalohen vetëm fqinjit të parë `m`. Kur skanimi arrin te `m`, ata bëhen
fqinjët e tij dalës dhe kalojnë më tej te fqinji i parë i `m`. Kështu çdo kulm i
klikës i merr fqinjët e mëvonshëm pikërisht kur skanohet. Bashkësitë ruhen si bitmask
(numra të plotë të Python-it), dhe bashkimi bëhet me një `|`.

Kjo jep të njëjtat shkallë dalëse si procedura e ESA-s:

- `--check-example` e kontrollon me shembullin e faqes: torso me madhësi 4 dhe gjerësi 2;
- një krahasim me procedurën e drejtpërdrejtë në 200 grafe të rastit dhe në grafin
  easy me permutacione të rastit dha 0 mospërputhje.

Një vlerësim zgjat rreth 1 ms për easy, 4 ms për medium dhe 65 ms për hard.

**Një permutacion jep një front të tërë.** Shkallët dalëse llogariten një herë, dhe
gjerësia për çdo `t` është maksimumi i shkallëve nga pozicioni `t` deri në fund. Prandaj
çdo vlerësim jep `n` pika `(t, gjerësia)`, dhe arkivi i Pareto-s ruan për çdo gjerësi
pragun më të vogël të gjetur deri atëherë.

## Metaheuristikat

**1. Ndërtim greedy i rastësishëm (min-degree).** Në çdo hap eliminohet kulmi me shkallën
aktuale më të vogël, dhe fqinjët e tij lidhen në klikë. Barazimet zgjidhen rastësisht,
kështu që çdo ekzekutim jep një permutacion tjetër. Kjo është heuristika klasike për
elimination orderings me gjerësi të vogël. 25% e kohës shkon në këto ndërtime.

**2. Simulated Annealing mbi permutacionin.** Pjesa tjetër e kohës përsërit këtë cikël:

- zgjidh një pikë nga 20 pikat aktuale të frontit dhe nis nga permutacioni i saj;
- zgjidh rastësisht njërin nga dy skalarizimet:
  - **"width"**: pragu `t` mbetet fiks dhe minimizohet gjerësia. Energjia është
    gjerësia plus numri i kulmeve të torsos që e arrijnë atë, pjesëtuar me `n`, që edhe
    heqja e një kulmi "bottleneck" të llogaritet si përparim;
  - **"size"**: gjerësia `W` mbetet fiks dhe minimizohet `t`, pra rritet torsoja.
    Energjia është pozicioni pas kulmit të fundit me shkallë mbi `W`, plus numri i
    kulmeve mbi `W`;
- lëvizjet: me probabilitet 0.7 një kulm "bottleneck" zhvendoset në një pozicion të
  rastit (insert); përndryshe ndërrohen dy kulme të rastit (swap);
- pranimi sipas Metropolis, `exp(-Δ/T)`, me ftohje gjeometrike nga `T = 1` deri në
  `T = 0.02`.

Çdo permutacion i vlerësuar, edhe ai që SA nuk e pranon, kalon në arkivin e Pareto-s.

**3. Zgjedhja e 20 vektorëve.** Nga fronti zgjidhen me radhë pikat që e rrisin më shumë
hypervolume-in. Hypervolume llogaritet për minimizimin e `(t, gjerësia)` me pikën
referuese `(n, 501)` dhe normalizohet në `[0, 1]`. Kodi i vlerësimit të ESA-s nuk është
publik në repo, prandaj pika referuese është e imja, e bazuar në kufirin 501 nga
përshkrimi.

Para shkrimit të dorëzimit, çdo vektor kontrollohet: permutacioni është i plotë, `t` është
në kufij, dhe gjerësia e rillogaritur përputhet.

## Rezultatet

Ekzekutimi: `python torso.py easy medium --time 120` dhe `python torso.py hard --time 240`,
seed 1. Hypervolume është mbi 20 pikat e zgjedhura, me pikën referuese `(n, 501)`.

| Graf | Koha | Ndërtime min-degree | HV pas greedy | Ekzekutime SA | HV përfundimtar |
|---|---|---|---|---|---|
| easy | 120 s | 1 401 | 0.9624 | 80 | **0.9643** |
| medium | 120 s | 130 | 0.5106 | 29 | **0.5136** |
| hard | 240 s | 51 | 0.1012 | 15 | **0.1337** |

20 pikat e dorëzuara, si `madhësia e torsos : gjerësia`:

```
easy    1357:19, 182:18, 170:17, 164:16, 154:15, 134:14, 127:13, 120:12, 100:11, 73:10,
        60:9, 55:8, 46:7, 40:6, 27:5, 21:4, 16:3, 7:2, 3:1, 1:0
medium  1399:270, 402:261, 332:254, 244:241, 231:228, 218:215, 205:202, 188:185, 171:168,
        153:151, 136:134, 122:120, 107:105, 97:96, 87:86, 78:77, 68:67, 51:50, 34:33, 17:16
hard    2367:494, 2154:484, 1811:478, 1202:472, 850:469, 448:443, 421:417, 393:391, 366:364,
        337:335, 308:307, 280:279, 251:250, 220:219, 189:188, 158:157, 126:125, 95:94, 63:62, 32:31
```

Çfarë tregojnë rezultatet:

- **easy** ka strukturë të rrallë: e gjithë torsoja (1 357 kulme) ka gjerësi 19. Për të
  zbritur në 18 duhet hequr pjesa më e madhe e grafit, pra fronti ka një "shkallë" të
  madhe menjëherë pas pikës së parë.
- **medium dhe hard** janë të dendur. Gjerësia është afër madhësisë së torsos (p.sh.
  `251:250`), që do të thotë se pjesa e fundit e permutacionit është pothuajse klikë.
  Këtu hypervolume varet kryesisht nga pikat me torso të madhe.
- **SA e përmirëson ndërtimin greedy në të tre grafet**, më shumë te hard (0.1012 →
  0.1337). Një ndërtim min-degree i plotë i hard ka gjerësi 499; SA gjen torso
  me 1 811 kulme dhe gjerësi 478, dhe me 850 kulme dhe gjerësi 469.
- **Kufizimi është koha.** Një vlerësim i hard zgjat 65 ms, kështu që në 240 s SA bën
  vetëm 15 ekzekutime me rreth 180 hapa secili. Me më shumë kohë (`--time`) fronti
  vazhdon të përmirësohet.
