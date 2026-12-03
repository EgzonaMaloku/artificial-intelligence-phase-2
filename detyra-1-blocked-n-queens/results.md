# Rezultatet e eksperimenteve

Gjeneruar nga `python main.py --experiments` me seed=7, kufi 200000 nyje te zgjeruara. X = qeliza te bllokuara.

## Zgjidhja e pare

| Instanca | N | X | Heuristika | Zgjidhje | Zgjeruara | Gjeneruara | Prera | ms |
|---|---|---|---|---|---|---|---|---|
| blocked_12x12 | 12 | 18 | h1 remaining | po | 516 | 544 | 0 | 3.8 |
| blocked_12x12 | 12 | 18 | h2 critical_rows | po | 20726 | 57270 | 0 | 2291.8 |
| blocked_12x12 | 12 | 18 | h3 lost_cells | po | 459 | 871 | 0 | 36.4 |
| blocked_12x12 | 12 | 18 | h_adm | po | 162 | 190 | 147 | 12.9 |
| blocked_12x12 | 12 | 18 | h_adm + barazim me h2 | po | 167 | 194 | 152 | 20.1 |
| blocked_8x8 | 8 | 9 | h1 remaining | po | 38 | 48 | 0 | 0.2 |
| blocked_8x8 | 8 | 9 | h2 critical_rows | po | 108 | 283 | 0 | 4.9 |
| blocked_8x8 | 8 | 9 | h3 lost_cells | po | 33 | 65 | 0 | 1.1 |
| blocked_8x8 | 8 | 9 | h_adm | po | 16 | 26 | 10 | 0.6 |
| blocked_8x8 | 8 | 9 | h_adm + barazim me h2 | po | 16 | 26 | 10 | 1.0 |
| classic_8x8 | 8 | 0 | h1 remaining | po | 113 | 125 | 0 | 0.5 |
| classic_8x8 | 8 | 0 | h2 critical_rows | po | 233 | 622 | 0 | 10.9 |
| classic_8x8 | 8 | 0 | h3 lost_cells | po | 32 | 83 | 0 | 1.5 |
| classic_8x8 | 8 | 0 | h_adm | po | 41 | 52 | 35 | 1.5 |
| classic_8x8 | 8 | 0 | h_adm + barazim me h2 | po | 39 | 51 | 33 | 2.2 |
| example | 4 | 3 | h1 remaining | po | 7 | 9 | 0 | 0.0 |
| example | 4 | 3 | h2 critical_rows | po | 5 | 8 | 0 | 0.0 |
| example | 4 | 3 | h3 lost_cells | po | 7 | 9 | 0 | 0.1 |
| example | 4 | 3 | h_adm | po | 5 | 7 | 1 | 0.0 |
| example | 4 | 3 | h_adm + barazim me h2 | po | 5 | 7 | 1 | 0.1 |
| unsat_4x4 | 4 | 2 | h1 remaining | jo | 9 | 9 | 0 | 0.0 |
| unsat_4x4 | 4 | 2 | h2 critical_rows | jo | 9 | 9 | 0 | 0.1 |
| unsat_4x4 | 4 | 2 | h3 lost_cells | jo | 9 | 9 | 0 | 0.1 |
| unsat_4x4 | 4 | 2 | h_adm | jo | 5 | 5 | 4 | 0.1 |
| unsat_4x4 | 4 | 2 | h_adm + barazim me h2 | jo | 5 | 5 | 4 | 0.1 |
| random_8_10% | 8 | 6 | h1 remaining | po | 79 | 90 | 0 | 0.4 |
| random_8_10% | 8 | 6 | h2 critical_rows | po | 153 | 402 | 0 | 6.8 |
| random_8_10% | 8 | 6 | h3 lost_cells | po | 52 | 93 | 0 | 1.6 |
| random_8_10% | 8 | 6 | h_adm | po | 28 | 38 | 22 | 1.0 |
| random_8_10% | 8 | 6 | h_adm + barazim me h2 | po | 28 | 38 | 22 | 1.6 |
| random_8_20% | 8 | 13 | h1 remaining | po | 79 | 84 | 0 | 0.4 |
| random_8_20% | 8 | 13 | h2 critical_rows | po | 46 | 117 | 0 | 2.0 |
| random_8_20% | 8 | 13 | h3 lost_cells | po | 14 | 31 | 0 | 0.6 |
| random_8_20% | 8 | 13 | h_adm | po | 32 | 37 | 24 | 1.1 |
| random_8_20% | 8 | 13 | h_adm + barazim me h2 | po | 32 | 37 | 24 | 1.6 |
| random_10_10% | 10 | 10 | h1 remaining | po | 108 | 127 | 0 | 0.7 |
| random_10_10% | 10 | 10 | h2 critical_rows | po | 1580 | 4348 | 0 | 119.6 |
| random_10_10% | 10 | 10 | h3 lost_cells | po | 110 | 178 | 0 | 4.9 |
| random_10_10% | 10 | 10 | h_adm | po | 51 | 70 | 32 | 2.8 |
| random_10_10% | 10 | 10 | h_adm + barazim me h2 | po | 51 | 70 | 32 | 4.4 |
| random_10_20% | 10 | 20 | h1 remaining | po | 216 | 229 | 0 | 1.2 |
| random_10_20% | 10 | 20 | h2 critical_rows | po | 527 | 1449 | 0 | 38.0 |
| random_10_20% | 10 | 20 | h3 lost_cells | po | 30 | 51 | 0 | 1.3 |
| random_10_20% | 10 | 20 | h_adm | po | 67 | 79 | 68 | 3.6 |
| random_10_20% | 10 | 20 | h_adm + barazim me h2 | po | 65 | 79 | 65 | 5.4 |
| random_12_10% | 12 | 14 | h1 remaining | po | 241 | 274 | 0 | 1.8 |
| random_12_10% | 12 | 14 | h2 critical_rows | po | 29987 | 84347 | 0 | 6418.9 |
| random_12_10% | 12 | 14 | h3 lost_cells | po | 185 | 725 | 0 | 67.3 |
| random_12_10% | 12 | 14 | h_adm | po | 61 | 93 | 61 | 12.1 |
| random_12_10% | 12 | 14 | h_adm + barazim me h2 | po | 56 | 90 | 56 | 18.5 |
| random_12_20% | 12 | 29 | h1 remaining | po | 415 | 439 | 0 | 5.6 |
| random_12_20% | 12 | 29 | h2 critical_rows | po | 10664 | 30647 | 0 | 2388.4 |
| random_12_20% | 12 | 29 | h3 lost_cells | po | 291 | 423 | 0 | 33.0 |
| random_12_20% | 12 | 29 | h_adm | po | 135 | 158 | 123 | 20.4 |
| random_12_20% | 12 | 29 | h_adm + barazim me h2 | po | 135 | 158 | 123 | 31.4 |
| random_14_10% | 14 | 20 | h1 remaining | po | 3169 | 3209 | 0 | 62.3 |
| random_14_10% | 14 | 20 | h2 critical_rows | jo (kufi) | 200000 | 561051 | 0 | 63689.7 |
| random_14_10% | 14 | 20 | h3 lost_cells | po | 975 | 5863 | 0 | 795.9 |
| random_14_10% | 14 | 20 | h_adm | po | 762 | 800 | 728 | 164.4 |
| random_14_10% | 14 | 20 | h_adm + barazim me h2 | po | 769 | 806 | 734 | 244.4 |
| random_14_20% | 14 | 39 | h1 remaining | po | 389 | 428 | 0 | 6.8 |
| random_14_20% | 14 | 39 | h2 critical_rows | po | 141655 | 379706 | 0 | 41580.2 |
| random_14_20% | 14 | 39 | h3 lost_cells | po | 898 | 1360 | 0 | 143.0 |
| random_14_20% | 14 | 39 | h_adm | po | 120 | 157 | 97 | 24.5 |
| random_14_20% | 14 | 39 | h_adm + barazim me h2 | po | 120 | 157 | 96 | 41.5 |

