"""Odredjuje koje slike ulaze u skup: iz Kantona Sarajevo i snimljene od OD_GODINE.

    python skripte/podrucje.py    (ispise koliko je slika za skup, a koliko u rezervi)

Granica je iz OpenStreetMapa (relacija 2528151), kao lista tacaka [lon, lat].
"""
import csv
import json

OD_GODINE = 2019


def unutra(x, y, granica):
    """Povuce polupravu od tacke udesno: neparan broj presjeka s granicom znaci da je tacka unutra."""
    rezultat = False
    for (x1, y1), (x2, y2) in zip(granica, granica[1:]):
        if (y1 > y) != (y2 > y) and x < x1 + (x2 - x1) * (y - y1) / (y2 - y1):
            rezultat = not rezultat
    return rezultat


def dozvoljene():
    """Vraca {(oznaka_id, slika_id): (godina, lon, lat)} za sve sto smije u skup."""
    with open("podaci/granica_kantona.json", encoding="utf-8") as f:
        granica = json.load(f)
    with open("podaci/reklame.csv", encoding="utf-8") as f:
        redovi = list(csv.DictReader(f))
    lokacije = {r["oznaka_id"]: (float(r["lon"]), float(r["lat"])) for r in redovi}
    kanton = {o for o, (lon, lat) in lokacije.items() if unutra(lon, lat, granica)}
    return {(r["oznaka_id"], r["slika_id"]): (int(r["captured_at"][:4]), *lokacije[r["oznaka_id"]])
            for r in redovi if r["oznaka_id"] in kanton and int(r["captured_at"][:4] or 0) >= OD_GODINE}


if __name__ == "__main__":
    kvadrat = [[0, 0], [2, 0], [2, 2], [0, 2], [0, 0]]
    assert unutra(1, 1, kvadrat) and not unutra(3, 1, kvadrat) and not unutra(-1, 1, kvadrat)
    skup = dozvoljene()
    with open("podaci/ocjene.csv", encoding="utf-8") as f:
        ocjene = dict(csv.reader(f))
    with open("podaci/kandidati.csv", encoding="utf-8") as f:
        slike = list(csv.DictReader(f))
    for ime, dio in (("Za skup", [s for s in slike if (s["oznaka_id"], s["slika_id"]) in skup]),
                     ("Rezerva", [s for s in slike if (s["oznaka_id"], s["slika_id"]) not in skup])):
        ocijenjene = [ocjene[s["datoteka"]] for s in dio if s["datoteka"] in ocjene]
        print(f"{ime}: {len(dio)} slika, ocijenjeno {len(ocijenjene)}, da {ocijenjene.count('da')}")
