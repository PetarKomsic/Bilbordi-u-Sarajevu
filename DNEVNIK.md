# Dnevnik odluka

Za svaku važnu odluku pišem šta sam razmatrao, šta sam izabrao i zašto, i šta nije radilo.

## 2026-12-26

### Izvor fotografija: Mapillary
- **Izabrano:** fotografije s ulice s Mapillaryja, preko njegovih oznaka `object--sign--advertisement`.
- **Razmatrano i zašto baš ovo:** [dopuniti: npr. vlastito slikanje, druge usluge]
- **Rezultat:** 4142 oznake na 29934 različite slike (`reklame.csv`).
- **Područje:** pravougaonik 18,25-18,50 E, 43,80-43,90 N. On zahvata i dijelove Istočnog Sarajeva.
- **Slabosti:** slike su iz vozila, pa su bilbordi uglavnom mali, sa strane i pod uglom. Snimane su
  u različitim godinama, pa statistika ne opisuje jedan trenutak.

### Preuzimanje oznaka po ćelijama
- Područje sam podijelio na ćelije od 0,05 stepeni. Ako je ćelija puna (2000 oznaka) ili server
  vrati grešku, dijeli se na četiri manje, najviše tri puta.

### Izbor kandidata
- **Prvo probano:** 30 nasumičnih slika (`preuzmi_uzorak.py`). Zaključak: dio slika bio je
  slabije kvalitete, pa sam tražio da se biraju slike s većom reklamom.
- **Izabrano:** `kandidati.py` uzima jednu sliku po oznaci. Od najviše 8 slika bira onu na kojoj je
  reklama najveća, uz najmanje 150x80 piksela na slici širine 2048. Panorame se preskaču.
- **Slabost:** jedan bilbord može imati više oznaka, pa duplikati ostaju mogući.

### Pravilo za prihvatanje slike
- **Da:** reklama na bilbordu ili reklamnom panou, i kad na njoj ima strelica, ako je glavni tekst čitljiv.
- **Ne:** saobraćajni znakovi i putokazi, natpisi radnji i zgrada, grafiti, reklame na ćirilici,
  poderani i nečitljivi bilbordi.
- **Zašto čitljivost:** s nečitljivog bilborda ne može se izvući ni ko se ni šta reklamira.
- **Slabost:** skup je zato lakši od stvarnih fotografija, pa OCR rezultat važi za čitljive bilborde.
- Kad je na slici više bilborda, označavam najveći.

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
- Ranije preuzete starije slike i njihove ocjene nisam obrisao. U pregledu su na kraju, kao rezerva.

### Isti bilbord samo jednom
- **Izabrano:** oznaka bliža od 10 m već uzetoj se preskače.
- **Zašto ne veći razmak:** isti bilbordi su imali oznake udaljene 3-72 m, a različiti i samo 27 m, pa
  udaljenost sama nije dovoljna. Ostali duplikati se izbacuju pregledom nakon ocjenjivanja.
- **Cilj 750 umjesto 600:** oko pola kandidata otpada pri ocjenjivanju, a dio su duplikati.

### Druga provjera i proširenje na 950 kandidata
- AI je po istim pravilima ocijenio svih 750 slika, bez uvida u `ocjene.csv`: 390 da, 360 ne.
  Izuzetak je prvih 40 slika, čije su ocjene ranije zajedno pregledane.
- Gledao je uvećan izrez oko Mapillary okvira, pa je mogao propustiti drugi dobar bilbord na slici.
- Oko 80 od tih 390 djeluje kao ponovljen bilbord, pa bi ostalo tek oko 300. Zato sam cilj podigao na 950.
- Preuzimanje je stalo na 914: više nema slika iz Kantona od 2019. koje prolaze uslove veličine i razmaka.
- AI je ocijenio i 164 nove. Ukupno: 471 da od 914, s ponovljenim bilbordima.
- Konačnu ocjenu dajem ja.

