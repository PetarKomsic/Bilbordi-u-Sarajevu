# Nocni eksperimenti
Slika: 241, mjeri se na 236, mjesta: 94, po dijelovima: [(0, 49), (1, 48), (2, 48), (3, 48), (4, 48)]

## 1. Augmentacija (3 sjemena)
- **augmentacija** prema osnovna: razlika +0.036, raspon +0.011 do +0.063, sjemena: 3 -> prihvaceno
Dalje ide: **augmentacija**

## 2. Veca slika 768x448
- **veca_slika** prema augmentacija: razlika +0.040, raspon +0.018 do +0.063, sjemena: 1 -> prihvaceno
- **veca_slika** prema augmentacija: razlika +0.038, raspon +0.020 do +0.054, sjemena: 3 -> prihvaceno
Dalje ide: **veca_slika**

## 3. Opcije ucenja (svaka zasebno, sjeme 0)
- **manja_brzina** prema veca_slika: razlika -0.048, raspon -0.074 do -0.024, sjemena: 1 -> odbijeno
- **wd_005** prema veca_slika: razlika -0.009, raspon -0.022 do +0.007, sjemena: 1 -> odbijeno
- **wd_01** prema veca_slika: razlika +0.001, raspon -0.012 do +0.014, sjemena: 1 -> neodluceno
- **zamrznuta_2** prema veca_slika: razlika -0.027, raspon -0.045 do -0.011, sjemena: 1 -> odbijeno
- **zamrznuta_3** prema veca_slika: razlika -0.117, raspon -0.145 do -0.091, sjemena: 1 -> odbijeno

## 4. Potvrda s jos 2 sjemena
- **wd_01** prema veca_slika: razlika +0.002, raspon -0.006 do +0.009, sjemena: 3 -> neodluceno

# Pobjednik: **veca_slika** {'augmentacija': True, 'sirina': 768, 'visina': 448, 'lr': 0.0001, 'wd': 0.01, 'zamrznuto': 0}

## Sve verzije (IoU zadnje epohe)
| verzija | sjeme | IoU | udio > 0.5 | potpuni promasaji |
|---|---|---|---|---|
| osnovna | 0 | 0.581 | 73% | 28 |
| osnovna | 1 | 0.570 | 73% | 31 |
| osnovna | 2 | 0.578 | 72% | 29 |
| augmentacija | 0 | 0.615 | 78% | 28 |
| augmentacija | 1 | 0.613 | 78% | 28 |
| augmentacija | 2 | 0.608 | 78% | 30 |
| veca_slika | 0 | 0.655 | 81% | 20 |
| veca_slika | 1 | 0.651 | 79% | 21 |
| veca_slika | 2 | 0.645 | 81% | 22 |
| manja_brzina | 0 | 0.607 | 78% | 24 |
| wd_005 | 0 | 0.646 | 81% | 21 |
| wd_01 | 0 | 0.655 | 82% | 18 |
| wd_01 | 1 | 0.669 | 82% | 18 |
| wd_01 | 2 | 0.633 | 78% | 25 |
| zamrznuta_2 | 0 | 0.627 | 78% | 22 |
| zamrznuta_3 | 0 | 0.538 | 68% | 28 |
