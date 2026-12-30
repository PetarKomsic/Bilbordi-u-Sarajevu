"""Bira slike na kojima je reklama dovoljno velika i preuzima ih u folder kandidati.

    python skripte/kandidati.py        (40 kandidata)
    python skripte/kandidati.py 600    (ukupno 600, nastavlja gdje je stao)
    python skripte/kandidati.py 600 2022    (isto, ali preskace godine novije od 2022)

Ide od najnovije godine prema starijim. Broje se samo slike koje smiju u skup (podrucje.py).
Isti bilbord moze uci po jednom za svaku godinu, jer je na njemu tada obicno druga reklama.
"""
import base64
import csv
import json
import math
import os
import random
import socket
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from podrucje import dozvoljene

MIN_SIRINA, MIN_VISINA = 200, 100  # velicina reklame u stvarnim pikselima originala
MIN_UDIO = 0.07                   # reklama zauzima bar 7% sirine slike, inace je mreza tesko vidi
IVICA = 0.005                     # okvir blize ivici slike znaci da je reklama odsjecena
NITI = 8                          # koliko oznaka se obradjuje odjednom
RAZMAK = 10                       # metara; blize oznake se vode kao isti bilbord
POLJA = ["datoteka", "slika_id", "oznaka_id", "x1", "y1", "x2", "y2"]
CSV = "podaci/kandidati.csv"


def api(putanja, token, polja):
    parametri = urllib.parse.urlencode({"access_token": token, "fields": polja})
    for pokusaj in range(3):
        try:
            with urllib.request.urlopen(f"https://graph.mapillary.com/{putanja}?{parametri}", timeout=20) as o:
                return json.load(o)
        except OSError:
            if pokusaj == 2:
                raise
            time.sleep(1 + pokusaj)


def udaljenost(a, b):
    """Metri izmedju dvije tacke (lon, lat). Za ovako male razmake Zemlja je ravna."""
    metara = 111_200  # duzina jednog stepena geografske sirine
    return math.hypot((a[0] - b[0]) * metara * math.cos(math.radians(a[1])), (a[1] - b[1]) * metara)


def varint(b, i):
    n = pomak = 0
    while True:
        bajt = b[i]
        i += 1
        n |= (bajt & 0x7F) << pomak
        if bajt < 128:
            return n, i
        pomak += 7


def polja_poruke(b):
    """Cita protobuf poruku: vraca parove (broj polja, vrijednost)."""
    i = 0
    while i < len(b):
        kljuc, i = varint(b, i)
        vrsta = kljuc & 7
        if vrsta == 0:
            v, i = varint(b, i)
        elif vrsta == 2:
            duzina, i = varint(b, i)
            v, i = b[i:i + duzina], i + duzina
        else:
            korak = 8 if vrsta == 1 else 4
            v, i = b[i:i + korak], i + korak
        yield kljuc >> 3, v


def okvir(geometrija):
    """Iz Mapillary geometrije (base64 vector tile) vraca x1,y1,x2,y2 od 0 do 1."""
    xs, ys = [], []
    for broj, sloj in polja_poruke(base64.b64decode(geometrija)):
        if broj != 3:
            continue
        dijelovi = list(polja_poruke(sloj))
        raspon = next((v for n, v in dijelovi if n == 5), 4096)
        for n, oblik in dijelovi:
            if n != 2:
                continue
            for m, paket in polja_poruke(oblik):
                if m != 4:
                    continue
                brojevi, i = [], 0
                while i < len(paket):
                    v, i = varint(paket, i)
                    brojevi.append(v)
                i = x = y = 0
                while i < len(brojevi):
                    komanda, koliko = brojevi[i] & 7, brojevi[i] >> 3
                    i += 1
                    if komanda == 7:  # zatvaranje oblika
                        continue
                    for _ in range(koliko):
                        dx, dy = brojevi[i], brojevi[i + 1]
                        x += (dx >> 1) ^ -(dx & 1)
                        y += (dy >> 1) ^ -(dy & 1)
                        xs.append(x / raspon)
                        ys.append(y / raspon)
                        i += 2
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def najbolja_slika(idjevi, token):
    """Od svih slika jedne oznake bira onu s najvecom reklamom, uz prednost kvalitetnijim slikama."""
    najbolja = None
    for sid in idjevi:
        try:
            slika = api(sid, token, "thumb_2048_url,is_pano,width,height,quality_score,"
                        "detections.value,detections.geometry")
            if slika.get("is_pano"):
                continue
            kvalitet = slika.get("quality_score")
            if kvalitet is None:
                kvalitet = 0.5  # Mapillary nema ocjenu za svaku sliku
            for d in slika.get("detections", {}).get("data", []):
                if d["value"] != "object--sign--advertisement":
                    continue
                o = okvir(d["geometry"])
                if not o or min(o) < IVICA or max(o) > 1 - IVICA or o[2] - o[0] < MIN_UDIO:
                    continue
                w = (o[2] - o[0]) * slika["width"]
                h = (o[3] - o[1]) * slika["height"]
                bodovi = w * h * kvalitet
                if w >= MIN_SIRINA and h >= MIN_VISINA and (not najbolja or bodovi > najbolja[0]):
                    najbolja = (bodovi, sid, o, slika["thumb_2048_url"])
        except (OSError, KeyError) as greska:
            print(f"  {sid}: {greska}")
    return najbolja


