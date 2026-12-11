"""Objetos retocados: combi peruana, combi navideña, 4 carretillas ambulantes y el urraco con cámara.

Uso (desde la raíz del repo):  python assets_fuente/aseprite/scripts/objetos.py
Escribe en assets_fuente/aseprite/<categoría>/ (base + resultado) y copia al juego (juego/assets/aseprite/...).
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retoque as R  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
PACKS = RAIZ / "juego" / "assets" / "packs"
FUENTE = RAIZ / "assets_fuente" / "aseprite"
JUEGO = RAIZ / "juego" / "assets" / "aseprite"
K = (22, 18, 28, 255)


def guardar(arr, categoria, nombre, base=None):
    R.guardar(arr, FUENTE / categoria / f"{nombre}.png")
    if base is not None:
        R.guardar(base, FUENTE / categoria / f"{nombre}_base.png")
    destino = JUEGO / categoria / f"{nombre}.png"
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FUENTE / categoria / f"{nombre}.png", destino)
    print("ok", categoria, nombre)


# ------------------------------------------------------------------ combis (dibujadas desde cero, miran a la derecha)
COMBI = [                                   # 36×20; las franjas y el letrero se pintan aparte
    "......kkkkkkkkkkkkkkkkkk............",
    "......k...k.....k.....k.............",
    ".kkkkkkkkkkkkkkkkkkkkkkkkkkkkk......",
    "kBBBBBBBBBBBBBBBBBBBBBBBBBBBBBk.....",
    "kBvvvvkvvvvvkvvvvvvkvvvvvkvvvvBk....",
    "kBvVVVkvVVVVkvVVVVVkvVVVVkvVVVVBk...",
    "kBvVVVkvVVVVkvVVVVVkvVVVVkvVVVVVBk..",
    "kBvVVVkvVVVVkvVVVVVkvVVVVkvVVVVVVBk.",
    "kBkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkBk.",
    "kBBBBBBBBBBBBGBBBBBBGBBBBBBBBBBBBBBk",
    "kBBBBBBBBBBBBGBBBBBBGBBBBBBBBBBBBBBk",
    "kBBBBBBBBBBBBGBBBBBBGBBBBBBBBBBBBBBk",
    "rBBBBBBBBBBBBGBBBBBBGBBBBBBBBBBBBBBy",
    "kBBBBBBBBBBBBGBBBBBBGBBBBBBBBBBBBBBk",
    "kSSSkkkkkSSSSSSSSSSSSSSSSkkkkkSSSSSk",
    "kkkk.....kkkkkkkkkkkkkkkk.....kkkkkk",
]
FRANJA_FILAS = (10, 11, 12)                 # filas de la carrocería que llevan las franjas


def combi(franja1, franja2):
    pal = {"k": K, "B": (248, 247, 240, 255), "v": (150, 175, 205, 255), "V": (55, 70, 98, 255),
           "G": (205, 205, 200, 255), "S": (120, 120, 128, 255), "r": (220, 40, 40, 255), "y": (255, 225, 90, 255)}
    a = np.zeros((20, 36, 4), np.uint8)
    for y, fila in enumerate(COMBI):
        for x, ch in enumerate(fila):
            if ch != ".":
                a[y, x] = pal[ch]
    for y, color in zip(FRANJA_FILAS, (franja1, franja1, franja2)):
        for x in range(36):
            if COMBI[y][x] in "BG":
                a[y, x] = (*color, 255)
    a[4, 27:31] = (250, 250, 250, 255)              # letrero de ruta pegado en la ventana del chofer
    a[4, 28] = (*franja1, 255)
    for cx in (6, 28):                              # ruedas
        rueda(a, cx, 16, 3, rayos=(40, 40, 46, 255), centro=(175, 178, 185, 255))
        a[16, cx - 1:cx + 2] = (130, 132, 140, 255)
        a[15:18, cx] = (130, 132, 140, 255)
        a[16, cx] = (200, 202, 208, 255)
    return a


# ------------------------------------------------------------------ carretillas (dibujadas desde cero, miran a la derecha)
def lienzo(w=34, h=30):
    return np.zeros((h, w, 4), np.uint8)


def caja(a, x0, y0, x1, y1, color, borde=K):
    a[y0:y1 + 1, x0:x1 + 1] = borde
    a[y0 + 1:y1, x0 + 1:x1] = (*color, 255)


def rueda(a, cx, cy, r=4, rayos=(150, 110, 70, 255), centro=(200, 200, 200, 255)):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= r * r:
                a[y, x] = K if d > (r - 1.3) ** 2 or x == cx or y == cy else rayos
    a[cy, cx] = centro


def carretilla(color, claro, oscuro):
    a = lienzo()
    for i in range(4):                                  # manija (atrás = izquierda)
        a[13 - i // 2, 3 - i] = K
    caja(a, 3, 12, 30, 22, color)
    a[13, 4:30] = (*claro, 255)                         # brillo arriba
    a[21, 4:30] = (*oscuro, 255)                        # sombra abajo
    a[16:19, 8:26] = (248, 244, 230, 255)              # letrero blanco con "letras"
    for x in range(9, 25, 2):
        a[17, x] = (*oscuro, 255)
    rueda(a, 9, 25)
    rueda(a, 25, 25)
    return a


def anticuchos():
    a = carretilla((190, 40, 40), (230, 90, 80), (120, 20, 25))
    caja(a, 5, 9, 28, 11, (70, 70, 76))                 # parrilla
    for x in range(6, 28, 2):
        a[10, x] = (255, 120, 30, 255)                  # brasas
    for x in range(7, 28, 4):                           # palitos con carne
        a[5:9, x] = (170, 120, 70, 255)
        a[6:8, x] = (130, 50, 35, 255)
    return a


def salchipapas():
    a = carretilla((240, 196, 40), (255, 230, 120), (170, 120, 20))
    caja(a, 6, 3, 27, 11, (200, 230, 250))              # vitrina de vidrio
    a[4, 7:27] = (250, 250, 255, 255)
    for x in range(8, 26, 3):
        a[9:11, x:x + 2] = (250, 210, 60, 255)          # papas
        a[8, x + 1] = (200, 60, 50, 255)                # salchichas
    caja(a, 5, 1, 28, 3, (210, 40, 40))                 # letrero rojo
    return a


def emoliente():
    a = carretilla((40, 150, 80), (90, 200, 120), (20, 90, 45))
    for x0 in (6, 14, 22):                              # tres ollas de aluminio
        caja(a, x0, 6, x0 + 6, 11, (185, 190, 198))
        a[7, x0 + 1:x0 + 6] = (230, 232, 236, 255)
        a[5, x0 + 2:x0 + 5] = K                         # tapa
    return a


def helados():
    a = carretilla((80, 160, 225), (150, 205, 245), (40, 100, 170))
    a[2:12, 17] = (200, 200, 205, 255)                  # palo de la sombrilla
    colores = [(240, 60, 90), (250, 250, 250), (250, 200, 40), (250, 250, 250)]
    for j, y in enumerate(range(0, 4)):                 # sombrilla a rayas
        ancho = 5 + j * 3
        for x in range(17 - ancho, 18 + ancho):
            if 0 <= x < a.shape[1]:
                a[y, x] = (*colores[(x // 4) % 4], 255)
        a[y, 17 - ancho] = K
        a[y, min(a.shape[1] - 1, 17 + ancho)] = K
    caja(a, 6, 8, 27, 11, (250, 250, 250))              # tapa de la heladera
    return a


# ------------------------------------------------------------------ urraco (Male4 v3 + cámara al pecho)
def urraco():
    base = R.cargar(PACKS / "szadi_npc" / "Male4.png", 3)
    a = base.copy()
    k = R.contorno(a)
    d = R.desplazamientos(a)
    pal = {"k": k, "b": (34, 32, 40, 255), "l": (250, 210, 40, 255), "d": (240, 190, 20, 255),
           "g": (90, 92, 104, 255), "w": (200, 220, 240, 255), "L": (30, 50, 90, 255), "r": (220, 40, 40, 255)}
    camara_frente = ["kkkkkkk",
                     "kgrgggk",
                     "kgkLkgk",
                     "kgLwLgk",
                     "kkkkkkk"]
    camara_lado = ["kkkkk",
                   "kLggk",
                   "kwggk",
                   "kLggk",
                   "kkkkk"]
    R.estampar(a, 1, camara_frente, (13, 22), pal, d)
    R.estampar(a, 0, camara_lado, (9, 22), pal, d)
    return base, a


CHALECO_CANAL = {(57, 62, 53): (130, 18, 70), (78, 85, 73): (196, 30, 104), (117, 126, 110): (240, 86, 156)}
LOGO_ESPALDA = [".wwwww.",          # urraca blanca y negra con pico amarillo, sobre óvalo blanco
                "wwwwkyw",
                "wkkkkkw",
                "kwkkwww",
                ".wyyyw."]           # franja amarilla = «AMPAY TV»
LOGO_PECHO = ["wk", "ky"]


def urraco_contratado(urraco_hoja):
    """El urraco con el chaleco del canal (rosa Ampay) y el logo de la urraca en la espalda y el pecho."""
    a = urraco_hoja.copy()
    for fila in range(3):
        for col in range(R.COLS):
            fr = R.cuadro(a, fila, col)
            for y in range(18, 31):
                for x in range(R.W):
                    c = tuple(int(v) for v in fr[y, x, :3])
                    if fr[y, x, 3] and c in CHALECO_CANAL:
                        fr[y, x, :3] = CHALECO_CANAL[c]
    d = R.desplazamientos(a)
    pal = {"w": (250, 248, 240, 255), "k": (18, 16, 24, 255), "y": (255, 215, 30, 255)}
    R.estampar(a, 2, LOGO_ESPALDA, (13, 22), pal, d)
    R.estampar(a, 1, LOGO_PECHO, (18, 21), pal, d)
    return a


def main():
    for nombre, (f1, f2) in {"combi": ((210, 35, 40), (250, 200, 30)),
                             "combi_navidad": ((30, 150, 60), (210, 35, 40))}.items():
        guardar(combi(f1, f2), "vehiculos", nombre)
    for nombre, fn in {"anticuchos": anticuchos, "salchipapas": salchipapas,
                       "emoliente": emoliente, "helados": helados}.items():
        guardar(fn(), "carritos", nombre)
    base, a = urraco()
    guardar(a, "famosos", "urraco", base)
    guardar(urraco_contratado(a), "famosos", "urraco_contratado", a)


if __name__ == "__main__":
    main()
