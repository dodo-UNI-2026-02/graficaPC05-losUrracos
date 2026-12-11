"""Arma la tira del árbol de Navidad para el juego desde el pack de Karsiori (CC0).

Uso (desde la raíz del repo, con el zip ya descomprimido en extraido/):
    python assets_fuente/terceros/karsiori_arboles_navidad/armar_tira.py
"""
import glob
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).resolve().parent
ORIGEN = AQUI / "extraido" / "Pixel Art Christmas Trees Pack - Animated" / "CHRISTMAS TREE SMALL" / "CHRISTMAS TREE SMALL- GREEN TEAL"
DESTINO = AQUI.parents[2] / "juego" / "assets" / "packs" / "karsiori_arbol_navidad" / "arbol_verde.png"
PASO = 4                                                       # 1 de cada 4 cuadros (las luces siguen titilando)

cuadros = sorted(glob.glob(str(ORIGEN / "*.png")))[::PASO]
imgs = [Image.open(c).convert("RGBA") for c in cuadros]
w, h = imgs[0].size
tira = Image.new("RGBA", (w * len(imgs), h))
for i, im in enumerate(imgs):
    tira.paste(im, (i * w, 0))
DESTINO.parent.mkdir(parents=True, exist_ok=True)
tira.save(DESTINO)
print(f"{len(imgs)} cuadros de {w}x{h} -> {DESTINO}")