## Te gjitha zgjidhjet (N <= 10)

| Instanca | N | X | Heuristika | Zgjidhje | Zgjeruara | Gjeneruara | Prera | ms |
|---|---|---|---|---|---|---|---|---|
| blocked_8x8 | 8 | 9 | h1 remaining | 36 | 978 | 1014 | 0 | 9.2 |
| blocked_8x8 | 8 | 9 | h2 critical_rows | 36 | 978 | 1014 | 0 | 29.9 |
| blocked_8x8 | 8 | 9 | h3 lost_cells | 36 | 978 | 1014 | 0 | 30.3 |
| blocked_8x8 | 8 | 9 | h_adm | 36 | 430 | 466 | 271 | 21.5 |
| blocked_8x8 | 8 | 9 | h_adm + barazim me h2 | 36 | 430 | 466 | 271 | 33.2 |
| classic_8x8 | 8 | 0 | h1 remaining | 92 | 1965 | 2057 | 0 | 20.2 |
| classic_8x8 | 8 | 0 | h2 critical_rows | 92 | 1965 | 2057 | 0 | 61.6 |
| classic_8x8 | 8 | 0 | h3 lost_cells | 92 | 1965 | 2057 | 0 | 61.6 |
| classic_8x8 | 8 | 0 | h_adm | 92 | 945 | 1037 | 548 | 48.4 |
| classic_8x8 | 8 | 0 | h_adm + barazim me h2 | 92 | 945 | 1037 | 548 | 75.0 |
| example | 4 | 3 | h1 remaining | 1 | 10 | 11 | 0 | 0.1 |
| example | 4 | 3 | h2 critical_rows | 1 | 10 | 11 | 0 | 0.1 |
| example | 4 | 3 | h3 lost_cells | 1 | 10 | 11 | 0 | 0.1 |
| example | 4 | 3 | h_adm | 1 | 7 | 8 | 2 | 0.1 |
| example | 4 | 3 | h_adm + barazim me h2 | 1 | 7 | 8 | 2 | 0.2 |
| unsat_4x4 | 4 | 2 | h1 remaining | 0 | 9 | 9 | 0 | 0.0 |
| unsat_4x4 | 4 | 2 | h2 critical_rows | 0 | 9 | 9 | 0 | 0.1 |
| unsat_4x4 | 4 | 2 | h3 lost_cells | 0 | 9 | 9 | 0 | 0.1 |
| unsat_4x4 | 4 | 2 | h_adm | 0 | 5 | 5 | 4 | 0.1 |
| unsat_4x4 | 4 | 2 | h_adm + barazim me h2 | 0 | 5 | 5 | 4 | 0.1 |
| random_8_10% | 8 | 6 | h1 remaining | 34 | 1246 | 1280 | 0 | 10.9 |
| random_8_10% | 8 | 6 | h2 critical_rows | 34 | 1246 | 1280 | 0 | 39.3 |
| random_8_10% | 8 | 6 | h3 lost_cells | 34 | 1246 | 1280 | 0 | 41.3 |
| random_8_10% | 8 | 6 | h_adm | 34 | 519 | 553 | 363 | 27.2 |
| random_8_10% | 8 | 6 | h_adm + barazim me h2 | 34 | 519 | 553 | 363 | 40.5 |
| random_8_20% | 8 | 13 | h1 remaining | 7 | 348 | 355 | 0 | 2.9 |
| random_8_20% | 8 | 13 | h2 critical_rows | 7 | 348 | 355 | 0 | 11.2 |
| random_8_20% | 8 | 13 | h3 lost_cells | 7 | 348 | 355 | 0 | 11.5 |
| random_8_20% | 8 | 13 | h_adm | 7 | 170 | 177 | 105 | 8.8 |
| random_8_20% | 8 | 13 | h_adm + barazim me h2 | 7 | 170 | 177 | 105 | 13.4 |
| random_10_10% | 10 | 10 | h1 remaining | 266 | 16226 | 16492 | 0 | 195.5 |
| random_10_10% | 10 | 10 | h2 critical_rows | 266 | 16226 | 16492 | 0 | 799.6 |
| random_10_10% | 10 | 10 | h3 lost_cells | 266 | 16226 | 16492 | 0 | 792.2 |
| random_10_10% | 10 | 10 | h_adm | 266 | 6295 | 6561 | 4665 | 538.4 |
| random_10_10% | 10 | 10 | h_adm + barazim me h2 | 266 | 6295 | 6561 | 4665 | 801.3 |
| random_10_20% | 10 | 20 | h1 remaining | 59 | 5896 | 5955 | 0 | 66.6 |
| random_10_20% | 10 | 20 | h2 critical_rows | 59 | 5896 | 5955 | 0 | 275.1 |
| random_10_20% | 10 | 20 | h3 lost_cells | 59 | 5896 | 5955 | 0 | 277.3 |
| random_10_20% | 10 | 20 | h_adm | 59 | 2088 | 2147 | 1679 | 177.2 |
| random_10_20% | 10 | 20 | h_adm + barazim me h2 | 59 | 2088 | 2147 | 1679 | 268.5 |
