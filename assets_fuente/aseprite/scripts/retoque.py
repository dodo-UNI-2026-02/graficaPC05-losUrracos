"""Herramientas para retocar hojas de personajes con el formato de Szadi (8 columnas × 3 filas de 32×48).

Fila 0 = de lado (mira a la izquierda), fila 1 = de frente, fila 2 = de espaldas. Columnas 0-3 quieto, 4-7 caminando.
Los accesorios se dibujan con patrones de texto en las coordenadas del cuadro 0 de cada fila; para los demás cuadros
se calcula cuánto se movió la cabeza y el patrón se desplaza igual.
"""
from pathlib import Path

import numpy as np
from PIL import Image

W, H, COLS = 32, 48, 8
CONTORNO = (17, 17, 24, 255)


def cargar(ruta, variante=0):
    """Hoja propia (256×144) a partir de una hoja de Szadi (variante 0-3) o de una hoja ya propia."""
    im = np.array(Image.open(ruta).convert("RGBA"))
    if im.shape[0] > 3 * H:
        im = im[variante * 3 * H:(variante + 1) * 3 * H]
    return im.copy()


def guardar(arr, ruta):
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(ruta)


def cuadro(arr, fila, col):
    return arr[fila * H:(fila + 1) * H, col * W:(col + 1) * W]


def contorno(arr):
    """El color de contorno más usado de la hoja (Szadi usa casi negro)."""
    a = arr.reshape(-1, 4)
    a = a[a[:, 3] > 0]
    oscuros = a[a[:, :3].sum(axis=1) < 90]
    if len(oscuros) == 0:
        return CONTORNO
    vals, cuenta = np.unique(oscuros, axis=0, return_counts=True)
    return tuple(int(v) for v in vals[cuenta.argmax()])


def desplazamientos(arr, filas_cabeza=(2, 20)):
    """(dx, dy) de la cabeza de cada cuadro respecto del cuadro 0 de su fila."""
    y0, y1 = filas_cabeza
    res = {}
    for fila in range(3):
        ref = cuadro(arr, fila, 0)[y0:y1, :, 3] > 0
        for col in range(COLS):
            fr = cuadro(arr, fila, col)[:, :, 3] > 0
            mejor = (1e9, 0, 0)
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    ys, ye = y0 + dy, y1 + dy
                    if ys < 0 or ye > H:
                        continue
                    trozo = np.roll(fr[ys:ye], -dx, axis=1)
                    dif = np.count_nonzero(trozo != ref) + 0.1 * (abs(dx) + abs(dy))
                    mejor = min(mejor, (dif, dx, dy))
            res[(fila, col)] = (mejor[1], mejor[2])
    return res


def estampar(arr, fila, patron, origen, paleta, desp=None, cols=range(COLS), solo_sobre_cuerpo=False):
    """Dibuja `patron` (lista de cadenas, '.' = nada) con la esquina en `origen` del cuadro 0, en cada columna."""
    desp = desp or desplazamientos(arr)
    ox, oy = origen
    for col in cols:
        dx, dy = desp[(fila, col)]
        fr = cuadro(arr, fila, col)
        for j, linea in enumerate(patron):
            for i, ch in enumerate(linea):
                if ch == ".":
                    continue
                x, y = ox + i + dx, oy + j + dy
                if 0 <= x < W and 0 <= y < H:
                    if solo_sobre_cuerpo and fr[y, x, 3] == 0:
                        continue
                    fr[y, x] = paleta[ch]


def recolorear(arr, condicion, nuevo, filas=range(3), y_rango=(0, H)):
    """Cambia los píxeles que cumplen condicion(rgb) por nuevo(rgb) dentro del rango de alturas de cada cuadro."""
    for fila in filas:
        for col in range(COLS):
            fr = cuadro(arr, fila, col)
            for y in range(*y_rango):
                for x in range(W):
                    p = fr[y, x]
                    if p[3] and condicion(tuple(int(v) for v in p[:3])):
                        fr[y, x, :3] = nuevo(tuple(int(v) for v in p[:3]))


def luz(rgb):
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


def es_piel(rgb):
    r, g, b = rgb
    return r > 140 and r > g + 25 and g > b and (r - b) > 50


def rampa(colores, lo=25, hi=200):
    """Devuelve una función que lleva un color a la rampa `colores` (de oscuro a claro) según su luminancia."""
    def f(rgb):
        k = (luz(rgb) - lo) / (hi - lo)
        i = int(round(max(0.0, min(1.0, k)) * (len(colores) - 1)))
        return colores[i]
    return f
