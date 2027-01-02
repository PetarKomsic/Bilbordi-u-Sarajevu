"""Konacna tacnost lanca na skupu "provjera". Mjeri se jednom, kad se vise nista ne mijenja.  (kod napisao AI, 2.1.2027)

    python skripte/provjera.py

Okviri se mjere na svim slikama iz provjere, a tekst i podaci na slikama koje su rucno prepisane.
Polja "ko" i "sta" ocijenio sam ja (podaci/lanac/ocjene_ko_sta.csv), jer isti odgovor moze biti napisan na vise nacina.
"""
import csv
import random
import re
import sys
from collections import defaultdict

sys.path.insert(0, "skripte")
import podjela
from ocr_mjera import izmjeri, ucitaj

LANAC = "podaci/lanac/sve314/"
STRANE = ("x1", "y1", "x2", "y2")


def okvir(red):
    return [float(red[s]) for s in STRANE]


def iou(a, b):
    sirina = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    visina = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    presjek = sirina * visina
    povrsina = lambda o: (o[2] - o[0]) * (o[3] - o[1])
    return presjek / (povrsina(a) + povrsina(b) - presjek)


def raspon(vrijednosti, mjesto):
    """Raspon 95%: cijela mjesta se nasumicno biraju 5000 puta, jer slike istog bilborda nisu nezavisne."""
    grupe = defaultdict(list)
    for d, v in vrijednosti.items():
        grupe[mjesto[d]].append(v)
    grupe, kocka, prosjeci = list(grupe.values()), random.Random(0), []
    for _ in range(5000):
        izbor = [v for g in kocka.choices(grupe, k=len(grupe)) for v in g]
        prosjeci.append(sum(izbor) / len(izbor))
    prosjeci.sort()
    return prosjeci[125], prosjeci[4875]


def sredi(tekst):
    return " ".join(re.findall(r"\w+", tekst.lower()))


def adresa(tekst):
    return re.sub(r"^(https?://)?(www\.)?", "", tekst.strip().lower()).rstrip("/")


def kontakti(tekst):
    """Skup telefona i web adresa, isto kao pri izboru jezickog modela: oblik pisanja nije bitan, e-mail se ne racuna."""
    tekst = re.sub(r"\S+@\S+", " ", tekst).lower()
    web = {adresa(w) for w in re.findall(r"(?:https?://|www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}\S*", tekst)}
    brojevi = {re.sub(r"^(00387|387|0)", "", re.sub(r"\D", "", b)) for d in re.split(r"[;,]| / ", tekst)
               for b in re.findall(r"\+?\d[\d ()/.-]{5,}\d", d)}
    return web | brojevi


if __name__ == "__main__":
    dio = {d: r["dio"] for d, r in ucitaj("podaci/podjela.csv").items()}
    rucni, nadjeni = ucitaj("podaci/okviri.csv"), ucitaj(LANAC + "okviri.csv")
    slike = [d for d in dio if dio[d] == "provjera"]
    skup = podjela.ucitaj("podaci/skup.csv")
    oznaka = {k["datoteka"]: k["oznaka_id"] for k in podjela.ucitaj("podaci/kandidati.csv")}
    tacka = {r["oznaka_id"]: (float(r["lon"]), float(r["lat"])) for r in podjela.ucitaj("podaci/reklame.csv")}
    mjesto = dict(zip([s["datoteka"] for s in skup],
                      podjela.mjesta(skup, [tacka[oznaka[s["datoteka"]]] for s in skup])))

    # prosto rjesenje za poredjenje: uvijek isti, prosjecan okvir slika na kojima se ucilo
    ucenje = [okvir(rucni[d]) for d in dio if dio[d] != "provjera"]
    prosjecan = [sum(o) / len(o) for o in zip(*ucenje)]

    print(f"OKVIRI, {len(slike)} slika, {len({mjesto[d] for d in slike})} mjesta")
    for ime, daj in (("moja mreza", lambda d: okvir(nadjeni[d])), ("prosjecan okvir", lambda d: prosjecan)):
        r = {d: iou(daj(d), okvir(rucni[d])) for d in slike}
        a, b = raspon(r, mjesto)
        print(f"{ime:16} IoU {sum(r.values()) / len(r):.3f} ({a:.3f} do {b:.3f}), iznad 0.5: {sum(v > .5 for v in r.values())}, "
              f"iznad 0.75: {sum(v > .75 for v in r.values())}, potpuno promaseno: {sum(v < .05 for v in r.values())}")
        if ime == "moja mreza":
            mreza = r

    prepisi = ucitaj("podaci/prepisi.csv")
    slike = [d for d in prepisi if dio[d] == "provjera"]
    dobar = [d for d in slike if mreza[d] > .5]
    with open("podaci/lanac/ocjene_ko_sta.csv", newline="", encoding="utf-8") as f:
        ocjene = {(r["datoteka"], r["polje"], sredi(r["odgovor"])): r["ocjena"] == "da" for r in csv.DictReader(f)}

    def tacno(polje, d, odgovor):
        if polje in ("ko", "sta"):
            return ocjene[d, polje, sredi(odgovor)]
        if polje == "kontakt":
            return kontakti(odgovor) == kontakti(prepisi[d][polje])
        return sredi(odgovor) == sredi(prepisi[d][polje])

    for naslov, folder, koje in (("okvir mreze, sve slike", "sve314", slike),
                                 ("okvir mreze, samo dobri okviri (IoU > 0.5)", "sve314", dobar),
                                 ("rucni okvir, sve slike", "provjera_rucni", slike)):
        tekst, podaci = ucitaj(f"podaci/lanac/{folder}/tekst.csv"), ucitaj(f"podaci/lanac/{folder}/reklame.csv")
        print(f"\n{naslov.upper()}, {len(koje)} slika")
        for ime, kolona in (("tri modela", "tekst"), ("samo Qwen3-VL", "qwen3-vl-8b")):
            m = izmjeri({d: prepisi[d]["tekst"] for d in koje}, {d: tekst[d][kolona] for d in koje})
            print(f"tekst, {ime}: pronadjeno {m[0]:.1%}, precizno {m[1]:.1%}, F1 {m[2]:.1%}, kvacice {m[3]:.1%}")
        for polje in ("ko", "sta", "kategorija", "jezik", "kontakt"):
            t = {d: tacno(polje, d, podaci[d][polje]) for d in koje}
            a, b = raspon(t, mjesto)
            print(f"{polje:11} {sum(t.values())}/{len(koje)}  {sum(t.values()) / len(koje):.0%} ({a:.0%} do {b:.0%})")
