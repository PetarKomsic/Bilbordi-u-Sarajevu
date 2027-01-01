# Destilacija + lupa prema samoj destilaciji
- **spoj** prema destilacija: razlika +0.022, raspon +0.009 do +0.034, sjemena: 3 -> prihvaceno

# Za informaciju: sta destilacija dodaje kad lupa vec postoji
- **spoj** prema lupa: razlika +0.010, raspon -0.008 do +0.030, sjemena: 3 -> neodluceno
- sjeme 0: spoj dvaput 0.714; kontrola, nova lupa na obicnim okvirima 0.719 (ranije 0.719)
- sjeme 1: spoj dvaput 0.750; kontrola, nova lupa na obicnim okvirima 0.725 (ranije 0.725)
- sjeme 2: spoj dvaput 0.740; kontrola, nova lupa na obicnim okvirima 0.722 (ranije 0.722)

# Pobjednik: **spoj** {'lupa': True, 'sirina': 384, 'visina': 384, 'epoha': 50, 'lr': 0.0001, 'wd': 0.01}

## Sve verzije (IoU zadnje epohe)
| verzija | sjeme | IoU | udio > 0.5 | potpuni promasaji |
|---|---|---|---|---|
| prva | 0 | 0.655 | 81% | 20 |
| prva | 1 | 0.651 | 79% | 21 |
| prva | 2 | 0.645 | 81% | 22 |
| lupa | 0 | 0.719 | 86% | 23 |
| lupa | 1 | 0.725 | 87% | 21 |
| lupa | 2 | 0.722 | 86% | 24 |
| destilacija | 0 | 0.699 | 84% | 20 |
| destilacija | 1 | 0.715 | 86% | 17 |
| destilacija | 2 | 0.719 | 87% | 18 |
| spoj | 0 | 0.722 | 87% | 23 |
| spoj | 1 | 0.745 | 90% | 18 |
| spoj | 2 | 0.730 | 86% | 20 |
