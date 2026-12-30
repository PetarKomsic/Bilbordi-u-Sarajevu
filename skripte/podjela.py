"""Dijeli skup.csv na ucenje, odabir i provjeru i upisuje podjela.csv.

    python skripte/podjela.py             (samo ako podjela.csv jos ne postoji)
    python skripte/podjela.py --ponovo    (nova podjela; ne koristiti nakon prvog ucenja mreze)

ucenje   - iz ovih slika mreza uci
odabir   - na njima se bira kad stati s ucenjem i koje su postavke najbolje
provjera - gledaju se tek na kraju, iz njih su brojevi u radu

Slike blize od 80 m idu u isti dio. Isti bilbord zato nikad nije i u ucenju i u provjeri.
"""
import csv
import os
import random
import sys
from collections import Counter

from kandidati import udaljenost

RAZMAK = 80  # metara; oznake istog bilborda bile su udaljene do 72 m
UDIO = {"ucenje": 0.62, "odabir": 0.13, "provjera": 0.25}
POKUSAJA = 3000
# Okvire na ovim slikama nacrtao je AI, pa smiju samo u ucenje.
AI_OKVIRI = {
    "307117837610388.jpg",
    "1711426906217358.jpg",
    "1055718186727128.jpg",
    "217632113192634.jpg",
    "1040875803112352.jpg",
}


def ucitaj(putanja):
    with open(putanja, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def mjesta(slike, lokacija):
    """Svakoj slici daje broj mjesta. Slike su na istom mjestu ako su blizu ili pokazuju isti bilbord."""
    mjesto = list(range(len(slike)))
    for i, a in enumerate(slike):
        for j, b in enumerate(slike[:i]):
            if mjesto[i] != mjesto[j] and (a["bilbord"] == b["bilbord"] or
                                           udaljenost(lokacija[i], lokacija[j]) < RAZMAK):
                staro, novo = mjesto[i], mjesto[j]
                mjesto = [novo if m == staro else m for m in mjesto]  # spoji dvije grupe
    return mjesto


def podijeli(slike, mjesto):
    """Isproba mnogo nasumicnih podjela i vraca onu u kojoj su godine najravnomjernije rasporedjene."""
    ukupno = Counter(s["godina"] for s in slike)
    samo_ucenje = {m for s, m in zip(slike, mjesto) if s["datoteka"] in AI_OKVIRI}
    grupe = sorted(set(mjesto) - samo_ucenje)
    random.seed(1)
    najbolja, najmanja = None, None
    for _ in range(POKUSAJA):
        dio = dict.fromkeys(samo_ucenje, "ucenje")
        dio.update(zip(grupe, random.choices(list(UDIO), UDIO.values(), k=len(grupe))))
        broj = Counter((dio[m], s["godina"]) for s, m in zip(slike, mjesto))
        greska = sum(abs(broj[d, g] - UDIO[d] * n) for d in UDIO for g, n in ukupno.items())
        if najmanja is None or greska < najmanja:
            najbolja, najmanja = dio, greska
    return [najbolja[m] for m in mjesto]


def main():
    if os.path.exists("podaci/podjela.csv") and sys.argv[1:] != ["--ponovo"]:
        sys.exit("podjela.csv vec postoji. Za novu podjelu: python skripte/podjela.py --ponovo")
    slike = ucitaj("podaci/skup.csv")
    oznaka = {k["datoteka"]: k["oznaka_id"] for k in ucitaj("podaci/kandidati.csv")}
    tacka = {r["oznaka_id"]: (float(r["lon"]), float(r["lat"])) for r in ucitaj("podaci/reklame.csv")}
    lokacija = [tacka[oznaka[s["datoteka"]]] for s in slike]
    mjesto = mjesta(slike, lokacija)
    dijelovi = podijeli(slike, mjesto)

    for i in range(len(slike)):  # provjera pravila prije upisa
        for j in range(i):
            if dijelovi[i] != dijelovi[j]:
                assert udaljenost(lokacija[i], lokacija[j]) >= RAZMAK
                assert slike[i]["bilbord"] != slike[j]["bilbord"]

    with open("podaci/podjela.csv", "w", newline="", encoding="utf-8") as f:
        pisac = csv.writer(f)
        pisac.writerow(["datoteka", "dio"])
        pisac.writerows(zip((s["datoteka"] for s in slike), dijelovi))
    print(f"Slika: {len(slike)}, mjesta: {len(set(mjesto))}")
    for d in UDIO:
        godine = Counter(s["godina"] for s, x in zip(slike, dijelovi) if x == d)
        print(f"{d}: {dijelovi.count(d)}  {dict(sorted(godine.items()))}")


if __name__ == "__main__":
    main()
