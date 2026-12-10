"""Paso 1 del flujo: se exportan los bocetos desde el propio juego (lo que ya está dibujado por código).

SD no inventa la composición: parte de estos bocetos (img2img). Así se respetan la pose, los colores de cada famoso
y la plantilla de los mapas (las puertas de los locales están donde la simulación las espera).

Uso: python bocetos.py   -> bocetos/<activo>_<fondo>.png
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "juego"))

import pygame  # noqa: E402

from ampay import sprites  # noqa: E402
from ampay.datos import FAMOSOS  # noqa: E402
from ampay.mundo import Persona  # noqa: E402

pygame.init()
pygame.display.set_mode((1, 1))
SALIDA = AQUI / "bocetos"
SALIDA.mkdir(exist_ok=True)

# Color liso de fondo según el estilo (SD conserva bastante el fondo del boceto)
FONDOS = {"negro": (0, 0, 0), "blanco": (250, 250, 250), "papel": (237, 230, 214)}


def ampliar(s, w, h, suave=True):
    """Lleva el boceto al tamaño de SD. Un poco de suavizado para que SD no copie los píxeles gruesos."""
    g = pygame.transform.scale(s, (w, h))
    if suave:
        g = pygame.transform.smoothscale(pygame.transform.smoothscale(g, (w // 6, h // 6)), (w, h))
    return g


def recortar(s, fondo, aspecto, margen=0.12):
    """Recorta alrededor de lo dibujado (sin la sombra gris) con un margen y la proporción pedida (ancho/alto)."""
    caja = None
    for x in range(s.get_width()):
        for y in range(s.get_height()):
            c = tuple(s.get_at((x, y)))[:3]
            if c != fondo and not (abs(c[0] - c[1]) < 6 and abs(c[1] - c[2]) < 6 and 120 < c[0] < 200):
                caja = (x, y, x, y) if caja is None else (min(caja[0], x), min(caja[1], y), max(caja[2], x), max(caja[3], y))
    x0, y0, x1, y1 = caja
    cw, ch = x1 - x0 + 1, y1 - y0 + 1
    ch2 = ch * (1 + 2 * margen)
    cw2 = max(cw * (1 + 2 * margen), ch2 * aspecto)
    ch2 = max(ch2, cw2 / aspecto)
    cx, cy = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2
    r = pygame.Rect(round(cx - cw2 / 2), round(cy - ch2 / 2), round(cw2), round(ch2))
    out = pygame.Surface(r.size)
    out.fill(fondo)
    out.blit(s, (-r.x, -r.y))
    return out


def famoso(fid, fondo):
    s = pygame.Surface((64, 64))
    s.fill(fondo)
    sprites.dibujar_famoso(s, FAMOSOS[fid], 32, 52, (0, 1), 0.0, False)
    return recortar(s, fondo, 768 / 1024), (768, 1024)


def carrito(tipo, fondo):
    s = pygame.Surface((76, 52))
    s.fill(fondo)
    e = Persona("c", "carrito", 44, 40)
    e.datos = {"tipo": tipo}
    e.mira = (1, 0)
    sprites.dibujar_carrito(s, e, 0.0)
    return recortar(s, fondo, 1216 / 832, 0.08), (1216, 832)


def magoly(fondo):
    s = pygame.Surface((60, 60))
    s.fill(fondo)
    sprites.conductora(s, 10, 6, 0.0, False, 1)
    return recortar(s, fondo, 1.0, 0.08), (1024, 1024)


def main():
    trabajos = []
    for nombre, col in FONDOS.items():
        trabajos += [(f"cuerwen_{nombre}", famoso("cuerwen", col)), (f"yamila_{nombre}", famoso("yamila", col)),
                     (f"carrito_emoliente_{nombre}", carrito("emoliente", col)),
                     (f"carrito_anticuchos_{nombre}", carrito("anticuchos", col)),
                     (f"magoly_{nombre}", magoly(col))]
    trabajos += [("fondo_barrio", (sprites.crear_fondo("barrio"), (1344, 640))),
                 ("fondo_playa", (sprites.crear_fondo("playa"), (1344, 640)))]
    edicion = AQUI.parent / "previa" / "juego" / "05_Edicion_1.png"
    trabajos.append(("interfaz", (pygame.image.load(str(edicion)), (1344, 768))))
    for nombre, (surf, (w, h)) in trabajos:
        pygame.image.save(ampliar(surf, w, h, suave=nombre != "interfaz"), str(SALIDA / f"{nombre}.png"))
        print(nombre, w, h)


if __name__ == "__main__":
    main()