### Poređenje dvije provjere
- Prihvatio sam 293 od 914 slika, a AI 471. Bez prvih 40 slažemo se na 70% slika (kapa 0,41).
- Prihvaćene 293 slike su oko 226 različitih bilborda (grupe je predložio AI, trebam ih potvrditi).
- Razlika je uglavnom u definiciji: AI je prihvatao i reklame na zidu, stubu i manjim tablama.
- Sporne slike ponovo gledam s `python pregled.py sporne`. Odluke idu u `ocjene_sporne.csv`, a prve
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
- Pregledao sam svih 216 spornih: 34 su prešle iz ne u da, a 2 iz da u ne. Upisao sam ih u `ocjene.csv`.
- Skup ima 325 fotografija, oko 258 različitih bilborda: 167 iz 2019, 116 iz 2020-2022, 42 iz 2024-2025.
- **Slabost:** oko polovine slika je iz 2019. Novijih na Mapillaryju nema više, a slikanje po Sarajevu
  mi tada nije bilo izvodivo. Rezultat na novijim slikama zato treba prikazati odvojeno.

### Konačan skup: 305 fotografija, 252 bilborda (`skup.csv`)
- Izbacio sam 8 slika koje krše pravila: ćirilica (243, 731), arapski tekst (433, 471), poderano (210, 220)
  i nečitljivo (145, 587). Brojevi su redni brojevi u `kandidati.csv`.
- Od slika istog bilborda snimljenih u razmaku do 0,5 s ostaje samo ona s većom reklamom (12 izbačeno).
  Razmak od 1 s i više ostaje, jer vozilo za to vrijeme promijeni ugao i udaljenost.
- Kolona `bilbord` označava slike istog bilborda. Grupe je predložio AI po izgledu i udaljenosti, a trebao
  sam ih pregledati prije podjele na skupove.

### Šta ulazi u okvir
- **Izabrano:** samo reklamna površina, bez stuba i nogu.
- **U praksi:** tanki ram je na većini slika ušao u okvir, a na nekima nije. Crtam rukom, pa ivice
  odstupaju za nekoliko piksela. Kod malih bilborda to osjetnije utiče na preklapanje (IoU).
- **Zašto:** stub ne nosi tekst, pa bi samo kvario izrez za OCR. Okvir je pravougaonik, pa kod bilborda
  snimljenog ukoso obuhvata sva četiri ugla reklame i nešto pozadine.
- Ako je dio zaklonjen, okvir ide oko vidljivog obrisa. Kad je bilborda više, označavam najveći čitljiv.
- **Alat:** `okviri.py`, crtam mišem. Mapillary okvir se vidi samo dok se drži M i nikad se ne sprema.

### Ćirilica
- **Izabrano:** ne ulazi u skup, jer bi mijenjala rezultate: OCR bi morao čitati dva pisma.
- **Slabost:** statistika jezika važi samo za reklame na latinici. To treba navesti u radu.

### Područje: prvo Kanton Sarajevo
- **Izabrano:** koristim slike iz Kantona Sarajevo. Istočno Sarajevo je rezerva ako ih ne bude 300.
- **Kako:** `podrucje.py` provjerava je li lokacija oznake unutar granice Kantona iz OpenStreetMapa.
  `kandidati.py` uzima samo Kanton, a `pregled.py` ranije slike izvan njega prikazuje na kraju. Unutra je 3808 od 4142 oznake.

## 2026-12-30

### Kvalitet slika i dopuna prikupljanja
- **Problem:** slike djeluju loše. Izmjereno na 305 slika: reklama je u sredini skupa široka oko 211 piksela
  i zauzima oko 12% širine slike. Na 30 slika je uža od 150 piksela, a na 46 okvir dodiruje ivicu slike.
- **Originali:** do sada sam preuzimao verzije od 2048 piksela. `originali.py` za slike iz skupa preuzima
  original kad je veći. Okviri su od 0 do 1, pa se ne crtaju ponovo. Rezultat: 245 od 316 slika ima
  veći original.
- **Bolji izbor u `kandidati.py`:** gledaju se sve slike oznake, a ne 8 nasumičnih. Veličina se mjeri u
  pikselima originala (prije je slika od 1280 računata kao da je 2048). Odsječene reklame se
  preskaču, a prednost imaju slike s boljom Mapillary ocjenom kvaliteta.
