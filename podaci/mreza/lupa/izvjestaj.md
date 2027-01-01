# Lupa (druga mreza na priblizenom izrezu) prema samo prvoj mrezi
- **lupa** prema prva: razlika +0.064, raspon +0.040 do +0.087, sjemena: 1 -> prihvaceno
- **lupa** prema prva: razlika +0.072, raspon +0.053 do +0.091, sjemena: 3 -> prihvaceno
- samo za informaciju, lupa dvaput, sjeme 0: IoU 0.717
- samo za informaciju, lupa dvaput, sjeme 1: IoU 0.727
- samo za informaciju, lupa dvaput, sjeme 2: IoU 0.724

# Kontrola: ista mreza nocas i sada
- **prva** prema veca_slika: razlika +0.000, raspon +0.000 do +0.000, sjemena: 3 -> odbijeno

# Pobjednik: **lupa** {'lupa': True, 'sirina': 384, 'visina': 384, 'epoha': 50, 'lr': 0.0001, 'wd': 0.01}

## Sve verzije (IoU zadnje epohe)
| verzija | sjeme | IoU | udio > 0.5 | potpuni promasaji |
|---|---|---|---|---|
| veca_slika | 0 | 0.655 | 81% | 20 |
| veca_slika | 1 | 0.651 | 79% | 21 |
| veca_slika | 2 | 0.645 | 81% | 22 |
| prva | 0 | 0.655 | 81% | 20 |
| prva | 1 | 0.651 | 79% | 21 |
| prva | 2 | 0.645 | 81% | 22 |
| lupa | 0 | 0.719 | 86% | 23 |
| lupa | 1 | 0.725 | 87% | 21 |
| lupa | 2 | 0.722 | 86% | 24 |
