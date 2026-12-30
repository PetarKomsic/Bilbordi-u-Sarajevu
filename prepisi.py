"""Rucni prepis teksta i tacnih podataka s bilborda.

    python prepisi.py    pa otvori http://127.0.0.1:8000

Prepisuje se 60 slika iz provjere i 20 iz odabira, izvucenih nasumicno (uvijek iste).
Na 20 slika iz odabira biraju se OCR i jezicki model, a na 60 iz provjere mjeri se konacan rezultat.
Sve ide u prepisi.csv. Ctrl+Enter = spremi i dalje.
"""
import csv
import json
import os
import random
import re
from http.server import HTTPServer, SimpleHTTPRequestHandler

from pregled import Server

BROJ = {"odabir": 20, "provjera": 60}
POLJA = ["datoteka", "tekst", "ko", "sta", "kategorija", "kontakt", "jezik"]
KATEGORIJE = ["hrana i piće", "trgovina", "auto", "banke i osiguranje", "telekom", "nekretnine i gradnja",
              "kultura i događaji", "politika", "zdravlje i ljepota", "obrazovanje", "ostalo"]
JEZICI = ["bhs", "engleski", "bhs i engleski", "drugi"]

STRANICA = """<!doctype html><meta charset="utf-8"><title>Prepis</title>
<style>body{margin:0;background:#111;color:#eee;font:17px sans-serif;display:flex;height:100vh}
#lijevo{flex:1;min-width:0;display:flex;flex-direction:column}canvas{flex:1;min-height:0;width:100%}
#desno{width:430px;padding:14px;box-sizing:border-box;overflow:auto;background:#1c1c1c}
label{display:block;margin-top:10px}textarea,input,select,button{width:100%;box-sizing:border-box;font:inherit;
background:#111;color:#eee;border:1px solid #666;padding:6px;margin-top:3px}textarea{height:210px}
small{color:#aaa}button{margin-top:12px;cursor:pointer}#info{padding:8px}</style>
<div id="lijevo"><div id="info">Ucitavam...</div><canvas id="platno"></canvas></div>
<form id="desno">
<label>Tekst <small>(red po red, velika i mala slova kao na bilbordu; nečitljivo preskoči)</small>
<textarea id="tekst"></textarea></label>
<label>Ko se reklamira<input id="ko"></label>
<label>Šta se reklamira<input id="sta"></label>
<label>Kategorija<select id="kategorija"></select></label>
<label>Kontakt <small>(telefoni i web, odvojeni zarezom; prazno ako ga nema)</small><input id="kontakt"></label>
<label>Jezik<select id="jezik"></select></label>
<button>Spremi i dalje (Ctrl+Enter)</button><button type="button" id="nazad">Nazad</button>
<button type="button" id="cijela">Cijela slika / izrez</button></form>
<script>
const polja=["tekst","ko","sta","kategorija","kontakt","jezik"], el=id=>document.getElementById(id);
let lista=[], prepisi={}, i=0, izrez=true;
const slika=new Image(), g=el("platno").getContext("2d");
function crtaj(){
  const p=el("platno"); p.width=p.clientWidth; p.height=p.clientHeight;
  if(i>=lista.length||!slika.naturalWidth)return;
  const o=izrez?lista[i].okvir:[0,0,1,1], w=slika.naturalWidth, h=slika.naturalHeight;
  const sw=(o[2]-o[0])*w, sh=(o[3]-o[1])*h, m=Math.min(p.width/sw,p.height/sh);
  g.drawImage(slika,o[0]*w,o[1]*h,sw,sh,(p.width-sw*m)/2,(p.height-sh*m)/2,sw*m,sh*m);
}
function prikazi(){
  const gotovo=Object.keys(prepisi).length;
  el("desno").hidden=i>=lista.length;
  if(i>=lista.length){slika.removeAttribute("src");crtaj();el("info").textContent=`Kraj. Gotovo: ${gotovo} od ${lista.length}`;return}
  const k=lista[i], p=prepisi[k.datoteka]||{};
  el("info").textContent=`${i+1}/${lista.length} | ${k.dio} | gotovo: ${gotovo}`;
  for(const x of polja)el(x).value=p[x]||"";
  izrez=true; slika.src=k.putanja; el("tekst").focus();
}
async function spremi(e){
  if(e)e.preventDefault();
  if(i>=lista.length)return;
  const p={datoteka:lista[i].datoteka};
  for(const x of polja)p[x]=el(x).value.trim();
  if(!p.kategorija||!p.jezik||!p.tekst){el("info").textContent="Upisi tekst, kategoriju i jezik!";return}
  const r=await fetch("prepis",{method:"POST",body:JSON.stringify(p)});
  if(!r.ok){el("info").textContent="Prepis nije spremljen!";return}
  prepisi[p.datoteka]=p; i++; prikazi();
}
slika.onload=crtaj; onresize=crtaj;
slika.onerror=()=>el("info").textContent="Slika se ne moze ucitati!";
el("desno").onsubmit=spremi;
el("nazad").onclick=()=>{i=Math.max(0,i-1);prikazi()};
el("cijela").onclick=()=>{izrez=!izrez;crtaj()};
addEventListener("keydown",e=>{if(e.key==="Enter"&&e.ctrlKey&&!e.repeat)spremi(e)});
fetch("podaci").then(r=>r.json()).then(p=>{
  lista=p.lista; prepisi=p.prepisi;
  for(const [id,v] of [["kategorija",p.kategorije],["jezik",p.jezici]])
    for(const x of ["",...v])el(id).add(new Option(x||"izaberi...",x));
  while(i<lista.length&&prepisi[lista[i].datoteka])i++;
  prikazi();
});
</script>"""


