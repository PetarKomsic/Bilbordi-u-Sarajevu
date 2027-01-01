# Destilacija prema obicnom ucenju (768x448)
- slika ucitelja po dijelu, bez mjesta na kojima se mjeri: [340, 333, 350, 346, 335]
- **destilacija** prema veca_slika: razlika +0.044, raspon +0.024 do +0.064, sjemena: 1 -> prihvaceno
- **destilacija** prema veca_slika: razlika +0.060, raspon +0.043 do +0.079, sjemena: 3 -> prihvaceno

# Kontrola: isto toliko epoha, ali oba puta na rucnim slikama
- **dvaput_rucne** prema veca_slika: razlika +0.023, raspon +0.011 do +0.035, sjemena: 3 -> prihvaceno
- **destilacija** prema dvaput_rucne: razlika +0.037, raspon +0.022 do +0.056, sjemena: 3 -> prihvaceno

# Pobjednik: **destilacija** {'augmentacija': True, 'sirina': 768, 'visina': 448, 'lr': 0.0001, 'wd': 0.01, 'zamrznuto': 0, 'prvo': 'ucitelj'}

## Sve verzije (IoU zadnje epohe)
| verzija | sjeme | IoU | udio > 0.5 | potpuni promasaji |
|---|---|---|---|---|
| veca_slika | 0 | 0.655 | 81% | 20 |
| veca_slika | 1 | 0.651 | 79% | 21 |
| veca_slika | 2 | 0.645 | 81% | 22 |
| destilacija | 0 | 0.699 | 84% | 20 |
| destilacija | 1 | 0.715 | 86% | 17 |
| destilacija | 2 | 0.719 | 87% | 18 |
| dvaput_rucne | 0 | 0.663 | 81% | 26 |
| dvaput_rucne | 1 | 0.680 | 83% | 22 |
| dvaput_rucne | 2 | 0.677 | 83% | 23 |
