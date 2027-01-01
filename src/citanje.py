"""Korak 2: tri modela procitaju tekst s izreza, pa se tekst spoji po vecini.  (kod napisao AI, 1.1.2027)"""
import base64
import csv
import html
import io
import re
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

from server import KUCA, Model

UPIT = ("Prepiši sav čitljiv tekst s ovog bilborda, red po red, tačno kako piše. Tekst je uglavnom na bosanskom, "
        "hrvatskom ili srpskom (latinica: č, ć, š, ž, đ). Ne prevodi, ne objašnjavaj i ne dodaji tekst koji se ne vidi. "
        "Vrati samo tekst.")
OCR = KUCA / "ocr-test/modeli"
# ime: (model, dio modela koji gleda sliku, upit)
MODELI = {
    "qwen3-vl-8b": (KUCA / "rocm-gfx1012/models/slike/Qwen3-VL-8B-Instruct-Q4_K_M.gguf", OCR / "qwen8-mm.gguf", UPIT),
    "dt-ocr-1.0": (OCR / "dt.gguf", OCR / "dt-mm.gguf", "Extract the text in the image."),
    "qwen3.5-9b-artemis": (OCR / "qwen35.gguf", OCR / "qwen35-mm.gguf", UPIT),
}


def pripremi(putanja):
    """Dovede duzu stranu izreza na 1000 do 1600 piksela i pretvori sliku u tekst (base64) koji server prima."""
    slika = Image.open(putanja).convert("RGB")
    duza = max(slika.size)
    if duza < 1000 or duza > 1600:
        k = 1000 / duza
        slika = slika.resize((max(1, int(slika.width * k)), max(1, int(slika.height * k))), Image.LANCZOS)
    memorija = io.BytesIO()
    slika.save(memorija, "PNG")
    return "data:image/png;base64," + base64.b64encode(memorija.getvalue()).decode()


def ocisti(tekst):
    """Izbaci oznake koje modeli nekad dodaju (HTML, markdown) i prazne redove."""
    tekst = re.sub(r"!\[[^\]]*\](\([^)]*\))?", " ", tekst)
    tekst = re.sub(r"<\|[^|>]*\|>", " ", tekst)
    tekst = re.sub(r"<[^>]*(?:>|$)", "\n", tekst)
    tekst = re.sub(r"```\w*|[#*]+", " ", html.unescape(tekst))
    return "\n".join(red.strip() for red in tekst.splitlines() if red.strip())


def rijeci(tekst):
    return Counter(re.findall(r"\w+", tekst.lower()))


def spoji(tekstovi):
    """Rijec ostaje ako su je procitala bar dva od tri modela. Redovi ostaju kako ih je napisao prvi model."""
    a, b, c = [rijeci(t) for t in tekstovi]
    ostalo = (a & b) | (a & c) | (b & c)        # koliko puta se svaka rijec smije pojaviti
    redovi = []
    for tekst in tekstovi:                      # rijeci koje prvi model nije vidio dodaju se na kraj
        for red in tekst.splitlines():
            zadrzane = []
            for rijec in red.split():
                dijelovi = rijeci(rijec)        # npr. "www.firma.ba" ima tri dijela
                if dijelovi and dijelovi <= ostalo:
                    zadrzane.append(rijec)
                    ostalo -= dijelovi
            if zadrzane:
                redovi.append(" ".join(zadrzane))
    return "\n".join(redovi)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with open(folder / "slike.csv", encoding="utf-8") as fajl:
        imena = [red["datoteka"] for red in csv.DictReader(fajl)]
    procitano = {ime: [] for ime in imena}
    for naziv, (model, oci, upit) in MODELI.items():
        with Model(model, ["--mmproj", oci, "-c", "6144", "--image-max-tokens", "700"]) as m:
            for ime in imena:
                sadrzaj = [{"type": "image_url", "image_url": {"url": pripremi(folder / "izrezi" / ime)}},
                           {"type": "text", "text": upit}]
                procitano[ime].append(ocisti(m.pitaj(sadrzaj, chat_template_kwargs={"enable_thinking": False})))
        print(f"{naziv}: {len(imena)} slika", flush=True)
    with open(folder / "tekst.csv", "w", newline="", encoding="utf-8") as fajl:
        pisac = csv.writer(fajl)
        pisac.writerow(["datoteka", "tekst", *MODELI])
        for ime, tekstovi in procitano.items():
            pisac.writerow([ime, spoji(tekstovi), *tekstovi])
