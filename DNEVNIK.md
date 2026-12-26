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
- **Da:** reklama na bilbordu ili reklamnom panou, i kad na njoj ima strelica, ako je glavni tekst čitljiv.
- **Ne:** saobraćajni znakovi i putokazi, natpisi radnji i zgrada, grafiti, reklame na ćirilici,
  poderani i nečitljivi bilbordi.
- **Zašto čitljivost:** s nečitljivog bilborda ne može se izvući ni ko se ni šta reklamira.
- **Slabost:** skup je zato lakši od stvarnih fotografija, pa OCR rezultat važi za čitljive bilborde.
- Kad je na slici više bilborda, označava se najveći.

### Probnih 40 slika
- Prvi pregled: 23 prihvaćene. Druga provjera, bez uvida u prvu: 20 da, 8 granično, 12 ne.
- Od 32 slike o kojima je druga provjera imala jasan stav, ocjene se razlikuju na jednoj (br. 22).
- Ispravke: br. 22 i 21 iz ne u da. Br. 26 (pretamno) i 28 (mutno) iz da u ne. Br. 38 (poderan)
  ostaje ne. Sada je 23 od 40 prihvaćeno.

### Datumi snimanja
- `mapillary_brojac.py` sada uz svaku sliku čuva i datum snimanja (`captured_at`), jer je dio slika star.
- Od 29934 slike 24798 je iz 2016-2019, a 3583 iz 2024. i kasnije. Iz 2023. nema nijedne.
- Granica po godini: čeka odluku.

### Ćirilica
- **Izabrano:** ne ulazi u skup, jer bi mijenjala rezultate: OCR bi morao čitati dva pisma.
- **Slabost:** statistika jezika važi samo za reklame na latinici. To treba navesti u radu.

### Područje: prvo Kanton Sarajevo
- **Izabrano:** koriste se slike iz Kantona Sarajevo. Istočno Sarajevo je rezerva ako ih ne bude 300.
- **Kako:** `podrucje.py` provjerava je li lokacija oznake unutar granice Kantona iz OpenStreetMapa.
  `pregled.py` slike izvan Kantona prikazuje na kraju. Unutra je 3808 od 4142 oznake.
