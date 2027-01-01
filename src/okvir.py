"""Korak 1: mreza nadje bilbord na slici, a iz originala se izreze samo bilbord.  (kod napisao AI, 1.1.2027)

Tri para mreza rade isto, a konacna ivica je srednja od tri vrijednosti (medijana).
U svakom paru prva mreza nadje okvir na cijeloj slici, a druga (lupa) ga popravi na uvecanom izrezu.
"""
import csv
import sys
from statistics import median

import torch
from PIL import Image

from model import Mreza
from podaci import KORIJEN, SIRINA, VISINA, np, u_tenzor
from ucenje import u_okvir

TEZINE = KORIJEN / "tezine"   # destilacija_s0.pt, lupa_s0.pt, ... (nisu u repou jer su prevelike)
SJEMENA = [0, 1, 2]
ULAZ_LUPE = 384      # lupa gleda izrez 384x384
UVECANJE = 2.5       # izrez za lupu je 2.5 puta veci od nadjenog bilborda
NAJVECA = 1920       # lupa je ucila na slikama smanjenim na ovu sirinu
RUB = 0.10           # izrez za citanje je sa svake strane siri za 10% okvira, da ne ispadne tekst uz ivicu


def ucitaj_mrezu(ime, uredjaj):
    mreza = Mreza(gotove=False)
    mreza.load_state_dict(torch.load(TEZINE / f"{ime}.pt", map_location="cpu"))
    return mreza.to(uredjaj).eval()


def pogledaj(mreza, slika):
    """Pusti sliku kroz mrezu i vrati okvir (x1, y1, x2, y2 od 0 do 1) iz polja s najvecom ocjenom."""
    uredjaj = next(mreza.parameters()).device
    with torch.no_grad():
        izlaz = mreza(u_tenzor(np.array(slika))[None].to(uredjaj))
    kolona = izlaz.shape[3]
    polje = izlaz[:, 0].flatten(1).argmax(dim=1)
    return u_okvir(izlaz, polje // kolona, polje % kolona)[0].tolist()


def popravi(lupa, slika, okvir):
    """Izreze kvadrat oko okvira, pusti ga kroz lupu i novi okvir vrati u koordinate cijele slike."""
    x1, y1, x2, y2 = okvir
    strana = UVECANJE * max((x2 - x1) * slika.width, (y2 - y1) * slika.height)
    strana = max(32, round(strana))
    lijevo = round((x1 + x2) / 2 * slika.width - strana / 2)
    gore = round((y1 + y2) / 2 * slika.height - strana / 2)
    izrez = slika.crop((lijevo, gore, lijevo + strana, gore + strana)).resize((ULAZ_LUPE, ULAZ_LUPE))

    x1, y1, x2, y2 = pogledaj(lupa, izrez)
    novi = [(x1 * strana + lijevo) / slika.width, (y1 * strana + gore) / slika.height,
            (x2 * strana + lijevo) / slika.width, (y2 * strana + gore) / slika.height]
    return [min(1, max(0, v)) for v in novi]     # okvir ne smije preci ivicu slike


def nadji_okvir(parovi, slika):
    mala = slika.resize((SIRINA, VISINA))
    srednja = slika
    if slika.width > NAJVECA:
        srednja = slika.resize((NAJVECA, round(slika.height * NAJVECA / slika.width)))
    okviri = [popravi(lupa, srednja, pogledaj(prva, mala)) for prva, lupa in parovi]
    return [median(vrijednosti) for vrijednosti in zip(*okviri)]


def izrezi(slika, okvir):
    x1, y1, x2, y2 = okvir
    rub_x, rub_y = RUB * (x2 - x1), RUB * (y2 - y1)
    x1, y1 = max(0, x1 - rub_x), max(0, y1 - rub_y)
    x2, y2 = min(1, x2 + rub_x), min(1, y2 + rub_y)
    return slika.crop((round(x1 * slika.width), round(y1 * slika.height),
                       round(x2 * slika.width), round(y2 * slika.height)))


if __name__ == "__main__":
    folder = sys.argv[1]                         # folder lanca; lanac.py ga pripremi
    uredjaj = "cuda" if torch.cuda.is_available() else "cpu"
    parovi = [(ucitaj_mrezu(f"destilacija_s{s}", uredjaj), ucitaj_mrezu(f"lupa_s{s}", uredjaj)) for s in SJEMENA]
    with open(f"{folder}/slike.csv", encoding="utf-8") as fajl:
        slike = list(csv.DictReader(fajl))
    with open(f"{folder}/okviri.csv", "w", newline="", encoding="utf-8") as fajl:
        pisac = csv.writer(fajl)
        pisac.writerow(["datoteka", "x1", "y1", "x2", "y2"])
        for red in slike:
            slika = Image.open(red["putanja"]).convert("RGB")
            okvir = nadji_okvir(parovi, slika)
            izrezi(slika, okvir).save(f"{folder}/izrezi/{red['datoteka']}", quality=95)
            pisac.writerow([red["datoteka"], *[round(v, 5) for v in okvir]])
    print(f"okviri: {len(slike)} slika")
