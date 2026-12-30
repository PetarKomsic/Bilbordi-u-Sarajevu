# Bilbordi u Sarajevu

KN210, projekat 2 (Uvod u vještačku inteligenciju, 2026/2027), fotografije iz Kantona Sarajevo. Sistem na fotografiji pronađe
bilbord, pročita tekst i izvuče ko se i šta reklamira.

**Stanje:** fotografije su prikupljene, označene okvirima i podijeljene. Prepisan je tekst s 80 slika. Mreža, OCR, jezički model i
aplikacija još ne postoje.

## Folderi

| Folder | Šta je u njemu |
|---|---|
| `skripte/` | Python skripte za prikupljanje, pregled, okvire, podjelu i prepis |
| `podaci/` | svi podaci u CSV i JSON datotekama |
| `dokumenti/` | bilješke o upotrebi AI alata |
| `slike/` | fotografije, samo lokalno (nisu u repou) |

## Pokretanje

Sve se pokreće iz glavnog foldera projekta.

Treba Python 3 i besplatan Mapillary token. Samo `originali.py` traži i biblioteku Pillow.

```sh
export MLY_TOKEN="..."          # token ne ide u repo
python skripte/mapillary_brojac.py      # 1. reklamne oznake u Kantonu -> reklame.csv
python skripte/kandidati.py 950         # 2. preuzima slike u slike/kandidati/ (najnovije prvo), nastavlja gdje je stao
python skripte/pregled.py               # 3. ocjenjivanje: http://127.0.0.1:8000, D = da, N = ne, B = nazad
```

`python skripte/originali.py` za slike iz `skup.csv` preuzima originale veće od 2048 piksela u `slike/originali/`.
`python skripte/okviri.py` je stranica za ručno crtanje okvira na slikama iz `skup.csv` (miš, točak, Enter, B).
`python skripte/prepisi.py` je stranica za prepis teksta i tačnih podataka (60 slika iz provjere, 20 iz odabira).
`python skripte/podrucje.py` ispisuje koliko je slika za skup (Kanton Sarajevo, od 2019), a koliko u rezervi.
`python skripte/pregled.py sporne` prikazuje samo slike iz `sporne.csv`, na kojima se dvije provjere razlikuju.
`skripte/preuzmi_uzorak.py` je služio samo za prvi pregled 30 nasumičnih slika.

## Podaci

Sve datoteke su u folderu `podaci/`.

| Datoteka | Sadržaj |
|---|---|
| `reklame.csv` | oznake: `oznaka_id, lon, lat, slika_id, link, captured_at` (jedan red po slici na kojoj se oznaka vidi) |
| `kandidati.csv` | preuzete slike i Mapillary okvir (`x1, y1, x2, y2` od 0 do 1) |
| `ocjene.csv` | `datoteka, da/ne`, bez zaglavlja |
| `ocjene_ai.csv` | druga provjera istih slika, radio je AI; služi samo za poređenje s `ocjene.csv` |
| `skup.csv` | konačne slike: `datoteka, bilbord, godina`; isti broj u `bilbord` znači isti bilbord |
| `okviri.csv` | ručno nacrtani okviri: `datoteka, x1, y1, x2, y2` od 0 do 1 (nastaje u `okviri.py`) |
| `izbaceno.csv` | slike naknadno izbačene iz skupa, s okvirima |
| `podjela.csv` | u kojem je dijelu slika: `ucenje`, `odabir` ili `provjera` (nastaje u `podjela.py`) |
| `prepisi.csv` | prepisi: `datoteka, tekst, ko, sta, kategorija, kontakt, jezik` (nastaje u `prepisi.py`) |
| `prepis_redoslijed.csv`, `prepis_preskoceno.csv` | nasumičan redoslijed za prepis; preskočene i izbačene slike s razlogom |
| `granica_kantona.json` | granica Kantona Sarajevo, © OpenStreetMap saradnici, ODbL |

Mapillary okviri su samo pomoć pri pregledu. Okvire za učenje crtao je Petar, a pet ih je ispravio AI (vidi dokumenti/AI_BILJESKE.md).

Fotografije nisu u repou zbog veličine. Svaka se može naći preko `slika_id`:
`https://www.mapillary.com/app/?pKey=<slika_id>`. Autori su korisnici Mapillaryja, licenca CC BY-SA 4.0.

## Ostalo

- [DNEVNIK.md](DNEVNIK.md): odluke po datumima
- [AI_BILJESKE.md](dokumenti/AI_BILJESKE.md): bilješke za izjavu o upotrebi AI alata