- **Više slika:** isti bilbord smije ući po jednom za svaku godinu, a `mapillary_brojac.py` sada pokriva
  cijeli Kanton, a ne samo grad. Rezultat: 176 novih kandidata,
  od kojih sam prihvatio 58.
- **Razmatrano:** panorame od 360 stepeni. Nisu uzete, jer bi ih trebalo posebno ispravljati.

### Pregled okvira
- Nacrtao sam svih 305 okvira. AI ih je pregledao i na pet slika nacrtao nove: 63, 83, 87 i 185 su
  obuhvatale dvije reklame, a na 198 nije bio označen najveći čitljiv bilbord.
- **Koliko se okviri razlikuju:** na 8 nasumičnih slika AI je crtao bez uvida u moje okvire. Prosječno
  preklapanje (IoU) je 0,88, najmanje 0,77. Mapillary okviri na istim slikama imaju 0,86.
- **Originali:** 216 od 305 slika ima veći original, većinom 3840x2160.
- **Izbačene 34 slike:** glavni tekst nije čitljiv, zaklonjen je ili odsječen. Predložio je AI, uz pregled
  originala gdje postoje, a ja sam potvrdio. Slike i njihovi okviri su u `izbaceno.csv`. Skup sada ima 271
  sliku, pa treba bar 29 novih. Redni brojevi u ovom odjeljku su iz `skup.csv` prije izbacivanja.
- **Dopuna skupa:** od 62 nova kandidata prihvatio sam 17. Dodani su u `skup.csv`, koji sada ima
  288 slika. Dvije od njih su novi snimci bilborda koji je već u skupu (373 i 406), što je predložio AI.
- **Druga provjera svih 288 slika:** AI je po dogovoru sa mnom izbacio još 7. Dvije su isti kadar s crvenog
  svjetla, jedna ima arapski tekst, jedna je poderana, a na tri se ne vidi glavni tekst. Ostaje 281.

### Podjela na učenje, odabir i provjeru (`podjela.py`)
- **Izabrano:** oko 62% za učenje, 13% za odabir i 25% za provjeru. Konačno: 201 za učenje, 40 za odabir i 75 za provjeru.
- **Zašto tri dijela:** na "odabiru" se bira kad stati s učenjem i koje su postavke najbolje. Kad bi se to
  biralo na skupu za provjeru, rezultat bi bio bolji nego u stvarnoj upotrebi.
- **Zašto je poštena:** sve slike bliže od 80 m idu u isti dio, jer su oznake istog bilborda bile udaljene do
  72 m. Mreža tako na provjeri ne vidi ni bilbord ni ulicu iz učenja.
- **Kako:** od 3000 nasumičnih podjela uzima se ona s najravnomjernijim godinama. Rezultat mreže se pri tome ne gleda.
- **AI okviri:** pet slika na kojima je okvir nacrtao AI idu samo u učenje.
- **Slabost:** ista reklama može visjeti na dva mjesta u gradu, pa se isti plakat može pojaviti i u učenju i u provjeri.
- **Druga dopuna skupa:** od 114 novih kandidata prihvatio sam 41. AI je izbacio 6 (pet nečitljivih i jedan
  skoro isti snimak). Skup ima 316 fotografija.

### Prepis (`prepisi.py`)
- **Izabrano:** 60 od 75 slika iz provjere i 20 od 40 iz odabira, izvučeno nasumično sa stalnim sjemenom.
- **Zašto nasumično:** kad bi se birale najčitljivije, OCR bi izgledao bolje nego što jeste.
- **Zašto i odabir:** na tih 20 slika porede se OCR alati i jezički modeli. Na 60 iz provjere mjeri se samo
  izabrani, pa rezultat nije namješten izborom.
- **Razmatrano:** svih 75 slika iz provjere. Uzeo sam 60 zbog vremena, a to je i najmanji broj iz zadatka.
- **Pravila:** prepisuje se sve što se može pročitati, red po red, s velikim i malim slovima kao na bilbordu.
  Nečitljivo se preskače i ne pogađa se. Kontakt su telefoni i web adrese.
