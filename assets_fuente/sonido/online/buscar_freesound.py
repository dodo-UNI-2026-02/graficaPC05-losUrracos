"""Busca en Freesound sonidos con licencia CC0 para cada momento del juego y guarda freesound_lista.txt."""
import html, re, urllib.parse, urllib.request
from pathlib import Path

Q = {"musica_calle": ["cumbia loop", "latin loop", "reggaeton loop", "salsa loop"],
     "musica_edicion": ["lofi loop", "jazz loop", "bossa loop"],
     "obturador": ["camera shutter"], "pop": ["button click", "pop"], "zumbido": ["error buzzer", "wrong buzzer"],
     "caja": ["cash register", "cha ching"], "trombon": ["sad trombone", "fail trumpet"],
     "bocina": ["car horn", "bus horn"], "jingle": ["news jingle", "tv jingle", "success jingle"]}
MALOS = re.compile(r"gunshot|crackle|static|audience|drum jam|scary|ominous|ambience", re.I)
filas, vistos = [], set()
for k, qs in Q.items():
    n = 0
    for q in qs:
        url = ("https://freesound.org/search/?q=" + urllib.parse.quote_plus(q) +
               "&f=license%3A%22Creative+Commons+0%22&s=Downloads+%28most+first%29")
        h = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})).read().decode()
        for m in re.finditer(r'<div\s+class="bw-player[^"]*"([^>]+)>', h):
            a = dict(re.findall(r'data-([a-z0-9-]+)="([^"]*)"', m.group(1)))
            if "sound-id" not in a or "mp3" not in a:
                continue
            d, t = float(a["duration"]), html.unescape(a["title"])
            if (k.startswith("musica") and not 6 <= d <= 200) or (not k.startswith("musica") and d > 6) or MALOS.search(t):
                continue
            if (k, a["sound-id"]) in vistos or n >= 10:
                continue
            vistos.add((k, a["sound-id"])); n += 1
            filas.append("|".join([k, a["sound-id"], a["username"], t.replace("|", "/"), f"{d:.1f}",
                                   a["mp3"].replace("-lq.mp3", "-hq.mp3")]))
Path(__file__).with_name("freesound_lista.txt").write_text("\n".join(filas) + "\n", encoding="utf-8")
print(len(filas), "sonidos CC0")
