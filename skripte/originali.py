"""Za slike iz skup.csv preuzima originale vece od 2048 piksela u folder originali.

    python skripte/originali.py    (moze se prekinuti, nastavlja gdje je stao)

Slike u folderu kandidati se ne mijenjaju. Okviri su od 0 do 1, pa vaze i za original.
"""
import csv
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

from kandidati import NITI, api


def preuzmi(datoteka, token):
    """Vraca sta se desilo sa slikom: preuzeto, nema veceg, drugi omjer ili greska."""
    cilj = f"slike/originali/{datoteka}"
    if os.path.exists(cilj):
        return "preuzeto"
    try:
        slika = api(datoteka.removesuffix(".jpg"), token, "thumb_original_url,width,height")
        if max(slika["width"], slika["height"]) <= 2048:
            return "nema veceg"
        urllib.request.urlretrieve(slika["thumb_original_url"], cilj + ".dio")
        with Image.open(cilj + ".dio") as nova, Image.open(f"slike/kandidati/{datoteka}") as stara:
            if abs(nova.width / nova.height - stara.width / stara.height) > 0.01:
                return "drugi omjer"  # okvir ne bi pao na isto mjesto
        os.replace(cilj + ".dio", cilj)  # tek cijela slika dobija pravo ime
        return "preuzeto"
    except (OSError, KeyError) as greska:
        print(f"  {datoteka}: {greska}")
        return "greska"
    finally:
        if os.path.exists(cilj + ".dio"):
            os.remove(cilj + ".dio")


def main():
    token = os.environ.get("MLY_TOKEN")
    if not token:
        sys.exit("Postavi MLY_TOKEN.")
    with open("podaci/skup.csv", encoding="utf-8") as f:
        datoteke = [r["datoteka"] for r in csv.DictReader(f)]
    os.makedirs("slike/originali", exist_ok=True)
    with ThreadPoolExecutor(NITI) as bazen:
        ishodi = []
        for ishod in bazen.map(lambda d: preuzmi(d, token), datoteke):
            ishodi.append(ishod)
            print(f"\r{len(ishodi)}/{len(datoteke)}", end="", flush=True)
    print()
    for ishod in sorted(set(ishodi)):
        print(f"{ishod}: {ishodi.count(ishod)}")


if __name__ == "__main__":
    main()
