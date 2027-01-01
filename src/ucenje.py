import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from podaci import Bilbordi, KORIJEN
from model import Mreza
import random
import sys


def nadji_polje(okviri, redova, kolona):
    """Za svaki okvir vraća red i kolonu polja u kojem je sredina bilborda."""
    sredinaX = (okviri[:, 0] + okviri[:, 2]) / 2
    sredinaY = (okviri[:, 1] + okviri[:, 3]) / 2
    k = (sredinaX * kolona).long()
    r = (sredinaY * redova).long()
    return r,k
def u_okvir(izlaz, r, k):
    """Iz polja (r, k) procita 4 broja i pretvori ih u okvir x1, y1, x2, y2."""
    redova, kolona = izlaz.shape[2:]
    slika = torch.arange(len(izlaz), device=izlaz.device)
    b = izlaz[slika, 1:, r, k].sigmoid()

    sredinaX = (k + b[:, 0]) / kolona
    sredinaY = (r + b[:, 1]) / redova
    sirina = b[:, 2]
    visina = b[:, 3]

    x1 = sredinaX - sirina / 2
    y1 = sredinaY - visina / 2
    x2 = sredinaX + sirina / 2
    y2 = sredinaY + visina / 2
    return torch.stack([x1, y1, x2, y2], dim=1)

def iou(a, b):
    """Preklapanje okvira a i b, od 0 do 1"""
    lijevo = torch.max(a[:, 0], b[:, 0])
    gore = torch.max(a[:, 1], b[:, 1])
    desno = torch.min(a[:, 2], b[:, 2])
    dole = torch.min(a[:, 3], b[:, 3])
    presjek = (desno - lijevo).clamp(min=0) * (dole - gore).clamp(min=0)
    povrsina_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])
    povrsina_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return presjek / (povrsina_a + povrsina_b - presjek)

def greska(izlaz, okviri):
    """Jedan broj: koliko je mreža promašila na ovim slikama."""
    redova, kolona = izlaz.shape[2:]
    r, k = nadji_polje(okviri, redova, kolona)

    ocjene = izlaz[:, 0].flatten(1)
    polje = r*kolona + k
    greska_polja = F.cross_entropy(ocjene, polje)

    pogodak = u_okvir(izlaz, r, k)
    greska_iou = (1 - iou(pogodak, okviri)).mean()
    greska_l1 = F.l1_loss(pogodak, okviri)
    return greska_polja + greska_iou + greska_l1*5

def ocijeni(mreza, ucitavac, uredjaj):
    """Prosječan IoU i udio slika s IoU preko 0.5"""
    mreza.eval()
    rezultati = []
    with torch.no_grad():
        for slike, okviri in ucitavac:
            izlaz = mreza(slike.to(uredjaj))
            kolona = izlaz.shape[3]
            polje = izlaz[:, 0].flatten(1).argmax(dim=1)
            r = polje // kolona
            k = polje % kolona
            pogodak = u_okvir(izlaz, r, k)
            rezultati.append(iou(pogodak, okviri.to(uredjaj)))
    rezultati = torch.cat(rezultati)
    return rezultati.mean().item(), (rezultati > 0.5).float().mean().item()

def uci(ime, epoha, gotove, pocetak=None):
    uredjaj = "cuda"
    torch.manual_seed(0)
    random.seed(0)
    ucenje = DataLoader(Bilbordi("ucenje"), batch_size=8, shuffle=True)
    odabir = DataLoader(Bilbordi("odabir"), batch_size=8, shuffle=False)
    mreza = Mreza(gotove).to(uredjaj)
    if pocetak is not None:
        tezine = torch.load(pocetak, map_location=uredjaj)
        mreza.load_state_dict(tezine)
    lr_okosnice = 1e-4 if gotove else 1e-3
    optimizator = torch.optim.AdamW([
        {"params": mreza.okosnica.parameters(), "lr": lr_okosnice},
        {"params": mreza.glava.parameters(), "lr": 1e-3},
    ])
    opadanje = torch.optim.lr_scheduler.CosineAnnealingLR(optimizator, T_max = epoha)
    najbolji = 0
    for e in range(epoha):
        mreza.train()
        zbir = 0
        for slike, okviri in ucenje:
            slike, okviri = slike.to(uredjaj), okviri.to(uredjaj)
            g = greska(mreza(slike), okviri)
            optimizator.zero_grad()
            g.backward()
            optimizator.step()
            zbir += g.item()
        opadanje.step()

        prosjek, udio = ocijeni(mreza, odabir, uredjaj)
        print(e + 1, round(zbir / len(ucenje), 3), round(prosjek, 3), round(udio, 2))
        if prosjek > najbolji:
            najbolji = prosjek
            torch.save(mreza.state_dict(), KORIJEN / (ime + ".pt"))
    print("najbolji IoU na odabiru:", round(najbolji, 3))

def test():
    okviri = torch.tensor([[0.25, 0.30, 0.45, 0.50], [0.50, 0.10, 0.70, 0.30]])
    r, k = nadji_polje(okviri, 9, 16)
    print(r, k)
    izlaz = torch.zeros(2, 5, 9, 16)   # lazni izlaz mreze
    izlaz[0, 1:, 3, 5] = torch.logit(torch.tensor([0.6, 0.6, 0.2, 0.2]))
    izlaz[1, 1:, 1, 9] = torch.logit(torch.tensor([0.6, 0.8, 0.2, 0.2]))
    print(u_okvir(izlaz, r, k))
    pomjeren = okviri + torch.tensor([0.1, 0, 0.1, 0])  # udesno za 0.1
    print(iou(okviri, okviri), iou(okviri, pomjeren))
    print(greska(izlaz, okviri))
    izlaz[0, 0, 3, 5] = 10  # velika ocjena tacnom polju
    izlaz[1, 0, 1, 9] = 10
    print(greska(izlaz, okviri))

if __name__ == "__main__":
    ime = sys.argv[1]
    epoha = int(sys.argv[2])
    gotove = sys.argv[3] == "gotove"
    pocetak = None
    if len(sys.argv) > 4:
        pocetak = sys.argv[4]
    uci(ime, epoha, gotove, pocetak)
