"""Poredi OCR alate s tacnim prepisima.

    python skripte/ocr_mjera.py               20 slika iz odabira (tu se bira alat)
    python skripte/ocr_mjera.py provjera      60 slika iz provjere (samo na kraju, za izabrani alat)

Svaki alat ima datoteku podaci/ocr/<alat>.csv s kolonama datoteka, tekst.
Rijeci se porede bez obzira na redoslijed, jer red citanja na bilbordu nije jednoznacan.
Velika i mala slova i interpunkcija se ne gledaju.
"""
import csv
import glob
import os
import re
import sys
from collections import Counter

BEZ_KVACICA = str.maketrans("čćšžđ", "ccszd")


def ucitaj(putanja):
    with open(putanja, newline="", encoding="utf-8") as f:
        return {r["datoteka"]: r for r in csv.DictReader(f)}


def rijeci(tekst):
    return Counter(re.findall(r"\w+", tekst.lower()))


def zajednicke(a, b):
    return sum((a & b).values())


def izmjeri(tacno, procitano):
    """Vraca pronadjeno, preciznost, F1 i dva udjela za rijeci s kvacicama: tacno i s izgubljenom kvacicom."""
    pogodjeno = ukupno_tacno = ukupno_procitano = kv = kv_tacno = kv_bez = 0
    for d, tekst in tacno.items():
        t, p = rijeci(tekst), rijeci(procitano.get(d, ""))
        pogodjeno += zajednicke(t, p)
        ukupno_tacno += sum(t.values())
        ukupno_procitano += sum(p.values())
        s_kvacicom = Counter({r: n for r, n in t.items() if r.translate(BEZ_KVACICA) != r})
        gole_t, gole_p = Counter(), Counter()
        for r, n in s_kvacicom.items():
            gole_t[r.translate(BEZ_KVACICA)] += n
        for r, n in p.items():
            gole_p[r.translate(BEZ_KVACICA)] += n
        kv += sum(s_kvacicom.values())
        kv_tacno += zajednicke(s_kvacicom, p)
        kv_bez += zajednicke(gole_t, gole_p)
    nadjeno = pogodjeno / ukupno_tacno
    preciznost = pogodjeno / max(ukupno_procitano, 1)
    f1 = 2 * nadjeno * preciznost / max(nadjeno + preciznost, 1e-9)
    return nadjeno, preciznost, f1, kv_tacno / kv, (kv_bez - kv_tacno) / kv


if __name__ == "__main__":
    dio = sys.argv[1] if len(sys.argv) > 1 else "odabir"
    podjela, prepisi = ucitaj("podaci/podjela.csv"), ucitaj("podaci/prepisi.csv")
    tacno = {d: r["tekst"] for d, r in prepisi.items() if podjela[d]["dio"] == dio}
    print(f"{dio}: {len(tacno)} slika, {sum(sum(rijeci(t).values()) for t in tacno.values())} rijeci")
    print(f"{'alat':28} nadjeno  precizno     F1  kvacice  izgubljena kvacica")
    redovi = []
    for putanja in glob.glob("podaci/ocr/*.csv"):
        ime = os.path.basename(putanja)[:-4]
        redovi.append((ime, izmjeri(tacno, {d: r["tekst"] for d, r in ucitaj(putanja).items()})))
    for ime, m in sorted(redovi, key=lambda r: -r[1][2]):
        print(f"{ime:28} {m[0]:7.0%} {m[1]:9.0%} {m[2]:6.0%} {m[3]:8.0%} {m[4]:8.0%}")