- **Ko je prepisivao:** dio slika prepisao sam ja, a za ostatak je prijedlog napisao AI, uz moju provjeru i ispravke.
- **Kategorije (popis predložio AI, dogovorili smo se zajedno):** hrana i piće, trgovina, auto, banke i osiguranje, telekom, nekretnine i gradnja, kultura i
  događaji, politika, zdravlje i ljepota, obrazovanje, ostalo.
- **Iste stvari, ista kategorija:** namještaj je trgovina, laminat je nekretnine i gradnja, a TV emisije i prenosi
  su kultura i događaji. Prije toga je ista reklama za Elgrad bila u dvije kategorije.
- **Isti bilbord se prepisuje jednom**, dok ima drugih, da jedna reklama ne utiče više puta na rezultat.
- **Izmjene tokom prepisa:** izbacio sam dvije slike iz provjere na kojima se tekst ne može pročitati. To je
  isto pravilo čitljivosti kao i ranije, a mreža i OCR tada još nisu bili pokrenuti. Skup ima 314 slika:
  201 za učenje, 40 za odabir i 73 za provjeru. Preskočene slike i razlozi su u `prepis_preskoceno.csv`.

### Područje je Kanton, a ne samo grad
- Od 316 slika, 16 je izvan pravougaonika kojim je prvo bio obuhvaćen grad (18,25-18,50 E, 43,80-43,90 N), npr.
  restoran Bijambare. Sve su unutar granice Kantona Sarajevo. Statistike zato važe za Kanton i to treba navesti u radu.

### Folderi
- Skripte sam stavio u `skripte/`, a podatke u `podaci/`. Skripte se pokreću iz glavnog foldera, npr. `python skripte/okviri.py`.

## 2026-12-31

### Odgovori profesora
- Mapillary fotografije su dozvoljene. Izvor i slabiji kvalitet treba opisati i pokazati koliko utiču na rezultat.
- Destilacija je dozvoljena ako je veliki model samo učitelj. Porede se rezultati s njom i bez nje.
- Kombinacija OCR-a i vision modela je dozvoljena ako radi lokalno i čita samo izrez bilborda.

### Mreža (`src/model.py`)
- **Izabrano:** gotovi slojevi ConvNeXt-Tiny naučeni na ImageNetu i moja glava od dvije konvolucije.
- **Zašto gotovi slojevi:** 201 slika za učenje je malo da mreža od nule nauči prepoznavati oblike.
- **Zašto ConvNeXt:** u probi 11 okosnica imao je prosječan IoU 0,585 na odabiru, a ResNet18 0,519. Prosjek je
  zadnjih 5 epoha; ConvNeXt je pokrenut dvaput, ResNet18 jednom. Probnu skriptu napisao je AI, a glava je
  bila nešto drugačija od moje. Skup za provjeru nije korišten.
- **Šta vraća:** slika je podijeljena na 9x16 polja. Svako daje ocjenu, pomak x i y, širinu i visinu.
  Okvir daje polje s najvećom ocjenom.
- **Slabost:** na ulazu 512x288 srednji bilbord je oko 63x44 piksela, a polje je 32x32. Zato ću probati veću sliku.

### Greška pri učenju (`src/ucenje.py`)
- **Izabrano:** zbir tri greške: pogrešno polje (cross entropy), 1 - IoU i 5 * L1.
- **Zašto L1 uz IoU:** kad se okviri ne dodiruju, IoU je 0 bez obzira na udaljenost.
- **Provjera:** na izmišljenom tačnom izlazu greška je skoro 0, a pomjeren okvir ima IoU 0,33, isto kao ručni račun.

### Plan izmjena
- Redom: osnovna mreža, augmentacija, veća slika, destilacija. Poslije svake mjerim IoU na odabiru.
- **Destilacija:** 840 neiskorištenih slika udaljeno je bar 80 m od slika za odabir i provjeru.

### Čitanje teksta: tri modela zajedno
- Dodao sam 12 modela na istih 20 slika odabira. Najbolji pojedinačni je i dalje Qwen3-VL 8B (F1 74%).
- **Izabrano:** DT-OCR, Qwen3-VL 8B i Qwen3.5-9B Artemis zajedno. Riječ ostaje ako su je pročitala bar dva od tri modela.
- **Zašto:** trojka ima F1 84,6%, najviše od svih isprobanih kombinacija. Modeli griješe na različitim riječima, pa
  se greške jednog uglavnom odbace.
