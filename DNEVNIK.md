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

### Granica po godini: od 2019, najnovije prvo
- **Razmatrano:** od 2024 (procjena oko 140 dobrih slika), od 2020 (oko 250), od 2019 (preko 600).
- **Izabrano:** `kandidati.py` ide od najnovije godine prema starijim i staje kad skupi traženi broj,
  a najdalje do 2019.
- **Zašto:** novije slike bolje opisuju današnje reklame i očekuje se bolji kvalitet, ali ih nema
  dovoljno za 300. Iz 2018. je od 11 ocijenjenih slika prihvaćeno samo nekoliko, a iz 2019. 12 od 17.
- **Slabost:** novije nije uvijek bolje, mnoge slike iz 2024. su tamne. Skup miješa više godina.
- Ranije preuzete starije slike i njihove ocjene nisu obrisane. U pregledu su na kraju, kao rezerva.

### Isti bilbord samo jednom
- **Izabrano:** oznaka bliža od 10 m već uzetoj se preskače.
- **Zašto ne veći razmak:** isti bilbordi su imali oznake udaljene 3-72 m, a različiti i samo 27 m, pa
  udaljenost sama nije dovoljna. Ostali duplikati se izbacuju pregledom nakon ocjenjivanja.
- **Cilj 750 umjesto 600:** oko pola kandidata otpada pri ocjenjivanju, a dio su duplikati.

### Druga provjera i proširenje na 950 kandidata
- AI je po istim pravilima ocijenio svih 750 slika, bez uvida u `ocjene.csv`: 390 da, 360 ne.
  Izuzetak je prvih 40 slika, čije su ocjene ranije zajedno pregledane.
- Gledao je uvećan izrez oko Mapillary okvira, pa je mogao propustiti drugi dobar bilbord na slici.
- Oko 80 od tih 390 djeluje kao ponovljen bilbord, pa bi ostalo tek oko 300. Zato je cilj podignut na 950.
- Preuzimanje je stalo na 914: više nema slika iz Kantona od 2019. koje prolaze uslove veličine i razmaka.
- AI je ocijenio i 164 nove. Ukupno: 471 da od 914, s ponovljenim bilbordima.
- Konačnu ocjenu daje Petar.

### Poređenje dvije provjere
- Petar je prihvatio 293 od 914 slika, AI 471. Bez prvih 40 slažu se na 70% slika (kapa 0,41).
- Prihvaćene 293 slike su oko 226 različitih bilborda (grupe je predložio AI, treba ih potvrditi).
- Razlika je uglavnom u definiciji: AI je prihvatao i reklame na zidu, stubu i manjim tablama.
- Sporne slike se ponovo gledaju s `python pregled.py sporne`. Odluke idu u `ocjene_sporne.csv`, a prve
  ocjene ostaju sačuvane.

### Definicija bilborda
- **Izabrano:** velika površina postavljena za reklamiranje, samostalna ili pričvršćena na zid, čiji je
  glavni tekst čitljiv. Ulaze i velike reklame na zgradama, ulični panoi s plakatom i LED ekrani.
- **Ne ulaze:** male table i strelice, reklame na uličnoj rasvjeti, natpisi firmi, izlozi, kiosci, vozila.
- **Razmatrano:** samo klasični bilbordi (usko) ili svaka čitljiva reklamna tabla (preširoko, teško
  braniti kao bilbord). Zadatak ne daje definiciju.

### Više fotografija istog bilborda
- **Promijenjeno:** prvo je svaki bilbord trebao biti samo jednom. Sada smije više fotografija istog
  bilborda ako su iz drugog ugla ili u drugim uslovima, jer mreža tako uči da ga prepozna u raznim situacijama.
- **Uslov:** sve fotografije istog bilborda idu u isti skup (učenje ili provjera). Inače bi mreža na
  provjeri vidjela bilbord koji već zna, pa bi rezultat bio nerealno dobar.
- Skoro iste slike, snimljene jedna za drugom, ne donose ništa novo, pa ostaje najbolja.
- U statistikama se ista reklama na istom bilbordu broji jednom.

### Stanje nakon spornih slika
- Petar je pregledao svih 216 spornih: 34 su prešle iz ne u da, a 2 iz da u ne. Upisano u `ocjene.csv`.
- Skup ima 325 fotografija, oko 258 različitih bilborda: 167 iz 2019, 116 iz 2020-2022, 42 iz 2024-2025.
- **Slabost:** oko polovine slika je iz 2019. Novijih na Mapillaryju nema više, a slikanje po Sarajevu
  nije izvodivo. Rezultat na novijim slikama zato treba prikazati odvojeno.

### Konačan skup: 305 fotografija, 252 bilborda (`skup.csv`)
- Izbačeno 8 slika koje krše pravila: ćirilica (243, 731), arapski tekst (433, 471), poderano (210, 220)
  i nečitljivo (145, 587). Brojevi su redni brojevi u `kandidati.csv`.
- Od slika istog bilborda snimljenih u razmaku do 0,5 s ostaje samo ona s većom reklamom (12 izbačeno).
  Razmak od 1 s i više ostaje, jer vozilo za to vrijeme promijeni ugao i udaljenost.
- Kolona `bilbord` označava slike istog bilborda. Grupe je predložio AI po izgledu i udaljenosti, a treba
  ih pregledati prije podjele na skupove.

### Šta ulazi u okvir
- **Izabrano:** samo reklamna površina, bez stuba i nogu.
- **U praksi:** tanki ram je na većini slika ušao u okvir, a na nekima nije. Crta se rukom, pa ivice
  odstupaju za nekoliko piksela. Kod malih bilborda to osjetnije utiče na preklapanje (IoU).
- **Zašto:** stub ne nosi tekst, pa bi samo kvario izrez za OCR. Okvir je pravougaonik, pa kod bilborda
  snimljenog ukoso obuhvata sva četiri ugla reklame i nešto pozadine.
- Ako je dio zaklonjen, okvir ide oko vidljivog obrisa. Kad je bilborda više, označava se najveći čitljiv.
- **Alat:** `okviri.py`, crta se mišem. Mapillary okvir se vidi samo dok se drži M i nikad se ne sprema.

### Ćirilica
- **Izabrano:** ne ulazi u skup, jer bi mijenjala rezultate: OCR bi morao čitati dva pisma.
- **Slabost:** statistika jezika važi samo za reklame na latinici. To treba navesti u radu.

### Područje: prvo Kanton Sarajevo
- **Izabrano:** koriste se slike iz Kantona Sarajevo. Istočno Sarajevo je rezerva ako ih ne bude 300.
- **Kako:** `podrucje.py` provjerava je li lokacija oznake unutar granice Kantona iz OpenStreetMapa.
  `kandidati.py` uzima samo Kanton, a `pregled.py` ranije slike izvan njega prikazuje na kraju. Unutra je 3808 od 4142 oznake.
