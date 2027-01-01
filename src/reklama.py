"""Korak 3: jezicki model iz teksta s bilborda izvuce ko se reklamira, sta, kategoriju, kontakt i jezik.  (kod napisao AI, 1.1.2027)"""
import csv
import json
import re
import sys
from pathlib import Path

from server import KUCA, Model

MODEL = KUCA / "llm-test/modeli/gemma4-12b-qat.gguf"
POLJA = ["ko", "sta", "kategorija", "kontakt", "jezik"]
KATEGORIJE = ["hrana i piće", "trgovina", "auto", "banke i osiguranje", "telekom", "nekretnine i gradnja",
              "kultura i događaji", "politika", "zdravlje i ljepota", "obrazovanje", "ostalo"]
# Isti upit s kojim su modeli poredjeni na 60 slika
UPIT = """Iz teksta s bilborda u Sarajevu izvuci podatke o reklami. Tekst može imati greške u čitanju.
Vrati samo jedan JSON objekat s poljima:
"ko": firma, brend ili ustanova koja se reklamira
"sta": proizvod, usluga ili događaj koji se reklamira, u nekoliko riječi
"kategorija": tačno jedna od: hrana i piće, trgovina, auto, banke i osiguranje, telekom, nekretnine i gradnja, kultura i događaji, politika, zdravlje i ljepota, obrazovanje, ostalo
"kontakt": telefon ili web adresa iz teksta (više njih odvoji s ;), inače prazan string
"jezik": tačno jedno od: bhs, engleski, bhs i engleski, drugi

Pravila za kategoriju:
- boje, kreč, fasade, laminat i klima uređaji su "nekretnine i gradnja"
- namještaj je "trgovina"
- kredit je "banke i osiguranje", i kad je za stan ili auto
- TV emisije, prenosi i manifestacije su "kultura i događaji"
- kućanski aparati i sredstva za pranje su "trgovina"
- humanitarne akcije i kladionice su "ostalo"
Pravilo za jezik: "bhs i engleski" samo kad ima engleskih riječi koje nisu ime firme ili brenda.
Ako se "ko" ili "sta" ne može zaključiti, upiši "nepoznato". Ne izmišljaj podatke.

Tekst s bilborda:
"""


def procitaj_odgovor(tekst):
    """Model vrati JSON kao obican tekst. Ako se ne moze procitati, polja ostaju nepoznata, a ne izmisljena."""
    objekti = re.findall(r"\{[^{}]*\}", tekst, re.S)
    try:
        podaci = json.loads(objekti[-1])
    except (IndexError, ValueError):
        podaci = {"ko": "nepoznato", "sta": "nepoznato"}
    odgovor = {}
    for polje in POLJA:
        vrijednost = podaci.get(polje) or ""
        if isinstance(vrijednost, list):           # vise kontakata nekad dodje kao lista
            vrijednost = "; ".join(map(str, vrijednost))
        odgovor[polje] = str(vrijednost).strip()
    if odgovor["kategorija"] not in KATEGORIJE:
        odgovor["kategorija"] = "ostalo"
    return odgovor


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with open(folder / "tekst.csv", encoding="utf-8") as fajl:
        slike = list(csv.DictReader(fajl))
    bez_razmisljanja = {"enable_thinking": False, "reasoning_effort": "none"}
    with Model(MODEL, ["--fit", "off", "-c", "2048", "-ub", "256", "--reasoning-budget", "0"]) as m, \
            open(folder / "reklame.csv", "w", newline="", encoding="utf-8") as fajl:
        pisac = csv.DictWriter(fajl, ["datoteka", *POLJA])
        pisac.writeheader()
        for red in slike:
            odgovor = m.pitaj(UPIT + (red["tekst"] or "(nema teksta)"), seed=1, chat_template_kwargs=bez_razmisljanja)
            pisac.writerow({"datoteka": red["datoteka"], **procitaj_odgovor(odgovor)})
    print(f"reklame: {len(slike)} slika")
