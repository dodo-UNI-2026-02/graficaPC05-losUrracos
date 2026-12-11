"""Baja los candidatos de freesound_lista.txt y pixabay_lista.txt a candidatos/ (fuera de git)."""
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DEST = AQUI / "candidatos"


def tareas():
    for linea in (AQUI / "freesound_lista.txt").read_text(encoding="utf-8").splitlines():
        k, sid, *_, mp3 = linea.split("|")
        yield DEST / "freesound" / f"{k}_{sid}.mp3", mp3
    for linea in (AQUI / "pixabay_lista.txt").read_text(encoding="utf-8").splitlines():
        k, pid, *_, ruta = linea.split("|")
        yield DEST / "pixabay" / f"{k}_{pid}.mp3", "https://cdn.pixabay.com/audio/" + ruta


def bajar(t):
    destino, url = t
    if destino.exists():
        return 0
    destino.parent.mkdir(parents=True, exist_ok=True)
    datos = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
    destino.write_bytes(datos)
    return len(datos)


with ThreadPoolExecutor(6) as ex:
    total = sum(ex.map(bajar, list(tareas())))
print(f"{total / 1e6:.1f} MB bajados; {len(list(DEST.rglob('*.mp3')))} archivos")
