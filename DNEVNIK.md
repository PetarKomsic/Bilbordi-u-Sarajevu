# Dnevnik odluka

Za svaku važnu odluku: šta je razmatrano, šta je izabrano i zašto, šta nije radilo.
Mjesta označena s **[dopuniti]** popunjava Petar.

## 2026-12-26

### Izvor fotografija: Mapillary
- **Izabrano:** fotografije s ulice s Mapillaryja, preko njegovih oznaka `object--sign--advertisement`.
- **Razmatrano i zašto baš ovo:** [dopuniti: npr. vlastito slikanje, druge usluge]
- **Rezultat:** 4142 oznake na 29934 različite slike (`reklame.csv`).
- **Područje:** pravougaonik 18,25-18,50 E, 43,80-43,90 N. On zahvata i dijelove Istočnog Sarajeva.
- **Slabosti:** slike su iz vozila, pa su bilbordi uglavnom mali, sa strane i pod uglom. Snimane su
  u različitim godinama, pa statistika ne opisuje jedan trenutak.

### Preuzimanje oznaka po ćelijama
- Područje je podijeljeno na ćelije od 0,05 stepeni. Ako je ćelija puna (2000 oznaka) ili server
  vrati grešku, dijeli se na četiri manje, najviše tri puta.

### Izbor kandidata
- **Prvo probano:** 30 nasumičnih slika (`preuzmi_uzorak.py`). Zaključak: [dopuniti]
- **Izabrano:** `kandidati.py` uzima jednu sliku po oznaci. Od najviše 8 slika bira onu na kojoj je
  reklama najveća, uz najmanje 150x80 piksela na slici širine 2048. Panorame se preskaču.
- **Slabost:** jedan bilbord može imati više oznaka, pa duplikati ostaju mogući.

### Pravilo za prihvatanje slike
- **Da:** reklamni pano čiji je glavni tekst čitljiv.
- **Ne:** natpisi radnji i zgrada, putokazi, grafiti, nečitljiv tekst.
- Kad je na slici više bilborda, označava se najveći.

### Probnih 40 slika
- Prvi pregled: 23 prihvaćene. Druga provjera, bez uvida u prvu: 20 da, 8 granično, 12 ne.
- Od 32 slike o kojima je druga provjera imala jasan stav, ocjene se razlikuju na jednoj (br. 22).
- Ispravke: čekaju potvrdu.

### Otvoreno
- Putokazne reklame (reklama sa strelicom i udaljenošću)?
- Reklame na ćirilici?
- Istočno Sarajevo?