- **Slabost:** trojka je izabrana na samo 20 slika, pa rezultat može biti malo predobar. Pravi broj daje provjera na kraju.

### Prvo učenje: osnovna mreža
- **Postavke:** 201 slika na 512x288, 25 epoha, po 8 slika, bez augmentacije i destilacije. Učeno na Kaggleu
  (`src/ucenje.py`), da se ne optereti moja grafička kartica.
- **Rezultat na odabiru:** najbolji prosječan IoU 0,613 (19. epoha), a 78% slika ima IoU preko 0,5. Skup za provjeru nije korišten.
- **Šta se vidi:** od 17. epohe IoU stoji oko 0,60, a greška na učenju i dalje pada (0,25 na 0,15). Mreža tada
  uglavnom uči slike napamet, pa je sljedeća augmentacija.
- **Gdje griješi:** od 40 slika na dvije je potpuno promašila bilbord. Na manjoj polovini bilborda (do 60 piksela
  širine) prosječan IoU je 0,57, a na većoj 0,66.
- Ovo je početna tačka: svaka sljedeća izmjena se poredi s njom.

### Augmentacija
- **Zašto:** imam samo 201 sliku za učenje, a dio je slabije kvalitete. Ne živim u Sarajevu, pa mi je teško uslikati
  300 slika. Izmijenjena slika je za mrežu skoro kao novi kadar istog bilborda.
- **Ogledalo:** tekst bude naopako, ali to ne smeta. Mreža traži bilbord, a tekst čitaju OCR modeli.
- **Izrez do 35%:** simulira drugi kadar i pomjeranje kamere. Bilbord uvijek ostaje cijeli, jer je on ono što mreža
  uči da nađe.
- **Ekspozicija do 1 blende:** simulira tamnije i svjetlije doba dana. Kao fotograf radim u koracima od jedne blende:
  promjena se vidi, a slika ostaje upotrebljiva.
- **Kontrast i balans bijele:** simuliraju različite kamere i toplije ili hladnije svjetlo, npr. ljeto i zimu.
- **Odbačeno:** zamućenje, jer sam mutne slike izbacio već pri izboru. Šum, nagib i jake boje, jer sam procijenio da ne
  bi puno donijeli. To nisam testirao.

### Mreža od nule
- **Zašto:** zadatak dopušta oba načina, pa sam htio sam provjeriti je li prenos učenja stvarno bolji.
- **Rezultat na odabiru (40 slika), s augmentacijom:** gotove težine 0,655 za 25 epoha. Od nule 0,194 za 25 i 0,366 za
  200 epoha.
- **Zaključak:** ostaju gotove težine. Iznenadilo me koliko je dobar rezultat već poslije malo epoha.

## 2027-01-01

### Unakrsna provjera: augmentacija, veća slika i postavke učenja
Mrežu sam provjerio unakrsnom provjerom na 5 dijelova (236 slika), na Kaggleu. Augmentacija je podigla IoU s 0.576 na
0.612, a veća ulazna slika (768x448) na 0.650, oba puta u prosjeku 3 sjemena. Manja brzina učenja, jači weight decay i
zamrzavanje okosnice nisu donijeli dokazano poboljšanje, pa ih nisam uzeo. Najslabiji rezultat je na malim bilbordima.
Kod za ove eksperimente napisao je AI.

### Ulaz 1024x576
Probao sam i ulaz 1024x576, istom unakrsnom provjerom. Sa sjemenom 0 IoU je bio 0.627, a na 768x448 0.655, pa ostaje
768x448. Ni na malim bilbordima nije bilo bolje. Ostala dva sjemena nisam pokretao, jer po mom pravilu izmjena bez
poboljšanja ne ide dalje. Kod za eksperiment napisao je AI.

### Stanje mreže po koracima
Prve rezultate (0,613 i 0,655) mjerio sam na 40 slika odabira i uzimao najbolju epohu. To je premalo slika, a biranje
najbolje epohe daje malo ljepši broj. Zato sam prešao na unakrsnu provjeru i sva stanja mreže izmjerio ponovo na isti
način. Brojevi iz ta dva mjerenja se ne porede.

