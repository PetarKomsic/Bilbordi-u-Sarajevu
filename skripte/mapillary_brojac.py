"""Broji reklamne oznake koje je Mapillary prepoznao u Kantonu Sarajevo i okolini.

Pokretanje:
    export MLY_TOKEN="tvoj_token"
    python skripte/mapillary_brojac.py
"""
import csv
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

# Okvir oko cijelog Kantona Sarajevo: zapad, jug, istok, sjever. Tacnu granicu provjerava podrucje.py.
ZAPAD, JUG, ISTOK, SJEVER = 18.00, 43.55, 18.65, 44.15
KORAK = 0.05  # API trazi male okvire, pa se podrucje dijeli na celije
LIMIT = 2000
neuspjele = []


def dohvati(bbox, token):
    parametri = urllib.parse.urlencode({
        "access_token": token,
        "bbox": ",".join(f"{v:.4f}" for v in bbox),
        "object_values": "object--sign--advertisement",
        "fields": "id,geometry,images",
        "limit": LIMIT,
    })
    url = f"https://graph.mapillary.com/map_features?{parametri}"
    with urllib.request.urlopen(url, timeout=60) as odgovor:
        return json.load(odgovor).get("data", [])


def skupi(bbox, token, dubina=0):
    """Ako server vrati gresku ili je celija puna, podijeli je na 4 manje."""
    try:
        podaci = dohvati(bbox, token)
    except urllib.error.HTTPError as greska:
        if greska.code < 500:
            sys.exit(f"Server odbija zahtjev ({greska}). Provjeri token.")
        podaci, problem = None, str(greska)
    except OSError as greska:
        podaci, problem = None, str(greska)
    if podaci is not None and len(podaci) < LIMIT:
        return podaci
    if dubina == 3:
        if podaci is None:
            neuspjele.append(bbox)
            print(f"  preskacem {bbox[0]:.4f},{bbox[1]:.4f}: {problem}")
            return []
        print("  celija je i dalje puna, dio oznaka nedostaje")
        return podaci
    z, j, i, s = bbox
    x, y = (z + i) / 2, (j + s) / 2
    rezultat = []
    for dio in ((z, j, x, y), (x, j, i, y), (z, y, x, s), (x, y, i, s)):
        rezultat += skupi(dio, token, dubina + 1)
    return rezultat


def datumi(idjevi, token):
    """Za najvise 50 slika vraca {id: datum snimanja}. Mapillary vrijeme daje u milisekundama."""
    parametri = urllib.parse.urlencode({
        "access_token": token, "image_ids": ",".join(idjevi), "fields": "id,captured_at"})
    for pokusaj in range(4):
        try:
            with urllib.request.urlopen(f"https://graph.mapillary.com/images?{parametri}", timeout=60) as odgovor:
                podaci = json.load(odgovor)["data"]
            return {s["id"]: datetime.fromtimestamp(s["captured_at"] / 1000, timezone.utc).date().isoformat()
                    for s in podaci if s.get("captured_at")}
        except OSError as greska:
            problem = greska
            time.sleep(2 ** pokusaj)
    print(f"  datumi nisu ucitani za {len(idjevi)} slika: {problem}")
    return {}


def main():
    token = os.environ.get("MLY_TOKEN")
    if not token:
        sys.exit("Postavi MLY_TOKEN.")

    oznake = {}
    nx = round((ISTOK - ZAPAD) / KORAK)
    ny = round((SJEVER - JUG) / KORAK)
    for i in range(nx):
        for j in range(ny):
            bbox = (ZAPAD + i * KORAK, JUG + j * KORAK,
                    ZAPAD + (i + 1) * KORAK, JUG + (j + 1) * KORAK)
            for o in skupi(bbox, token):
                oznake[o["id"]] = o
            print(f"Celija {i * ny + j + 1}/{nx * ny}: ukupno {len(oznake)} oznaka", flush=True)

    redovi, slike = [], {}
    for oid, o in oznake.items():
        lon, lat = o["geometry"]["coordinates"]
        lista = o.get("images", [])
        if isinstance(lista, dict):
            lista = lista.get("data", [])
        for s in lista:
            slike[s["id"]] = f"https://www.mapillary.com/app/?pKey={s['id']}"
            redovi.append([oid, lon, lat, s["id"], slike[s["id"]]])

    print("Ucitavam datume snimanja...", flush=True)
    idjevi, datum = sorted(slike), {}
    with ThreadPoolExecutor(4) as bazen:
        for dio in bazen.map(lambda i: datumi(idjevi[i:i + 50], token), range(0, len(idjevi), 50)):
            datum.update(dio)

    redovi = [red + [datum.get(red[3], "")] for red in redovi]
    if os.path.exists("podaci/reklame.csv"):  # zadrzi i ranije oznake, jer su neke slike vec u skupu
        ima = {(red[0], red[3]) for red in redovi}
        with open("podaci/reklame.csv", encoding="utf-8") as f:
            redovi += [r for r in list(csv.reader(f))[1:] if (r[0], r[3]) not in ima]

    with open("podaci/reklame.csv", "w", newline="", encoding="utf-8") as f:
        pisac = csv.writer(f)
        pisac.writerow(["oznaka_id", "lon", "lat", "slika_id", "link", "captured_at"])
        pisac.writerows(redovi)

    if neuspjele:
        print(f"Nepotpuno: {len(neuspjele)} malih celija nije ucitano.")
    print(f"Reklamnih oznaka: {len(oznake)}")
    print(f"Razlicitih slika: {len(slike)}, bez datuma: {len(slike) - len(datum)}")
    random.seed(1)
    uzorak = random.sample(sorted(slike.values()), min(30, len(slike)))
    with open("podaci/uzorak.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(uzorak) + "\n")
    print("Detalji su u reklame.csv, 30 linkova za provjeru u uzorak.txt")


if __name__ == "__main__":
    main()
