"""Rucno crtanje okvira oko bilborda na slikama iz skup.csv.

    python skripte/okviri.py                pa otvori http://127.0.0.1:8000
    python skripte/okviri.py 123.jpg ...    samo te slike, za popravku okvira

Mis: povuci pravougaonik. Tocak: uvecaj ili umanji. Enter = spremi i dalje, B = nazad.
Drzi M = pokazi koji je bilbord Mapillary oznacio (samo pomoc, ne sprema se).
Okviri idu u okviri.csv kao x1,y1,x2,y2 od 0 do 1 (dio sirine i visine slike).
"""
import csv
import json
import os
import sys
from http.server import HTTPServer

from pregled import Server

POLJA = ["datoteka", "x1", "y1", "x2", "y2"]

STRANICA = """<!doctype html><meta charset="utf-8"><title>Okviri</title>
<style>body{margin:0;background:#111;color:#eee;font:18px sans-serif;text-align:center;overflow:hidden}
canvas{display:block;cursor:crosshair}</style>
<div id="info">Ucitavam...</div><canvas id="platno"></canvas>
<script>
let lista=[], okviri={}, i=0, okvir=null, pocetak=null, pomoc=false;
let mjera=1, pomakX=0, pomakY=0;            // tacka slike p crta se na p*mjera+pomak
const slika=new Image(), g=platno.getContext("2d");
function crtaj(){
  g.setTransform(1,0,0,1,0,0); g.clearRect(0,0,platno.width,platno.height);
  if(i>=lista.length||!slika.naturalWidth)return;
  g.setTransform(mjera,0,0,mjera,pomakX,pomakY); g.drawImage(slika,0,0);
  const kutija=(o,boja)=>{g.strokeStyle=boja;g.lineWidth=2/mjera;
    g.strokeRect(o[0]*slika.width,o[1]*slika.height,(o[2]-o[0])*slika.width,(o[3]-o[1])*slika.height)};
  if(pomoc)kutija(lista[i].pomoc,"#fa0");
  if(okvir)kutija(okvir,"#0f0");
}
function napisi(t){
  info.textContent=i<lista.length?`${i+1}/${lista.length} | gotovo: ${Object.keys(okviri).length} | ${t||"povuci okvir, tocak = uvecaj, Enter = spremi, B = nazad, drzi M = pomoc"}`
    :`Kraj. Gotovo: ${Object.keys(okviri).length} od ${lista.length}. B = nazad`;
}
function prikazi(){
  okvir=pocetak=null; napisi(); crtaj();
  if(i<lista.length){okvir=okviri[lista[i].datoteka]||null; slika.src="slike/kandidati/"+lista[i].datoteka}
}
slika.onload=()=>{
  platno.width=innerWidth; platno.height=innerHeight-info.offsetHeight;
  mjera=Math.min(platno.width/slika.width,platno.height/slika.height);
  pomakX=(platno.width-slika.width*mjera)/2; pomakY=0; crtaj();
};
slika.onerror=()=>napisi("Slika se ne moze ucitati!");
const granica=v=>Math.min(1,Math.max(0,v));
const tacka=e=>[granica((e.offsetX-pomakX)/mjera/slika.width),granica((e.offsetY-pomakY)/mjera/slika.height)];
platno.onmousedown=e=>{if(e.button===0)pocetak=tacka(e)};
onmouseup=()=>pocetak=null;
platno.onmousemove=e=>{
  if(!pocetak)return;
  const [x,y]=tacka(e), [a,b]=pocetak;
  okvir=[Math.min(a,x),Math.min(b,y),Math.max(a,x),Math.max(b,y)]; crtaj();
};
platno.addEventListener("wheel",e=>{
  e.preventDefault();
  const k=e.deltaY<0?1.25:0.8;               // tacka ispod misa ostaje na mjestu
  pomakX=e.offsetX-(e.offsetX-pomakX)*k; pomakY=e.offsetY-(e.offsetY-pomakY)*k; mjera*=k; crtaj();
},{passive:false});
addEventListener("keydown",async e=>{
  const t=e.key.toLowerCase();
  if(t==="m"&&!pomoc){pomoc=true;crtaj()}
  if(t==="b"&&!e.repeat){i=Math.max(0,i-1);prikazi()}
  if(t==="enter"&&!e.repeat&&i<lista.length){
    const d=lista[i].datoteka, o=okvir;
    if(!o||(o[2]-o[0])*slika.width<10||(o[3]-o[1])*slika.height<10){napisi("Prvo povuci okvir!");return}
    const r=await fetch("okvir",{method:"POST",body:JSON.stringify([d,...o])});
    if(!r.ok){napisi("Okvir nije spremljen!");return}
    okviri[d]=o; i++; prikazi();
  }
});
addEventListener("keyup",e=>{if(e.key.toLowerCase()==="m"){pomoc=false;crtaj()}});
fetch("podaci").then(r=>r.json()).then(p=>{
  lista=p.lista; okviri=p.okviri;
  while(!p.popravka&&i<lista.length&&okviri[lista[i].datoteka])i++;
  prikazi();
});
</script>"""


def ucitaj(putanja):
    with open(putanja, encoding="utf-8") as f:
        return {r["datoteka"]: r for r in csv.DictReader(f)}


def brojevi(red):
    return [float(red[p]) for p in POLJA[1:]]


def okviri():
    return {d: brojevi(r) for d, r in ucitaj("podaci/okviri.csv").items()} if os.path.exists("podaci/okviri.csv") else {}


class Okviri(Server):
    def do_GET(self):
        if self.path not in ("/", "/podaci") or not self.nasa_stranica():
            super().do_GET()  # slike i odbijanje tudjih zahtjeva su vec rijeseni u pregled.py
        elif self.path == "/":
            self.posalji(STRANICA, "text/html; charset=utf-8")
        else:
            kandidati = ucitaj("podaci/kandidati.csv")
            lista = [{"datoteka": d, "pomoc": brojevi(kandidati[d])} for d in ucitaj("podaci/skup.csv")
                     if not sys.argv[1:] or d in sys.argv[1:]]
            self.posalji(json.dumps({"lista": lista, "okviri": okviri(), "popravka": bool(sys.argv[1:])}), "application/json")

    def do_POST(self):
        if not self.nasa_stranica():
            self.send_error(403)
            return
        datoteka, x1, y1, x2, y2 = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if datoteka not in ucitaj("podaci/skup.csv") or not (0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1):
            self.send_error(400)
            return
        svi = okviri()
        svi[datoteka] = [x1, y1, x2, y2]
        with open("podaci/okviri.csv", "w", newline="", encoding="utf-8") as f:
            pisac = csv.writer(f)
            pisac.writerow(POLJA)
            pisac.writerows([d, *(f"{v:.5f}" for v in o)] for d, o in svi.items())
        self.posalji("ok", "text/plain")


if __name__ == "__main__":
    print("Otvori http://127.0.0.1:8000   (Ctrl+C za kraj)")
    HTTPServer(("127.0.0.1", 8000), Okviri).serve_forever()