| Stanje mreže | IoU | Udio > 0,5 | Potpuni promašaji |
|---|---|---|---|
| osnovna, 512x288 | 0,576 | 73% | 29 |
| + augmentacija | 0,612 | 78% | 29 |
| + slika 768x448 | 0,650 | 80% | 21 |

Mjereno na 236 slika podijeljenih na 5 dijelova, prosjek 3 sjemena, zadnja epoha.

### Destilacija i lupa
Probao sam dvije izmjene, istom unakrsnom provjerom na 236 slika i sa 3 sjemena. Kod destilacije mreža prvo uči na 367
slika koje je označio Grounding DINO, a ja pregledao, pa na mojim ručnim okvirima. IoU je porastao s 0,650 na 0,711. Kad
mreža jednako dugo uči samo na ručnim slikama, dobije 0,673, pa dobitak nije samo od dužeg učenja.

Lupa je druga mreža. Ona gleda uvećan izrez oko nađenog bilborda i popravlja okvir. IoU je s njom 0,722, ali ne smanjuje
broj potpunih promašaja.

Lupa okvir uvijek odsiječe na ivicu slike, a ostale mreže ne. Kad se svi okviri odsijeku jednako, destilacija donosi
0,055, a lupa 0,059. Kod za oba eksperimenta napisao je AI.

### Izbor jezičkog modela
Poredio sam 7 otvorenih modela na 60 slika, nijednu iz skupa za provjeru. Modeli su dobili isti OCR tekst i istu
memoriju kao na mojoj kartici (oko 7,3 GB). Mjerio sam pet polja: ko, šta, kategorija, kontakt i jezik. Tačne
vrijednosti popunio sam ručno, a tačnost polja "ko" i "šta" je prema njima ocijenio AI, bez imena modela. I kod za
poređenje je napisao AI.

- **Rezultat:** DeepSeek distill 9B i Defiant Fable 9B 234 od 300, Gemma 4 12B 229, Neutrino-2 221, Qwen3-VL 8B 216.
  Prva tri su izjednačena: razlika je u granicama slučajnosti.
- **Zasad vodi Gemma 4 12B:** kod izjednačenog rezultata biram brži model. Ona odgovara bez razmišljanja, za 3,2 s na
  mojoj kartici.
- **Zašto QAT verzija:** model od 12 milijardi parametara u punoj preciznosti ne stane u 8 GB, pa se mora smanjiti na
  oko 4 bita. Obična kvantizacija to radi poslije učenja i model pritom izgubi dio tačnosti. Kod QAT-a
  (quantization-aware training) model se već pri učenju navikava na 4 bita, pa bi trebao izgubiti manje. Običnu i QAT
  verziju nisam poredio.
- **Veći modeli:** na istih 60 slika probao sam i modele od oko 14 do 16 GB. Najbolji je bio Qwen4 35B s 240 od 300, a
  Gemma 4 12B ima 230 (nejasni odgovori broje se kao pola boda). Razlika nije dokazana: raspon je od 0 do +20. Muse
  Glimmer i Inkling prekinuo sam jer im je trebalo oko 19 s po slici.
- **Izabrano:** Gemma 4 12B. Staje cijela na moju karticu, a dvostruko veći modeli nisu dokazano bolji.

### Cijeli lanac
Konačna mreža je destilacija s lupom. Tri takva para glasaju, a svaka ivica okvira je srednja od tri vrijednosti. U
unakrsnoj provjeri IoU je 0,745.

Lanac (okvir, izrez, čitanje, jezički model) probao sam na 58 prepisanih slika, s okvirima mreža koje te slike nisu
vidjele. S ručnim okvirom F1 teksta je 84,7%, a s okvirom mreže 76,5%. Od 290 polja tačno je 207, a s ručnim okvirom
221. Najviše se gubi kad okvir odsiječe ivicu bilborda.

Zato izrez za čitanje širim za 10% sa svake strane. F1 je u istoj probi porastao sa 76,2% na 79,0%, a kontakt je tačan
na 55 umjesto na 49 slika. Ukupan broj tačnih polja nije dokazano veći (209 prema 206).

