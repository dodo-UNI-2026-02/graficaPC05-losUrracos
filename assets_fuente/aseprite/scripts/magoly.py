"""Retrato de Magoly (40×48) a partir del de Jorly: lentes de sol de diva y 4 bocas.

Uso (desde la raíz del repo):  python assets_fuente/aseprite/scripts/magoly.py
Escribe en assets_fuente/aseprite/magoly/ (base + resultados) y copia al juego (juego/assets/magoly/):
  normal.png (sonrisa de lado), entreabierta.png, hablando.png (abierta) y o.png
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]
BASE = RAIZ / "assets_fuente" / "piskel" / "jorly" / "Magoly_normal.png"
SALIDA = RAIZ / "assets_fuente" / "aseprite" / "magoly"
JUEGO = RAIZ / "juego" / "assets" / "magoly"

PIEL, PIEL_SOMBRA = (245, 180, 133), (229, 152, 112)
PAL = {
    "k": (14, 10, 20), "g": (232, 186, 60),                       # montura negra y bisagra dorada
    "A": (24, 18, 40), "B": (52, 32, 78), "C": (96, 58, 118),      # cristal: degradado oscuro → morado
    "w": (255, 255, 255), "s": (190, 175, 225),                    # brillo
    "L": (176, 58, 78), "l": (214, 104, 108), "m": (120, 32, 56),  # labios
    "d": (70, 14, 34), "t": (248, 240, 236), "n": (200, 78, 92),   # boca por dentro, dientes, lengua
}

LENTES = (10, 15, [                                               # (x, y, filas); 20 de ancho
    "kk................kk",
    "gkkkkkkkk..kkkkkkkkg",
    "kAwsAAAAkkkkAwsAAAAk",
    "kBBwsBBBk..kBBwsBBBk",
    "kCCCCsCCk..kCCCCsCCk",
    ".kCCCCCk....kCCCCCk.",
    "..kkkkk......kkkkk..",
])

BOCAS = {                                                          # (x, y) = (15, 24); 10 de ancho
    "normal": ["..LLllLL..",
               ".mmmmmmmmm",
               "..LllllL..",
               ".........."],
    "entreabierta": ["..LLllLL..",
                     ".LddddddL.",
                     "..LllllL..",
                     ".........."],
    "hablando": ["..LLllLL..",
                 ".Lttttttl.",
                 ".Ldnnnndl.",
                 "..LllllL.."],
    "o": ["...LllL...",
          "..LddddL..",
          "..LdnndL..",
          "...LllL..."],
}


def estampar(a, x0, y0, filas):
    for j, linea in enumerate(filas):
        for i, ch in enumerate(linea):
            if ch != ".":
                a[y0 + j, x0 + i] = (*PAL[ch], 255)


def cara_limpia():
    """El retrato de Jorly sin lentes ni boca (se rellenan con piel)."""
    a = np.array(Image.open(BASE).convert("RGBA"))
    for y in range(16, 21):                                        # los lentes planos de Jorly
        for x in range(10, 31):
            if a[y, x, 3] and a[y, x, :3].sum() == 0:
                a[y, x, :3] = PIEL if y < 19 else PIEL_SOMBRA
    for y in range(24, 28):                                        # la boca
        for x in range(15, 25):
            if a[y, x, 3] and (a[y, x, 0] > 110 and a[y, x, 1] < 110):
                a[y, x, :3] = PIEL_SOMBRA
    return a


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    JUEGO.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BASE, SALIDA / "magoly_base.png")
    limpia = cara_limpia()
    x, y, filas = LENTES
    estampar(limpia, x, y, filas)
    for nombre, boca in BOCAS.items():
        a = limpia.copy()
        estampar(a, 15, 24, boca)
        Image.fromarray(a).save(SALIDA / f"{nombre}.png")
        shutil.copyfile(SALIDA / f"{nombre}.png", JUEGO / f"{nombre}.png")
        print("ok", nombre)


if __name__ == "__main__":
    main()
