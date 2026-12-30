"""Pregled kandidata u browseru: D = da, N = ne, B = nazad.

    python skripte/pregled.py    pa otvori http://127.0.0.1:8000

Prvo idu slike za skup, a stare i one izvan Kantona su na kraju kao rezerva.
Ocjene se odmah spremaju u ocjene.csv.

    python skripte/pregled.py sporne    prikazuje samo slike iz sporne.csv, a odluke sprema u ocjene_sporne.csv
"""
import csv
import json
import os
import re
import sys
from http.server import HTTPServer, SimpleHTTPRequestHandler

from podrucje import dozvoljene

SPORNE = sys.argv[1:] == ["sporne"]
OCJENE = "podaci/ocjene_sporne.csv" if SPORNE else "podaci/ocjene.csv"

STRANICA = """<!doctype html><meta charset="utf-8"><title>Pregled</title>
<style>body{margin:0;background:#111;color:#eee;font:18px sans-serif;text-align:center}
#okvir{position:relative;display:inline-block}img{max-width:100vw;max-height:92vh;display:block}
#kutija{position:absolute;border:3px solid #0f0;pointer-events:none}</style>
<div id="info"></div><div id="okvir"><img id="slika"><div id="kutija"></div></div>
<script>
let lista=[], ocjene={}, i=0;
function prikazi(){
  const da=Object.values(ocjene).filter(v=>v==="da").length;
  if(i>=lista.length){info.textContent=`Gotovo. Da: ${da} od ${lista.length}. B = nazad`;okvir.hidden=true;return}
  okvir.hidden=false;
  const k=lista[i];
  info.textContent=`${i+1}/${lista.length} | da: ${da} | ${ocjene[k.datoteka]||""} | ${k.rezerva?"REZERVA (stara ili izvan Kantona) | ":""}${k.napomena?k.napomena+" | ":""}D = da, N = ne, B = nazad`;
  slika.src="slike/kandidati/"+k.datoteka;
  Object.assign(kutija.style,{left:k.x1*100+"%",top:k.y1*100+"%",width:(k.x2-k.x1)*100+"%",height:(k.y2-k.y1)*100+"%"});
}
addEventListener("keydown",async e=>{
  const t=e.key.toLowerCase();
  if(t==="b"){i=Math.max(0,i-1);prikazi()}
  if((t==="d"||t==="n")&&i<lista.length&&!e.repeat){
    const d=lista[i].datoteka, o=t==="d"?"da":"ne";
    const r=await fetch("ocjena",{method:"POST",body:JSON.stringify([d,o])});
    if(!r.ok){info.textContent="Ocjena nije spremljena!";return}
    ocjene[d]=o;i++;prikazi();
  }
});
fetch("podaci").then(r=>r.json()).then(p=>{
  lista=p.lista;ocjene=p.ocjene;
  while(i<lista.length&&ocjene[lista[i].datoteka])i++;
  prikazi();
});
</script>"""


def ocjene():
    if not os.path.exists(OCJENE):
        return {}
    with open(OCJENE, encoding="utf-8") as f:
        return dict(csv.reader(f))


class Server(SimpleHTTPRequestHandler):
    def nasa_stranica(self):
        """Odbija zahtjeve koje salju druge web stranice otvorene u browseru."""
        host = self.headers.get("Host")
        return (host in ("127.0.0.1:8000", "localhost:8000")
                and self.headers.get("Origin") in (None, f"http://{host}"))

    def posalji(self, tijelo, tip):
        self.send_response(200)
        self.send_header("Content-Type", tip)
        self.end_headers()
        self.wfile.write(tijelo.encode())

    def do_GET(self):
        if not self.nasa_stranica():
            self.send_error(403)
        elif self.path == "/":
            self.posalji(STRANICA, "text/html; charset=utf-8")
        elif self.path == "/podaci":
            with open("podaci/kandidati.csv", encoding="utf-8") as f:
                lista = list(csv.DictReader(f))
            skup = dozvoljene()
            for k in lista:
                k["rezerva"] = (k["oznaka_id"], k["slika_id"]) not in skup
            lista.sort(key=lambda k: k["rezerva"])  # rezerva ide na kraj
            if SPORNE:
                with open("podaci/sporne.csv", encoding="utf-8") as f:
                    napomene = dict(csv.reader(f))
                lista = [k | {"napomena": napomene[k["datoteka"]]} for k in lista if k["datoteka"] in napomene]
            self.posalji(json.dumps({"lista": lista, "ocjene": ocjene()}), "application/json")
        elif re.fullmatch(r"/slike/kandidati/[0-9]+\.jpg", self.path):
            super().do_GET()
        else:
            self.send_error(404)

    def do_POST(self):
        if not self.nasa_stranica():
            self.send_error(403)
            return
        datoteka, ocjena = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if not re.fullmatch(r"[0-9]+\.jpg", datoteka) or ocjena not in ("da", "ne"):
            self.send_error(400)
            return
        sve = ocjene()
        sve[datoteka] = ocjena
        with open(OCJENE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(sve.items())
        self.posalji("ok", "text/plain")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Otvori http://127.0.0.1:8000   (Ctrl+C za kraj)")
    HTTPServer(("127.0.0.1", 8000), Server).serve_forever()