Tri modela zajedno čitaju bolje nego sam Qwen3-VL: F1 je 76,5% prema 71,3%. Kod lanca napisao je AI, a ocijenio je i
polja "ko" i "šta".

### Moje pitanje za statistiku
- **Izabrano:** razlikuju li se reklame u centru Sarajeva od reklama dalje od centra?
- **Razmatrano:** prva tri pitanja predložio je AI, a četvrto sam dodao ja.

| Pitanje | Odluka | Zašto |
|---|---|---|
| Centar ili dalje od centra | izabrano | za svaki bilbord imam koordinate, a obje grupe su dovoljno velike za veće razlike |
| Koje vrste reklama najčešće daju telefon ili web | nije izabrano | kad se 253 bilborda podijele na 11 kategorija, neke grupe bi bile premale |
| Koje kategorije najviše koriste engleski | nije izabrano | isti problem s malim grupama |
| 2019. prema 2024-2026. | odbačeno | samo 33 bilborda iz novijih godina, nijedan unutar 3 km od centra i nijedan isti kao 2019. Razlika bi mogla biti zbog mjesta, a ne zbog godine |

- **Centar:** do 3 km zračne linije od Vječne vatre. Tu je 68 bilborda, a dalje 185. Razmatrao sam i 5 km (127 i 126).
  Grupe bi bile jednake, ali bi u centar ušla i naselja izvan njega. Granicu sam odredio prije nego što sam vidio
  rezultate, da je ne bih podesio prema njima.
- **Slabosti:** s ovoliko bilborda mogu dokazati samo razlike od oko 13 procentnih poena ili veće. U centru je 70%
  slika iz 2019, a dalje 50%, pa ću isto poređenje ponoviti samo na slikama iz 2019.

### Veća mreža: ConvNeXt-Small
- **Izabrano:** ConvNeXt-Small umjesto Tiny, za prvu mrežu i za lupu.
- **Pravilo, određeno prije konačnih rezultata:** veća mreža ulazi samo ako je zajedno s lupom bolja od Tiny + lupa i
  ako je cijeli raspon razlike iznad nule.
- **Rezultat (5 dijelova, 3 sjemena):** IoU 0,748 prema 0,732, razlika +0,016 (+0,002 do +0,030). S glasanjem 0,760
  prema 0,745. Potpunih promašaja je 19 prema 20 od 236.
- **Base:** nije izabran. Bez lupe je +0,017, ali raspon dodiruje nulu (-0,000 do +0,033).
- **Slabosti:** dobitak je mali i donja granica je jedva iznad nule. Okviri su precizniji, ali mreža ne nalazi
  primjetno više bilborda.

### Konačno mjerenje na skupu za provjeru
Mrežu, rub, OCR i jezički model zaključao sam prije ovog mjerenja. Skup za provjeru pustio sam jednom, zajedno sa svih
314 slika.
- **Okviri (73 slike):** IoU je 0,790 (raspon 0,714 do 0,842). Na 67 slika je iznad 0,5, a 6 je potpuno promašeno.
  Prosječan okvir ima 0,024.
- **Tekst (60 slika):** F1 je 74,2% s okvirom mreže i 81,0% s ručnim. Sam Qwen3-VL ima 68,0% i 69,4%.
- **Polja s okvirom mreže, pa s ručnim, od 60:** ko 31 i 36, šta 32 i 34, kategorija 40 i 40, jezik 48 i 48, kontakt
  53 i 56.
- **Ocjena polja "ko" i "šta":** ocijenio sam ih sam. Tačno je ako odgovor znači isto ili se na slici vidi da je
  ispravan. AI je zatim provjerio jesam li dosljedan, pa sam promijenio četiri ocjene.
- **Zaključak:** i s ručnim okvirom ostaje većina grešaka, pa su čitanje i jezički model slabiji dio lanca od mreže.
- **Slabosti:** slika je malo, pa su rasponi široki (npr. "ko" 40% do 65%). Dio ocjena je stvar procjene. Kad ime firme
  nije pročitano, model često napiše "nepoznato" ili ime proizvoda.
