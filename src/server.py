"""Pali i gasi modele na kartici.  (kod napisao AI, 1.1.2027)

Modele pokrece llama-server (llama.cpp). On radi kao mala web stranica na ovom racunaru: posalje mu se
pitanje, a on vrati odgovor. Kartica ima 8 GB, pa je upaljen uvijek samo jedan model.
"""
import glob
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

KUCA = Path.home()
SERVER = KUCA / "neutrino2/build-rocm/bin/llama-server"
CUVAR = KUCA / "rocm-gfx1012/gpu_guard.py"     # pauzira program kad se kartica pregrije
ADRESA = "http://127.0.0.1:8097"
PREVRUCE = 72                                  # stepeni; iznad ovoga se ceka prije sljedece slike


class Model:
    """Koristi se kao `with Model(...) as model:`, pa se model sigurno ugasi i kad dodje do greske."""

    def __init__(self, fajl, postavke):
        self.komanda = [sys.executable, CUVAR, SERVER, "-m", fajl, "-ngl", "99", "-np", "1", "--jinja",
                        "--host", "127.0.0.1", "--port", "8097", *postavke]

    def __enter__(self):
        okolina = {k: v for k, v in os.environ.items() if k != "HSA_OVERRIDE_GFX_VERSION"}
        self.proces = subprocess.Popen(self.komanda, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=okolina)
        for _ in range(300):
            if self.proces.poll() is not None:
                raise RuntimeError("model se nije upalio")
            try:
                urllib.request.urlopen(ADRESA + "/health", timeout=2)
                return self
            except OSError:
                time.sleep(1)
        self.__exit__()
        raise RuntimeError("model se pali predugo")

    def __exit__(self, *greska):
        self.proces.terminate()
        self.proces.wait(30)

    def pitaj(self, sadrzaj, **postavke):
        """Posalje pitanje i vrati tekst odgovora. temperature=0: isto pitanje daje isti odgovor."""
        ohladi()
        tijelo = {"messages": [{"role": "user", "content": sadrzaj}], "temperature": 0, "max_tokens": 300, **postavke}
        zahtjev = urllib.request.Request(ADRESA + "/v1/chat/completions", json.dumps(tijelo).encode(),
                                         {"Content-Type": "application/json"})
        odgovor = json.load(urllib.request.urlopen(zahtjev, timeout=300))
        return odgovor["choices"][0]["message"].get("content") or ""


def ohladi():
    senzori = glob.glob("/sys/class/drm/card?/device/hwmon/hwmon*/temp2_input")
    while senzori and int(Path(senzori[0]).read_text()) / 1000 > PREVRUCE:
        time.sleep(1)
