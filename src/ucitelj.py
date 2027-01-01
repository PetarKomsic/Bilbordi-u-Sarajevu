"""Ucitelj (Grounding DINO) na svakoj slici nadje bilbord i upise okvir i ocjenu.

    python src/ucitelj.py <folder sa slikama> <rezultat.csv>
"""
import csv
import sys
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor

IME = "IDEA-Research/grounding-dino-base"


def nadji_bilbord(slika, obrada, model):
    """Vraca okvir s najvecom ocjenom (x1, y1, x2, y2 od 0 do 1) i tu ocjenu."""
    ulaz = obrada(images=slika, text=[["a billboard"]], return_tensors="pt").to(model.device)
    with torch.no_grad():
        izlaz = model(**ulaz)

    ocjene = izlaz.logits[0].sigmoid().max(dim=1).values
    i = ocjene.argmax()

    x, y, s, v = izlaz.pred_boxes[0, i].tolist()

    okvir = [x-s/2, y-v/2, x+s/2, y+v/2]

    return okvir, ocjene[i].item()


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    rezultat = sys.argv[2]
    obrada = AutoProcessor.from_pretrained(IME)
    model = AutoModelForZeroShotObjectDetection.from_pretrained(IME).to("cuda").eval()

    with open(rezultat, "w", newline="") as fajl:
        pisac = csv.writer(fajl)
        pisac.writerow(["datoteka", "x1", "y1", "x2", "y2", "ocjena"])
        for putanja in sorted(folder.rglob("*.jpg")):
            slika = Image.open(putanja).convert("RGB")
            okvir, ocjena = nadji_bilbord(slika, obrada, model)
            pisac.writerow([putanja.name, *okvir, ocjena])
