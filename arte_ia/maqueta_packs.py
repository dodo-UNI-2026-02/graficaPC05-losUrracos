"""Maqueta: la calle del barrio armada con piezas del RPG Urban Pack (Kenney, CC0), con personajes de los packs
a su tamaño original y los famosos dibujados por código, para comparar escala y estilo.

Los packs van en packs/ (fuera de git; de dónde bajarlos: docs/05_packs_inventario.md).
Uso: python maqueta_packs.py  -> maquetas/calle_kenney_x2.png y maquetas/calle_comparada_x2.png
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "juego"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

PACKS = AQUI / "packs"
SALIDA = AQUI / "maquetas"
T = 16
COLS = 27
HOJA = Image.open(PACKS / "kenney_rpg_urban" / "Tilemap" / "tilemap_packed.png").convert("RGBA")
W, H = 640, 300              # zona de juego (la franja de abajo es el HUD)
C, F = W // T, H // T + 1    # 40 × 19 piezas


def pieza(i):
    r, c = divmod(i, COLS)
    return HOJA.crop((c * T, r * T, c * T + T, r * T + T))


def caja(capa, x0, y0, w, h, esq):
    """Rellena un rectángulo con un juego de 9 piezas (esquinas, bordes, centro): esq = fila superior izquierda."""
    a, b, c_ = esq, esq + 1, esq + 2
    for y in range(h):
        fila = (a, b, c_) if y == 0 else ((a + 2 * COLS, b + 2 * COLS, c_ + 2 * COLS) if y == h - 1 else
                                          (a + COLS, b + COLS, c_ + COLS))
        for x in range(w):
            capa[(x0 + x, y0 + y)] = fila[0] if x == 0 else (fila[2] if x == w - 1 else fila[1])


def muro(capa, x0, y0, w, h, color):
    """Fachada de ladrillo: 17-19 / 71-73 / 98-100 (rojo) o 125-127 / 179-181 / 206-208 (naranja)."""
    arriba, medio, abajo = {"rojo": (17, 71, 98), "naranja": (125, 179, 206)}[color]
    for y in range(h):
        base = arriba if y == 0 else (abajo if y == h - 1 else medio)
        for x in range(w):
            capa[(x0 + x, y0 + y)] = base + (0 if x == 0 else (2 if x == w - 1 else 1))


def edificio(suelo, enc, x0, w, color, ventanas, puerta, vitrina=False):
    caja(suelo, x0, 0, w, 2, 89)                    # techo plano visto desde arriba
    muro(suelo, x0, 2, w, 4, color)                 # fachada
    for x in range(x0 + 1, x0 + w - 1, 2):
        enc[(x, 3)] = ventanas
    if vitrina:
        mid = x0 + w // 2
        enc[(mid - 1, 5)], enc[(mid, 5)], enc[(mid + 1, 5)] = 386, 387, 388
        for x in range(mid - 2, mid + 3):
            enc[(x, 4)] = 329                       # toldo verde
    else:
        enc[(x0 + w // 2, 5)] = puerta


def armar():
    suelo, enc = {}, {}
    for x in range(C):                              # vereda de arriba, pista y vereda de abajo
        suelo[(x, 6)], suelo[(x, 7)] = 9, 63
        suelo[(x, 8)], suelo[(x, 9)], suelo[(x, 10)] = 460, 433, 460
        suelo[(x, 11)], suelo[(x, 12)] = 9, 63
    for y in range(13, F):                          # fondo de veredas abajo
        for x in range(C):
            suelo[(x, y)] = 36
    for x in (18, 19):                              # cruce peatonal
        for y in (8, 9, 10):
            suelo[(x, y)] = 434
    # arriba: hotel (rojo), discoteca (naranja con vitrina), estadio (pasto con reja)
    edificio(suelo, enc, 1, 11, "rojo", 363, 285)
    edificio(suelo, enc, 14, 11, "naranja", 390, 0, vitrina=True)
    caja(suelo, 27, 0, 12, 6, 0)                    # cancha
    for x in range(27, 39):
        enc[(x, 5)] = 356
    # abajo: quiosco, plaza con árboles, cevichería
    caja(suelo, 1, 13, 9, 6, 89)
    for x in range(2, 9, 3):
        enc[(x, 14)] = 273
    caja(suelo, 13, 13, 13, 6, 0)
    for x, y in ((14, 14), (17, 16), (21, 14), (24, 16)):
        enc[(x, y)], enc[(x, y + 1)] = 232, 259
    enc[(19, 15)], enc[(20, 15)] = 270, 271
    caja(suelo, 29, 13, 10, 6, 89)
    for x in range(30, 38):
        enc[(x, 13)] = 329
    # mobiliario de vereda
    for x, i in ((0, 167), (12, 279), (13, 305), (26, 251), (27, 167), (39, 279)):
        enc[(x, 6)] = i
    img = Image.new("RGBA", (C * T, F * T), (40, 40, 48, 255))
    for (x, y), i in suelo.items():
        img.alpha_composite(pieza(i), (x * T, y * T))
    for (x, y), i in enc.items():
        if i:
            img.alpha_composite(pieza(i), (x * T, y * T))
    # vehículos de frente: 2 piezas de ancho, la fila de arriba es el techo (taxi 393/420, bus 449/476...)
    for (cx, cy), base in (((6, 9), 420), ((30, 9), 474), ((22, 9), 426)):
        for dy in (-1, 0):
            for dx in range(2):
                img.alpha_composite(pieza(base + dx + dy * COLS), ((cx + dx) * T, (cy + dy) * T))
    return img.crop((0, 0, W, H))


def szadi(nombre, version, fila_dir, cuadro=0):
    """Cuadro de 32×48. Filas: lado, frente, espalda × 4 versiones de color."""
    im = Image.open(PACKS / "szadi_npc" / f"{nombre}.png").convert("RGBA")
    r = version * 3 + fila_dir
    return im.crop((cuadro * 32, r * 48, cuadro * 32 + 32, r * 48 + 48))


def kenney_persona(n, direccion=1):
    """6 personas: columnas 23-26 (direcciones), 3 filas por persona."""
    return pieza((n * 3) * COLS + 23 + direccion)


def famosos_codigo():
    import pygame
    from ampay import sprites
    from ampay.datos import FAMOSOS
    pygame.init()
    pygame.display.set_mode((1, 1))
    out = []
    for fid in list(FAMOSOS)[:4]:
        s = pygame.Surface((32, 40), pygame.SRCALPHA)
        sprites.dibujar_famoso(s, FAMOSOS[fid], 16, 34, (0, 1), 0.0, False)
        out.append(Image.frombytes("RGBA", s.get_size(), pygame.image.tobytes(s, "RGBA")))
    return out


def poner(img, spr, x_pies, y_pies):
    img.alpha_composite(spr, (x_pies - spr.width // 2, y_pies - spr.height + 2))


def main():
    SALIDA.mkdir(exist_ok=True)
    calle = armar()
    # vereda de arriba (pies en y≈118): Szadi; vereda de abajo (y≈198): Kenney; en medio, los del código
    for k, (n, v) in enumerate([("Female1", 0), ("Male1", 1), ("Female2", 2), ("Male4", 0), ("Male2", 3),
                                ("Male3", 1)]):
        poner(calle, szadi(n, v, 1), 60 + k * 95, 124)
    for k in range(6):
        poner(calle, kenney_persona(k), 70 + k * 95, 200)
    try:
        for k, f in enumerate(famosos_codigo()):
            poner(calle, f, 360 + k * 40, 240)
    except Exception as e:  # sin pygame/juego disponible
        print("sin famosos del código:", e)
    x2 = calle.resize((W * 2, H * 2), Image.NEAREST)
    d = ImageDraw.Draw(x2)
    fuente = ImageFont.truetype("/usr/share/fonts/truetype/lato/Lato-Bold.ttf", 18)
    for y, t in ((262, "Szadi (32×48, figura ≈15×35)"), (410, "Kenney RPG Urban (figura ≈9×14)"),
                 (500, "famosos actuales por código (≈12×24) →")):
        d.text((8, y), t, fill=(255, 240, 120), font=fuente, stroke_width=3, stroke_fill=(0, 0, 0))
    x2.save(SALIDA / "calle_kenney_x2.png")
    print("ok", SALIDA / "calle_kenney_x2.png")


if __name__ == "__main__":
    main()
