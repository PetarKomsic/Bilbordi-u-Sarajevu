from pathlib import Path
from PIL import Image
import numpy as np
import torch
import csv
from torch.utils.data import Dataset

SIRINA = 512
VISINA = 288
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

class Bilbordi(Dataset):
    def __init__(self,dio):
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
        ime = self.imena[i]
        tenzor = u_tenzor(self.slike[i])
        okvir = torch.tensor(okviri[ime])
        return tenzor, okvir

if __name__ == "__main__":
    ucenje = Bilbordi("ucenje")
    print(len(ucenje))
    tenzor, okvir = ucenje[0]
    print(tenzor.shape, okvir)