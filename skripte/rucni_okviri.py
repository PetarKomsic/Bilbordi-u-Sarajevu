"""Pripremi folder lanca u kojem su okviri rucni umjesto okvira mreze.  (kod napisao AI, 2.1.2027)

    python skripte/rucni_okviri.py
    python src/lanac.py provjera_rucni

Izrez se pravi istom funkcijom i s istim rubom od 10% kao u lancu, pa je jedina razlika ciji je okvir.
"""
import csv
import sys
from pathlib import Path

from PIL import Image

sys.path[:0] = ["src", "skripte"]
from ocr_mjera import ucitaj
from okvir import izrezi

IZLAZ = Path("podaci/lanac/provjera_rucni")
STRANE = ["x1", "y1", "x2", "y2"]

if __name__ == "__main__":
    (IZLAZ / "izrezi").mkdir(parents=True)
    podjela, okviri = ucitaj("podaci/podjela.csv"), ucitaj("podaci/okviri.csv")
    putanje = ucitaj("podaci/lanac/sve314/slike.csv")
    slike = [d for d in ucitaj("podaci/prepisi.csv") if podjela[d]["dio"] == "provjera"]
    with open(IZLAZ / "slike.csv", "w", newline="", encoding="utf-8") as s, \
         open(IZLAZ / "okviri.csv", "w", newline="", encoding="utf-8") as o:
        pisac_slika, pisac_okvira = csv.writer(s), csv.writer(o)
        pisac_slika.writerow(["datoteka", "putanja"])
        pisac_okvira.writerow(["datoteka", *STRANE])
        for d in slike:
            okvir = [float(okviri[d][k]) for k in STRANE]
            izrezi(Image.open(putanje[d]["putanja"]).convert("RGB"), okvir).save(IZLAZ / "izrezi" / d, quality=95)
            pisac_slika.writerow([d, putanje[d]["putanja"]])
            pisac_okvira.writerow([d, *okvir])
    print(len(slike), "slika")
