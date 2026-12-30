"""Stranica za prepis teksta i tacnih podataka s bilborda.

    python skripte/prepisi.py    pa otvori http://127.0.0.1:8000

Prepisuje se 60 slika iz provjere i 20 iz odabira. Redoslijed je nasumican i cuva se u prepis_redoslijed.csv.
Umjesto preskocene ili izbacene slike dolazi sljedeca po redu. Isti bilbord se prepisuje jednom, dok ima drugih.
Na 20 slika iz odabira biraju se OCR i jezicki model, a na 60 iz provjere mjeri se konacan rezultat.
Prijedlozi iz prijedlozi_ai.csv (pisao ih AI) samo popune polja; vaze tek nakon pregleda i spremanja.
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
PRESKOCENO = "podaci/prepis_preskoceno.csv"  # datoteka, odluka (preskoci ili izbaci), razlog

STRANICA = """<!doctype html><meta charset="utf-8"><title>Prepis</title>
<style>body{margin:0;background:#111;color:#eee;font:17px sans-serif;display:flex;height:100vh}
#lijevo{flex:1;min-width:0;display:flex;flex-direction:column}canvas{flex:1;min-height:0;width:100%}
#desno{width:430px;padding:14px;box-sizing:border-box;overflow:auto;background:#1c1c1c}
label{display:block;margin-top:10px}textarea,input,select,button{width:100%;box-sizing:border-box;font:inherit;
background:#111;color:#eee;border:1px solid #666;padding:6px;margin-top:3px}textarea{height:170px}
small{color:#aaa}button{margin-top:8px;cursor:pointer}#info{padding:8px}#prijedlog{color:#fd6}</style>
<div id="lijevo"><div id="info">Ucitavam...</div><canvas id="platno"></canvas></div>
<form id="desno">
<div id="prijedlog"></div>
<label>Tekst <small>(red po red, velika i mala slova kao na bilbordu; nečitljivo preskoči)</small>
<textarea id="tekst"></textarea></label>
<label>Ko se reklamira<input id="ko"></label>
<label>Šta se reklamira<input id="sta"></label>
<label>Kategorija<select id="kategorija"></select></label>
<label>Kontakt <small>(telefoni i web, odvojeni zarezom; prazno ako ga nema)</small><input id="kontakt"></label>
<label>Jezik<select id="jezik"></select></label>
<button>Spremi i dalje (Ctrl+Enter)</button><button type="button" id="nazad">Nazad</button>
<button type="button" id="cijela">Cijela slika / izrez</button>
<button type="button" id="skok">Idi na broj...</button>
<button type="button" id="preskoci">Preskoči prepis (slika ostaje u skupu)</button>
<button type="button" id="izbaci">Izbaci sliku iz skupa</button></form>
<script>
const polja=["tekst","ko","sta","kategorija","kontakt","jezik"], el=id=>document.getElementById(id);
let lista=[], prepisi={}, prijedlozi={}, i=0, izrez=true;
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
  const k=lista[i], a=prepisi[k.datoteka]?null:prijedlozi[k.datoteka], p=prepisi[k.datoteka]||a||{};
  el("info").textContent=`${i+1}/${lista.length} | ${k.dio} | gotovo: ${gotovo}`;
  for(const x of polja)el(x).value=p[x]||"";
  el("prijedlog").textContent=a?"PRIJEDLOG AI, uporedi sa slikom."+(a.napomena?" Nesigurno: "+a.napomena:""):"";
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
async function odbaci(odluka,pitanje){
  if(i>=lista.length)return;
  const razlog=prompt(pitanje+" Upisi razlog:");
  if(!razlog||!razlog.trim())return;       // Odustani ili prazno: nista se ne mijenja
  const r=await fetch("odbaci",{method:"POST",body:JSON.stringify([lista[i].datoteka,odluka,razlog.trim()])});
  if(!r.ok){el("info").textContent="Odluka nije spremljena!";return}
  const p=await (await fetch("podaci")).json();
  lista=p.lista; prepisi=p.prepisi; prikazi();
}
slika.onload=crtaj; onresize=crtaj;
slika.onerror=()=>el("info").textContent="Slika se ne moze ucitati!";
el("desno").onsubmit=spremi;
el("nazad").onclick=()=>{i=Math.max(0,i-1);prikazi()};
el("preskoci").onclick=()=>odbaci("preskoci","Preskociti prepis ove slike?");
el("izbaci").onclick=()=>odbaci("izbaci","Izbaciti ovu sliku iz cijelog skupa?");
el("skok").onclick=()=>{const n=parseInt(prompt("Broj slike:"));if(n>=1&&n<=lista.length){i=n-1;prikazi()}};
el("cijela").onclick=()=>{izrez=!izrez;crtaj()};
addEventListener("keydown",e=>{if(e.key==="Enter"&&e.ctrlKey&&!e.repeat)spremi(e)});
fetch("podaci").then(r=>r.json()).then(p=>{
  lista=p.lista; prepisi=p.prepisi; prijedlozi=p.prijedlozi;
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


def upisi(putanja, polja, redovi):
    """Prvo pise u pomocnu datoteku, pa stari podaci ostaju ako upis pukne."""
    with open(putanja + ".dio", "w", newline="", encoding="utf-8") as f:
        pisac = csv.DictWriter(f, polja)
        pisac.writeheader()
        pisac.writerows(redovi)
    os.replace(putanja + ".dio", putanja)


def redoslijed():
    """Jednom izmijesa slike odabira i provjere i zapamti redoslijed, da se izbor vise ne mijenja."""
    if not os.path.exists("podaci/prepis_redoslijed.csv"):
        podjela, redovi = ucitaj("podaci/podjela.csv"), []
        for dio in BROJ:
            slike = sorted(d for d, r in podjela.items() if r["dio"] == dio)
            random.seed(5)
            redovi += [{"datoteka": d, "dio": dio} for d in random.sample(slike, len(slike))]
        upisi("podaci/prepis_redoslijed.csv", ["datoteka", "dio"], redovi)
    return ucitaj("podaci/prepis_redoslijed.csv")


def za_prepis():
    skup, preskoceno, prepisano = ucitaj("podaci/skup.csv"), ucitaj(PRESKOCENO), ucitaj("podaci/prepisi.csv")
    izbor = []
    for dio, broj in BROJ.items():
        red = [d for d, r in redoslijed().items() if r["dio"] == dio and d in skup and d not in preskoceno]
        bilbordi, prve, ponovljene = set(), [], []
        for d in red:
            nova = d in prepisano or skup[d]["bilbord"] not in bilbordi
            (prve if nova else ponovljene).append(d)
            bilbordi.add(skup[d]["bilbord"])
        izbor += (prve + ponovljene)[:broj]
    return izbor


def odbaci(datoteka, odluka, razlog):
    """Pamti odluku. Izbacena slika se brise iz skupa, a njen okvir ide u izbaceno.csv."""
    svi = ucitaj(PRESKOCENO)
    svi[datoteka] = {"datoteka": datoteka, "odluka": odluka, "razlog": razlog}
    upisi(PRESKOCENO, ["datoteka", "odluka", "razlog"], svi.values())
    if odluka == "izbaci":
        izbaceno, okviri = ucitaj("podaci/izbaceno.csv"), ucitaj("podaci/okviri.csv")
        izbaceno[datoteka] = okviri[datoteka]
        upisi("podaci/izbaceno.csv", list(okviri[datoteka]), izbaceno.values())
    for putanja in ["podaci/prepisi.csv"] + (["podaci/skup.csv", "podaci/podjela.csv", "podaci/okviri.csv"] if odluka == "izbaci" else []):
        redovi = ucitaj(putanja)
        if redovi.pop(datoteka, None):
            polja = POLJA if putanja == "podaci/prepisi.csv" else list(next(iter(redovi.values())))
            upisi(putanja, polja, redovi.values())


class Prepisi(Server):
    def do_GET(self):
        if not self.nasa_stranica():
            self.send_error(403)
        elif self.path == "/":
            self.posalji(STRANICA, "text/html; charset=utf-8")
        elif self.path == "/podaci":
            podjela, okviri, lista = ucitaj("podaci/podjela.csv"), ucitaj("podaci/okviri.csv"), []
            for d in za_prepis():
                folder = "slike/originali" if os.path.exists(f"slike/originali/{d}") else "slike/kandidati"
                lista.append({"datoteka": d, "dio": podjela[d]["dio"], "putanja": f"{folder}/{d}",
                              "okvir": [float(okviri[d][p]) for p in ("x1", "y1", "x2", "y2")]})
            self.posalji(json.dumps({"lista": lista, "prepisi": ucitaj("podaci/prepisi.csv"), "prijedlozi": ucitaj("podaci/prijedlozi_ai.csv"),
                                     "kategorije": KATEGORIJE, "jezici": JEZICI}), "application/json")
        elif re.fullmatch(r"/slike/(kandidati|originali)/[0-9]+\.jpg", self.path):
            SimpleHTTPRequestHandler.do_GET(self)
        else:
            self.send_error(404)

    def do_POST(self):
        if not self.nasa_stranica():
            self.send_error(403)
            return
        p = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/odbaci":
            datoteka, odluka, razlog = p
            if datoteka not in za_prepis() or odluka not in ("preskoci", "izbaci") or not razlog:
                self.send_error(400)
                return
            odbaci(datoteka, odluka, razlog)
            self.posalji("ok", "text/plain")
            return
        if (set(p) != set(POLJA) or p["datoteka"] not in za_prepis() or not p["tekst"]
                or p["kategorija"] not in KATEGORIJE or p["jezik"] not in JEZICI):
            self.send_error(400)
            return
        svi = ucitaj("podaci/prepisi.csv")
        svi[p["datoteka"]] = p
        upisi("podaci/prepisi.csv", POLJA, svi.values())
        self.posalji("ok", "text/plain")


if __name__ == "__main__":
    print("Otvori http://127.0.0.1:8000   (Ctrl+C za kraj)")
    HTTPServer(("127.0.0.1", 8000), Prepisi).serve_forever()
