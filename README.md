# Bilbordi u Sarajevu

KN210, projekat 2 (Uvod u vještačku inteligenciju, 2026/2027). Sistem na fotografiji pronađe
bilbord, pročita tekst i izvuče ko se i šta reklamira.

**Stanje:** fotografije su prikupljene i podijeljene, a okviri se završavaju. Mreža, OCR, jezički model i
aplikacija još ne postoje.

## Pokretanje

Treba Python 3 i besplatan Mapillary token. Samo `originali.py` traži i biblioteku Pillow.

```sh
export MLY_TOKEN="..."          # token ne ide u repo
python mapillary_brojac.py      # 1. reklamne oznake u Kantonu -> reklame.csv
python kandidati.py 950         # 2. preuzima slike u kandidati/ (najnovije prvo), nastavlja gdje je stao
python pregled.py               # 3. ocjenjivanje: http://127.0.0.1:8000, D = da, N = ne, B = nazad
```

`python originali.py` za slike iz `skup.csv` preuzima originale veće od 2048 piksela u `originali/`.
`python okviri.py` je stranica za ručno crtanje okvira na slikama iz `skup.csv` (miš, točak, Enter, B).
`python podrucje.py` ispisuje koliko je slika za skup (Kanton Sarajevo, od 2019), a koliko u rezervi.
`python pregled.py sporne` prikazuje samo slike iz `sporne.csv`, na kojima se dvije provjere razlikuju.
`preuzmi_uzorak.py` je služio samo za prvi pregled 30 nasumičnih slika.

## Podaci

| Datoteka | Sadržaj |
|---|---|
| `reklame.csv` | oznake: `oznaka_id, lon, lat, slika_id, link, captured_at` (jedan red po slici na kojoj se oznaka vidi) |
| `kandidati/kandidati.csv` | preuzete slike i Mapillary okvir (`x1, y1, x2, y2` od 0 do 1) |
| `ocjene.csv` | `datoteka, da/ne`, bez zaglavlja |
| `ocjene_ai.csv` | druga provjera istih slika, radio je AI; služi samo za poređenje s `ocjene.csv` |
| `skup.csv` | konačne slike: `datoteka, bilbord, godina`; isti broj u `bilbord` znači isti bilbord |
| `okviri.csv` | ručno nacrtani okviri: `datoteka, x1, y1, x2, y2` od 0 do 1 (nastaje u `okviri.py`) |
| `izbaceno.csv` | slike naknadno izbačene iz skupa, s okvirima |
| `podjela.csv` | u kojem je dijelu slika: `ucenje`, `odabir` ili `provjera` (nastaje u `podjela.py`) |
| `granica_kantona.json` | granica Kantona Sarajevo, © OpenStreetMap saradnici, ODbL |

Mapillary okviri su samo pomoć pri pregledu. Okvire za učenje crtao je Petar, a pet ih je ispravio AI (vidi AI_BILJESKE.md). Prepisi se rade ručno.

Fotografije nisu u repou zbog veličine. Svaka se može naći preko `slika_id`:
`https://www.mapillary.com/app/?pKey=<slika_id>`. Autori su korisnici Mapillaryja, licenca CC BY-SA 4.0.

## Ostalo

- [DNEVNIK.md](DNEVNIK.md): odluke po datumima
- [AI_BILJESKE.md](AI_BILJESKE.md): bilješke za izjavu o upotrebi AI alata
