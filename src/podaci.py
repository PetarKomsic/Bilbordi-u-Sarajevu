from pathlib import Path
from PIL import Image
import numpy as np
import torch
import csv
from torch.utils.data import Dataset
import math
import random


SIRINA = 768
VISINA = 448
KORIJEN = Path(__file__).resolve().parent.parent

PROSJEK = torch.tensor([0.485, 0.456, 0.406]).view(3,1,1)
DEVIJACIJA = torch.tensor([0.229, 0.224, 0.225]).view(3,1,1)
def u_tenzor(brojevi):
    tenzor = torch.from_numpy(brojevi)
    tenzor = tenzor.permute(2, 0, 1)
    tenzor = tenzor.float() / 255
    tenzor = (tenzor - PROSJEK) / DEVIJACIJA
    return tenzor

okviri = {}

with open(KORIJEN / "podaci" / "okviri.csv") as fajl:
    for red in csv.DictReader(fajl):
        ime = red["datoteka"]
        x1 = float(red["x1"])
        y1 = float(red["y1"])
        x2 = float(red["x2"])
        y2 = float(red["y2"])
        okviri[ime] = [x1,y1,x2,y2]


def nadji_sliku(ime):
    putanja = KORIJEN / "slike" / "originali" / ime
    if putanja.exists():
        return putanja
    return KORIJEN / "slike" / "kandidati" / ime

def promijeni_boje(slika):
    """Nasumicna ekspozicija, kontrast i balans bijele."""
    blende = random.uniform(-1,1)
    kontrast = random.uniform(0.8, 1.2)
    toplina = random.uniform(-0.1, 0.1)
    slika = slika / 255
    slika = slika * 2 ** (blende / 2.2)
    slika = (slika - 0.5) * kontrast + 0.5
    slika = slika * [1 + toplina, 1, 1 - toplina]
    return (slika * 255).clip(0, 255).astype(np.uint8)

def prosiri(slika, okvir):
    """Nasumicno ogledalo, izrez i svjetlina. Bilbord uvijek ostaje cijeli"""
    x1, y1, x2, y2 = okvir
    if random.random() < 0.5:
        slika = slika[:, ::-1]
        x1,x2 = 1 - x2, 1- x1
    lijevo = int(min(random.uniform(0,0.35), x1) * SIRINA)
    gore = int(min(random.uniform(0, 0.35), y1) * VISINA)
    desno = math.ceil(max(1 - random.uniform(0, 0.35), x2) * SIRINA)
    dole = math.ceil(max(1 - random.uniform(0, 0.35), y2) * VISINA)

    izrez = Image.fromarray(slika[gore:dole, lijevo:desno])
    slika = np.array(izrez.resize((SIRINA,VISINA)))
    x1 = (x1 * SIRINA - lijevo) / (desno - lijevo)
    x2 = (x2 * SIRINA - lijevo) / (desno - lijevo)
    y1 = (y1 * VISINA - gore) / (dole - gore)
    y2 = (y2 * VISINA - gore) / (dole - gore)
    return promijeni_boje(slika), [x1, y1, x2, y2]

class Bilbordi(Dataset):
    def __init__(self,dio):
        self.dio = dio
        self.imena = []
        with open(KORIJEN / "podaci" / "podjela.csv") as fajl:
            for red in csv.DictReader(fajl):
                if red["dio"] == dio:
                    self.imena.append(red["datoteka"])
        self.slike = []
        for ime in self.imena:
            slika = Image.open(nadji_sliku(ime)).convert("RGB")
            self.slike.append(np.array(slika.resize((SIRINA,VISINA))))

    def __len__(self):
        return len(self.imena)

    def __getitem__(self, i):
        slika = self.slike[i]
        okvir = okviri[self.imena[i]]
        if self.dio == "ucenje":
            slika, okvir = prosiri(slika, okvir)
        return u_tenzor(slika), torch.tensor(okvir)

if __name__ == "__main__":
    ucenje = Bilbordi("ucenje")
    print(len(ucenje))
    tenzor, okvir = ucenje[0]
    print(tenzor.shape, okvir)