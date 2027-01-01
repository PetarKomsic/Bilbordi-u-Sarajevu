"""Cijeli lanac: slika -> okvir -> izrez -> tekst -> podaci o reklami.  (kod napisao AI, 1.1.2027)

    python src/lanac.py <rezultat> odabir              slike iz podjela.csv (ucenje, odabir ili provjera)
    python src/lanac.py <rezultat> slika.jpg folder/   bilo koje slike

Sve se snima u podaci/lanac/<rezultat>/. Korak koji je zavrsen ne radi se ponovo; za novi pocetak obrisati taj folder.
Skup "provjera" se pusta samo jednom, na samom kraju, kad se vise nista ne mijenja.
"""
import csv
import os
import subprocess
import sys
import time
from pathlib import Path

KORIJEN = Path(__file__).resolve().parent.parent
PYTORCH = [Path.home() / "rocm-gfx1012/run.sh", "python"]     # PyTorch podesen za moju karticu
KORACI = [("okviri.csv", PYTORCH + [KORIJEN / "src/okvir.py"]),
          ("tekst.csv", [sys.executable, KORIJEN / "src/citanje.py"]),
          ("reklame.csv", [sys.executable, KORIJEN / "src/reklama.py"])]


def nadji_slike(izvori):
    slike = []
    for izvor in izvori:
        if izvor in ("ucenje", "odabir", "provjera"):
            with open(KORIJEN / "podaci/podjela.csv", encoding="utf-8") as fajl:
                for red in csv.DictReader(fajl):
                    if red["dio"] == izvor:
                        original = KORIJEN / "slike/originali" / red["datoteka"]
                        slike.append(original if original.exists() else KORIJEN / "slike/kandidati" / red["datoteka"])
        elif Path(izvor).is_dir():
            slike += sorted(Path(izvor).glob("*.jpg"))
        else:
            slike.append(Path(izvor))
    return slike


if __name__ == "__main__":
    folder = KORIJEN / "podaci/lanac" / sys.argv[1]
    (folder / "izrezi").mkdir(parents=True, exist_ok=True)
    if not (folder / "slike.csv").exists():
        with open(folder / "slike.csv", "w", newline="", encoding="utf-8") as fajl:
            pisac = csv.writer(fajl)
            pisac.writerow(["datoteka", "putanja"])
            for putanja in nadji_slike(sys.argv[2:]):
                pisac.writerow([putanja.name, os.path.relpath(putanja, KORIJEN)])
    for rezultat, komanda in KORACI:
        if (folder / rezultat).exists():
            print(rezultat, "vec postoji, preskacem")
            continue
        pocetak = time.time()
        # Svaki korak je poseban program: kad zavrsi, memorija kartice je opet prazna.
        if subprocess.run([*komanda, folder], cwd=KORIJEN).returncode != 0:
            (folder / rezultat).unlink(missing_ok=True)      # nedovrsen rezultat se ne smije preskociti kao gotov
            sys.exit(f"korak {rezultat} nije uspio")
        print(f"{rezultat}: {time.time() - pocetak:.0f} s", flush=True)
    print("gotovo:", folder / "reklame.csv")
