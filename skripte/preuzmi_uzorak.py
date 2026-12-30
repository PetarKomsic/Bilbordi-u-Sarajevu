"""Preuzme po jednu sliku za 30 nasumicnih reklamnih oznaka iz reklame.csv.

Pokretanje (MLY_TOKEN mora biti postavljen):
    python skripte/preuzmi_uzorak.py
"""
import csv
import json
import os
import random
import sys
import urllib.parse
import urllib.request

BROJ = 30


def info(slika_id, token):
    parametri = urllib.parse.urlencode({"access_token": token, "fields": "thumb_2048_url,is_pano"})
    with urllib.request.urlopen(f"https://graph.mapillary.com/{slika_id}?{parametri}", timeout=60) as odgovor:
        return json.load(odgovor)


def main():
    token = os.environ.get("MLY_TOKEN")
    if not token:
        sys.exit("Postavi MLY_TOKEN.")

    oznake = {}
    with open("podaci/reklame.csv", encoding="utf-8") as f:
        for red in csv.DictReader(f):
            oznake.setdefault(red["oznaka_id"], []).append(red["slika_id"])

    random.seed(2)
    redoslijed = sorted(oznake)
    random.shuffle(redoslijed)
    os.makedirs("slike/uzorak", exist_ok=True)
    preuzete = set()

    for oid in redoslijed:
        if len(preuzete) == BROJ:
            break
        kandidati = random.sample(oznake[oid], min(3, len(oznake[oid])))
        for sid in kandidati:
            if sid in preuzete:
                continue
            try:
                podaci = info(sid, token)
                if podaci.get("is_pano"):
                    continue
                urllib.request.urlretrieve(podaci["thumb_2048_url"],
                                           f"slike/uzorak/{len(preuzete) + 1:02d}_{sid}.jpg")
            except (OSError, KeyError) as greska:
                print(f"{sid}: {greska}")
                continue
            preuzete.add(sid)
            print(f"{len(preuzete)}/{BROJ}", flush=True)
            break

    print(f"Preuzeto {len(preuzete)} slika u folder slike/uzorak")


if __name__ == "__main__":
    main()