def ucitaj(putanja):
    if not os.path.exists(putanja):
        return {}
    with open(putanja, newline="", encoding="utf-8") as f:
        return {r["datoteka"]: r for r in csv.DictReader(f)}


def za_prepis():
    """Nasumicno bira slike iz svakog dijela. Sjeme je stalno, pa je izbor svaki put isti."""
    podjela = ucitaj("podjela.csv")
    izbor = []
    for dio, broj in BROJ.items():
        random.seed(5)
        izbor += random.sample(sorted(d for d, r in podjela.items() if r["dio"] == dio), broj)
    return izbor


class Prepisi(Server):
    def do_GET(self):
        if not self.nasa_stranica():
            self.send_error(403)
        elif self.path == "/":
            self.posalji(STRANICA, "text/html; charset=utf-8")
        elif self.path == "/podaci":
            podjela, okviri, lista = ucitaj("podjela.csv"), ucitaj("okviri.csv"), []
            for d in za_prepis():
                folder = "originali" if os.path.exists(f"originali/{d}") else "kandidati"
                lista.append({"datoteka": d, "dio": podjela[d]["dio"], "putanja": f"{folder}/{d}",
                              "okvir": [float(okviri[d][p]) for p in ("x1", "y1", "x2", "y2")]})
            self.posalji(json.dumps({"lista": lista, "prepisi": ucitaj("prepisi.csv"),
                                     "kategorije": KATEGORIJE, "jezici": JEZICI}), "application/json")
        elif re.fullmatch(r"/(kandidati|originali)/[0-9]+\.jpg", self.path):
            SimpleHTTPRequestHandler.do_GET(self)
        else:
            self.send_error(404)

    def do_POST(self):
        if not self.nasa_stranica():
            self.send_error(403)
            return
        p = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if (set(p) != set(POLJA) or p["datoteka"] not in za_prepis() or not p["tekst"]
                or p["kategorija"] not in KATEGORIJE or p["jezik"] not in JEZICI):
            self.send_error(400)
            return
        svi = ucitaj("prepisi.csv")
        svi[p["datoteka"]] = p
        with open("prepisi.csv.dio", "w", newline="", encoding="utf-8") as f:
            pisac = csv.DictWriter(f, POLJA)
            pisac.writeheader()
            pisac.writerows(svi.values())
        os.replace("prepisi.csv.dio", "prepisi.csv")  # stari prepisi ostaju ako upis pukne
        self.posalji("ok", "text/plain")


if __name__ == "__main__":
    print("Otvori http://127.0.0.1:8000   (Ctrl+C za kraj)")
    HTTPServer(("127.0.0.1", 8000), Prepisi).serve_forever()
