# Bilješke o upotrebi AI alata

Radne bilješke za izjavu iz odjeljka 9 zadatka. Za svaki unos: alat, za šta, šta je promijenjeno ili
odbačeno i zašto. Mjesta označena s **[dopuniti]** još trebam popuniti.

| Datum      | Alat                                  | Za šta                                                                                                            | Promijenjeno ili odbačeno                                                                                                |
| ---------- | ------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| 2026-12-26 | [dopuniti]                            | skripte `mapillary_brojac.py`, `preuzmi_uzorak.py`, `kandidati.py`, `pregled.py`                                  | [dopuniti]                                                                                                               |
| 2026-12-26 | [dopuniti]                            | druga provjera probnih 40 slika                                                                                   | [dopuniti]                                                                                                               |
| 2026-12-26 | Claude Code (Opus 5.6)                | `.gitignore`, README, početni DNEVNIK, poređenje ocjena i prijedlozi za sporne slike                              | prihvaćeno 22 → da, 26 i 28 → ne; odbijeno uključivanje ćirilice; 21 → da po mom pravilu                                 |
| 2026-12-26 | Claude Code (Opus 5.6)                | datum snimanja u `mapillary_brojac.py`, pregled po godinama i procjena granice                                    | odlučio sam: najnovije prvo, isti bilbord samo jednom                                                                    |
| 2026-12-26 | Claude Code (Opus 5.6)                | novi redoslijed i razmak od 10 m u `kandidati.py`                                                                 | [dopuniti]                                                                                                               |
| 2026-12-26 | Claude Code (Opus 5.6)                | zaštita servera u `pregled.py`, `podrucje.py` i redoslijed slika po području                                      | [dopuniti]                                                                                                               |
| 2026-12-26 | Claude Code (Opus 5.6)                | druga provjera slika za skup (`ocjene_ai.csv`), grupisanje ponovljenih bilborda                                   | 70% slaganja; o spornim slikama odlučujem ja                                                                             |
| 2026-12-26 | Claude Code (Opus 5.6)                | stranica za crtanje `okviri.py`, izbacivanje skoro istih snimaka                                                  | [dopuniti]                                                                                                               |
| 2026-12-30 | Claude Code (Opus 5.6)                | `originali.py`, bolji izbor slika u `kandidati.py`, veće područje u `mapillary_brojac.py`                         | [dopuniti]                                                                                                               |
| 2026-12-30 | Claude Code (Opus 5.6)                | pregled svih 305 okvira, novi okviri na slikama 63, 83, 87, 185 i 198 iz `skup.csv`                               | [dopuniti]                                                                                                               |
| 2026-12-30 | Claude Code (Opus 5.6)                | druga provjera skupa (izbačeno 34 + 7 slika), skripta `podjela.py`                                                | [dopuniti]                                                                                                               |
| 2026-12-30 | Claude Code (Opus 5.6)                | stranica za prepis `prepisi.py`, prijedlog kategorija i dijela prepisa                                            | kategorije smo dogovorili zajedno; prijedloge prepisa sam provjerio i ispravio; izabrano 60 umjesto predloženih 75 slika |
| 2026-12-31 | Claude (web) i Claude Code (Opus 5.6) | objašnjenja, kosturi koda i provjera za `src/`, proba 11 okosnica, pokretanje novih OCR modela i poređenje trojki | AI je dao kostur, a ostatak sam dopunio i ispravio ja; odluke smo donosili zajedno, a zadnju riječ sam imao ja           |
| 2027-01-01 | Claude Code (Opus 5.6) | skripte za učenje i mjerenje na Kaggleu: poređenja, destilacija, lupa, veće mreže | o tome šta se proba i šta ulazi odlučivao sam ja |
| 2027-01-01 | Claude Code (Opus 5.6) | pregled 455 slika učitelja za destilaciju | AI je izbacio 57, ja još 31 |
| 2027-01-01 | Claude Code (Opus 5.6) | poređenje jezičkih modela, ocjena polja "ko" i "šta" | izabrao sam Gemma 4 12B, jer veći modeli nisu bili dokazano bolji |
| 2027-01-01 | Claude Code (Opus 5.6) | cijeli lanac: `okvir.py`, `server.py`, `citanje.py`, `reklama.py`, `lanac.py` | kod je napisao AI, a rub od 10% sam odobrio poslije mjerenja |
| 2027-01-02 | Claude Code (Opus 5.6) | prelazak `model.py` s Tiny na Small, konačno učenje | odobrio sam poslije mjerenja |

**Sve skripte za prikupljanje, pregled, podjelu, crtanje okvira i prepis napisao je AI (Claude Code), po
mojim zahtjevima i odlukama.** To važi i za stranice `pregled.py`, `okviri.py` i `prepisi.py`.

Ocjene u `ocjene.csv` dajem ja. AI je samo predložio ispravke, a mijenjaju se tek kad ih ja potvrdim.
Ručno sam nacrtao okvire na svih 305 slika. Na pet slika iz tabele AI ih je zatim zamijenio novim.