def main():
    token = os.environ.get("MLY_TOKEN")
    if not token:
        sys.exit("Postavi MLY_TOKEN.")
    cilj = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    do_godine = int(sys.argv[2]) if len(sys.argv) > 2 else 9999
    socket.setdefaulttimeout(20)  # vazi i za preuzimanje slike, koje inace nema ogranicenje

    skup = dozvoljene()
    mjesto, slike_oznake = {}, {}
    for (oid, sid), (godina, lon, lat) in skup.items():
        mjesto[oid] = (lon, lat)
        slike_oznake.setdefault((godina, oid), []).append(sid)

    os.makedirs("slike/kandidati", exist_ok=True)
    gotovi = []
    if os.path.exists(CSV):
        with open(CSV, encoding="utf-8") as f:
            gotovi = list(csv.DictReader(f))
    slike = {r["slika_id"] for r in gotovi}
    zauzeta = [skup[r["oznaka_id"], r["slika_id"]] for r in gotovi if (r["oznaka_id"], r["slika_id"]) in skup]

    def slobodna(godina, oid):
        return all(g != godina or udaljenost(mjesto[oid], (lon, lat)) >= RAZMAK for g, lon, lat in zauzeta)

    random.seed(3)
    red = sorted(slike_oznake)
    random.shuffle(red)
    red = [par for par in red if par[0] <= do_godine]
    red.sort(key=lambda par: -par[0])  # najnovija godina prva, unutar godine slucajno

    with open(CSV, "a", newline="", encoding="utf-8") as f, ThreadPoolExecutor(NITI) as bazen:
        pisac = csv.DictWriter(f, POLJA)
        if not gotovi:
            pisac.writeheader()
        while red and len(zauzeta) < cilj:
            grupa = []
            while red and len(grupa) < NITI:
                par = red.pop(0)
                if slobodna(*par):
                    grupa.append(par)
            if grupa:
                print(f"  trazim: godina {grupa[0][0]}, ostalo oznaka {len(red) + len(grupa)}", flush=True)
            rezultati = bazen.map(
                lambda par: najbolja_slika([x for x in slike_oznake[par] if x not in slike], token), grupa)
            for (godina, oid), n in zip(grupa, rezultati):
                if len(zauzeta) >= cilj or not n or n[1] in slike or not slobodna(godina, oid):
                    continue
                _, sid, o, url = n
                datoteka = f"{sid}.jpg"
                try:
                    urllib.request.urlretrieve(url, f"slike/kandidati/{datoteka}")
                except OSError as greska:
                    print(f"  {sid}: {greska}")
                    continue
                pisac.writerow(dict(zip(POLJA, [datoteka, sid, oid, *[f"{v:.4f}" for v in o]])))
                f.flush()
                slike.add(sid)
                zauzeta.append((godina, *mjesto[oid]))
                print(f"{len(zauzeta)}/{cilj} ({godina})", flush=True)


if __name__ == "__main__":
    main()
