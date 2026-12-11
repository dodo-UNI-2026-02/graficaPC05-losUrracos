"""Dibujo procedural del barrio y los personajes (provisional hasta tener el arte del equipo en Aseprite)."""
import math
import random
from functools import lru_cache
from pathlib import Path
from warnings import warn

import pygame

from . import config, decorados, packs
from .datos import (DIARIO_CERO, LUGARES, PIELES, ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO, ROJO, TINTA, BLANCO)

FUENTES_WIN = Path("C:/Windows/Fonts")
ARTE_MAGOLY = Path(__file__).resolve().parents[1] / "assets" / "magoly"
TAM_MAGOLY = (40, 48)


class Fuentes:
    def __init__(self):
        self.cache = {}

    def get(self, nombre, tam):
        k = (nombre, tam)
        if k not in self.cache:
            ruta = FUENTES_WIN / nombre
            try:
                self.cache[k] = pygame.font.Font(str(ruta), tam)
            except (OSError, FileNotFoundError):
                self.cache[k] = pygame.font.Font(None, int(tam * 1.4))
        return self.cache[k]

    def chica(self):
        return self.get("consolab.ttf", 9)

    def media(self):
        return self.get("arialbd.ttf", 12)

    def titulo(self, tam=22):
        return self.get("impact.ttf", tam)


def texto(surf, fuente, s, pos, color, borde=None, centro=False, ancho_borde=1):
    img = fuente.render(s, True, color)
    x, y = pos
    if centro:
        x -= img.get_width() // 2
    if borde:
        sombra = fuente.render(s, True, borde)
        for dx in range(-ancho_borde, ancho_borde + 1):
            for dy in range(-ancho_borde, ancho_borde + 1):
                if dx or dy:
                    surf.blit(sombra, (x + dx, y + dy))
    surf.blit(img, (x, y))
    return img.get_width()


# ------------------------------------------------------------------ escenario
def crear_fondo(mapa="barrio"):
    """Fondo del mapa sin gente (se dibuja una vez por mapa)."""
    if packs.activo():
        return packs.crear_fondo(mapa)
    return {"barrio": _fondo_barrio, "playa": _fondo_playa, "navidad": _fondo_navidad}[mapa]()


def _fondo_barrio():
    """Día 1: el barrio."""
    s = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
    s.fill((135, 190, 230))
    pygame.draw.polygon(s, (150, 140, 125), [(0, 22), (90, 8), (200, 18), (330, 4), (470, 16), (640, 6), (640, 30), (0, 30)])
    pygame.draw.polygon(s, (125, 118, 108), [(0, 30), (60, 18), (160, 26), (260, 14), (400, 26), (520, 12), (640, 22), (640, 30)])
    # veredas y pista
    s.fill((190, 185, 175), (0, 112, 640, 28))
    s.fill((70, 70, 78), (0, 140, 640, 62))
    for x in range(0, 640, 28):
        s.fill((240, 220, 120), (x, 170, 14, 2))
    s.fill((190, 185, 175), (0, 202, 640, 20))
    s.fill((170, 160, 140), (0, 222, 640, 78))
    for x in range(0, 640, 16):
        pygame.draw.line(s, (230, 230, 225), (x, 140), (x + 8, 140))
        pygame.draw.line(s, (230, 230, 225), (x, 202), (x + 8, 202))
    for x in range(8, 640, 24):                                     # losetas de vereda
        pygame.draw.line(s, (175, 170, 160), (x, 113), (x, 139))
        pygame.draw.line(s, (175, 170, 160), (x, 203), (x, 221))
    # hotel
    _edificio(s, 15, 205, 30, 112, (200, 170, 140), (120, 60, 50), (90, 50, 30))
    pygame.draw.rect(s, (150, 30, 50), (88, 100, 44, 12))            # alfombra roja
    # discoteca
    _edificio(s, 225, 415, 30, 112, (40, 30, 55), (25, 20, 35), (15, 10, 20))
    for i in range(6):
        pygame.draw.rect(s, [ROSA, CIAN, AMARILLO][i % 3], (232 + i * 30, 96, 6, 6))
    # estadio
    s.fill((150, 150, 160), (440, 22, 188, 90))
    s.fill((120, 120, 132), (440, 22, 188, 6))
    for ax in range(452, 620, 24):
        s.fill((90, 90, 105), (ax, 60, 14, 52))
        pygame.draw.ellipse(s, (90, 90, 105), (ax, 52, 14, 16))
    decorados.torres_estadio(s)
    decorados.quiosco_diarios(s)
    # plaza
    s.fill((90, 160, 80), (180, 226, 270, 72))
    for x in range(184, 448, 12):
        for y in range(230, 296, 12):
            if (x + y) % 24 == 0:
                s.fill((80, 148, 72), (x, y, 3, 2))
    pygame.draw.ellipse(s, (120, 170, 220), (270, 240, 50, 20))
    pygame.draw.ellipse(s, (200, 200, 200), (270, 240, 50, 20), 1)
    decorados.pantalla_gigante(s)
    for bx in (200, 410):
        s.fill((120, 80, 40), (bx, 282, 26, 4))
    for tx, ty in ((196, 232), (432, 234), (200, 290)):              # arbolitos
        pygame.draw.circle(s, (40, 110, 50), (tx, ty), 9)
        pygame.draw.circle(s, (60, 140, 60), (tx - 2, ty - 2), 5)
    # cevichería
    s.fill((230, 220, 200), (470, 236, 158, 60))
    decorados.toldo_cevicheria(s)
    return s


def _fondo_playa():
    """Día 2: la playa. Malecón de madera arriba, camino de arena para la cuatrimoto y el mar abajo."""
    s = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
    for y in range(0, 40):                                          # cielo de atardecer
        k = y / 40
        s.fill((int(255 - 60 * k), int(170 + 40 * k), int(120 + 110 * k)), (0, y, 640, 1))
    pygame.draw.circle(s, (255, 230, 120), (590, 20), 12)
    _edificio(s, 15, 205, 30, 112, (245, 245, 240), (40, 120, 200), (40, 90, 140))        # club de playa
    for x in range(20, 205, 14):
        s.fill((40, 120, 200) if (x // 14) % 2 else BLANCO, (x, 22, 14, 8))               # toldo a rayas
    _edificio(s, 225, 415, 30, 112, (70, 30, 90), (40, 15, 55), (20, 5, 30))              # disco Sunset
    for i in range(5):
        pygame.draw.circle(s, (255, 140, 60), (250 + i * 36, 96), 3)
    s.fill((230, 220, 190), (440, 18, 188, 94))                                           # condominio
    s.fill((200, 190, 160), (440, 18, 188, 5))
    for vx in range(450, 620, 18):
        for vy in range(30, 100, 16):
            s.fill((90, 140, 170), (vx, vy, 10, 9))
            s.fill((240, 240, 240), (vx - 1, vy + 9, 12, 2))                              # balconcitos
    s.fill((120, 90, 60), (524, 88, 20, 24))
    s.fill((170, 120, 70), (0, 112, 640, 28))                                             # malecón de madera
    for x in range(0, 640, 10):
        pygame.draw.line(s, (140, 95, 55), (x, 112), (x, 139))
    s.fill((235, 215, 160), (0, 140, 640, 62))                                            # camino de arena
    rnd = random.Random(7)
    for _ in range(140):
        s.fill((215, 195, 140), (rnd.randrange(640), rnd.randrange(141, 201), 2, 1))
    for y in (156, 182):                                                                  # huellas de llanta
        for x in range(0, 640, 6):
            s.fill((210, 188, 130), (x, y, 3, 2))
    s.fill((170, 120, 70), (0, 202, 640, 20))                                             # pasarela
    for x in range(0, 640, 10):
        pygame.draw.line(s, (140, 95, 55), (x, 202), (x, 221))
    s.fill((240, 220, 165), (0, 222, 640, 52))                                            # arena
    for _ in range(160):
        s.fill((220, 198, 140), (rnd.randrange(640), rnd.randrange(223, 272), 2, 1))
    s.fill((205, 185, 135), (0, 272, 640, 6))                                             # arena mojada
    s.fill((40, 140, 200), (0, 278, 640, 22))                                             # mar
    decorados.olas(s)
    for px in (214, 430):                                                                 # palmeras
        s.fill((120, 80, 40), (px, 96, 4, 16))
        for dx, dy in ((-10, -2), (10, -2), (-7, -6), (7, -6), (0, -8)):
            pygame.draw.line(s, (40, 140, 60), (px + 2, 96), (px + 2 + dx, 96 + dy), 2)
    decorados.canillita(s)
    decorados.pantalla_gigante(s, -12)
    decorados.sombrillas_y_toallas(s)
    return s


def _fondo_navidad():
    """Día 3: Nochebuena en el centro. Balcones de madera, chifa, galería, árbol gigante y feria."""
    s = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
    for y in range(0, 40):                                          # cielo de atardecer morado
        k = y / 40
        s.fill((int(70 + 80 * k), int(50 + 40 * k), int(120 + 40 * k)), (0, y, 640, 1))
    rnd = random.Random(11)
    for _ in range(20):
        s.fill((255, 250, 220), (rnd.randrange(640), rnd.randrange(0, 22), 1, 1))
    # hostal colonial amarillo con balcón de madera
    _edificio(s, 15, 205, 30, 112, (235, 190, 70), (150, 60, 40), (90, 50, 30))
    s.fill((110, 60, 30), (40, 50, 140, 22))
    for x in range(44, 178, 12):
        s.fill((140, 85, 45), (x, 53, 8, 16))
    s.fill((90, 45, 20), (36, 72, 148, 4))
    # chifa: rojo y dorado con techo de pagoda
    s.fill((190, 30, 30), (225, 36, 190, 76))
    pygame.draw.polygon(s, (40, 110, 60), [(215, 40), (425, 40), (405, 26), (235, 26)])
    pygame.draw.line(s, AMARILLO, (215, 40), (425, 40), 2)
    for vx in range(240, 400, 30):
        s.fill(AMARILLO, (vx, 58, 16, 14))
        s.fill((150, 20, 20), (vx + 2, 60, 12, 10))
    s.fill((60, 10, 10), (310, 88, 20, 24))
    for lx in (245, 395):                                           # faroles
        pygame.draw.ellipse(s, ROJO, (lx - 5, 78, 10, 12))
        s.fill(AMARILLO, (lx - 1, 76, 2, 2))
    # galería de Gamarra: concreto con carteles
    s.fill((170, 170, 180), (440, 22, 188, 90))
    for i, col in enumerate((ROSA, CIAN, AMARILLO, VERDE, NARANJA, MORADO)):
        s.fill(col, (446 + (i % 3) * 61, 30 + (i // 3) * 28, 56, 20))
        s.fill(BLANCO, (452 + (i % 3) * 61, 38 + (i // 3) * 28, 44, 3))
    s.fill((80, 80, 90), (520, 88, 28, 24))
    # veredas y jirón
    s.fill((185, 175, 165), (0, 112, 640, 28))
    s.fill((60, 58, 66), (0, 140, 640, 62))
    for x in range(0, 640, 28):
        s.fill((240, 220, 120), (x, 170, 14, 2))
    s.fill((185, 175, 165), (0, 202, 640, 20))
    for x in range(8, 640, 24):
        pygame.draw.line(s, (170, 160, 150), (x, 113), (x, 139))
        pygame.draw.line(s, (170, 160, 150), (x, 203), (x, 221))
    s.fill((150, 140, 130), (0, 222, 640, 78))                      # plaza de piedra
    for x in range(0, 640, 20):
        for y in range(226, 300, 14):
            pygame.draw.rect(s, (140, 130, 120), (x + (y // 14 % 2) * 10, y, 20, 14), 1)
    decorados.quiosco_navideno(s)
    decorados.arbol_navidad(s)
    decorados.pantalla_gigante(s)
    decorados.feria_panetones(s)
    return s


def _edificio(s, x0, x1, y0, y1, pared, techo, puerta):
    s.fill(techo, (x0, y0 - 8, x1 - x0, 8))
    s.fill(pared, (x0, y0, x1 - x0, y1 - y0))
    pygame.draw.line(s, tuple(max(0, c - 50) for c in pared), (x0, y0), (x1, y0), 2)
    for vx in range(x0 + 10, x1 - 14, 22):
        for vy in range(y0 + 26, y1 - 34, 18):
            s.fill((60, 70, 90), (vx, vy, 10, 10))
    cx = (x0 + x1) // 2
    s.fill(puerta, (cx - 10, y1 - 24, 20, 24))


VENTANAS = [(vx, vy) for x0, x1 in ((15, 205), (225, 415)) for vx in range(x0 + 10, x1 - 14, 22)
            for vy in range(56, 112 - 34, 18)]


LETREROS = {
    "barrio": [("HOTEL PASIÓN", (110, 35), ROSA, (60, 20, 30)), ("DISCO LA CUMBIA", (320, 35), CIAN, (10, 5, 15))],
    "playa": [("CLUB LOS PITUCOS", (110, 35), (40, 120, 200), BLANCO), ("SUNSET", (320, 35), NARANJA, (30, 10, 40))],
    "navidad": [("HOSTAL NOCHE BUENA", (110, 33), AMARILLO, (80, 30, 20)),
                ("CHIFA DRAGÓN FELIZ", (320, 44), AMARILLO, (120, 10, 10))],
}
PANTALLAS = {"barrio": (349, 209), "playa": (349, 197), "navidad": (349, 209)}
NEON_GIMP = {"HOTEL PASIÓN": "letrero_hotel", "DISCO LA CUMBIA": "letrero_disco", "CLUB LOS PITUCOS": "letrero_club",
             "SUNSET": "letrero_sunset", "HOSTAL NOCHE BUENA": "letrero_hostal", "CHIFA DRAGÓN FELIZ": "letrero_chifa"}
# carteles pintados en GIMP: (archivo, esquina de arriba a la izquierda del texto, ancho máximo)
PLACAS_GIMP = {
    "barrio": [("letrero_estadio", (474, 8), 130), ("letrero_diarios", (24, 223), 176), ("letrero_pulpo", (514, 286), 90)],
    "playa": [("letrero_brisas", (506, 8), 90), ("letrero_canillita", (52, 225), 80)],
    "navidad": [("letrero_gamarrita", (508, 12), 90), ("letrero_navidad", (36, 270), 110),
                ("letrero_panetones", (514, 264), 90)],
}


Y_TECHO = 16                                                   # centro de la franja gris de los techos


def _placa_gimp(nombre, ancho_max):
    img = packs.gimp(nombre)
    if img is not None and img.get_width() > ancho_max:
        img = pygame.transform.smoothscale(img, (ancho_max, round(img.get_height() * ancho_max / img.get_width())))
    return img


def _letreros_gimp(surf, noche, parpadeo, mapa):
    """Letreros hechos en GIMP; de noche se prende el resplandor de los de neón. False si no están."""
    if packs.gimp("letrero_hotel") is None:
        return False
    for s, (cx, y), _, _ in LETREROS[mapa]:
        img = packs.gimp(NEON_GIMP[s])
        x0, y0 = cx - img.get_width() // 2, Y_TECHO - img.get_height() // 2   # en el techo, sin tapar ventanas
        surf.blit(img, (x0, y0))
        if noche > 0.3:
            luz = packs.gimp(NEON_GIMP[s] + "_luz").copy()
            luz.set_alpha(int(120 * noche * parpadeo))       # suave: que el halo no tape las letras
            surf.blit(luz, (x0, y0))
    for nombre, (x, y), ancho in PLACAS_GIMP[mapa]:
        img = _placa_gimp(nombre, ancho)
        surf.blit(img, (x - 4, y - 3))
    return True


def dibujar_luces(surf, noche, t, f, mapa="barrio"):
    """Letreros de neón (siempre) y ventanas encendidas (de noche)."""
    rnd = random.Random(3)
    if noche > 0.05 and mapa != "navidad":
        lista = packs.ventanas(mapa) if packs.activo() else [(vx, vy, 10, 10) for vx, vy in VENTANAS]
        for vx, vy, vw, vh in lista:
            if rnd.random() < 0.6:
                c = (255, 220, 120)
                img = pygame.Surface((vw, vh))
                img.fill(c)
                img.set_alpha(int(255 * noche))
                surf.blit(img, (vx, vy))
        cono = pygame.Surface((60, 110), pygame.SRCALPHA)
        pygame.draw.polygon(cono, (255, 250, 200, int(30 * noche)), [(30, 0), (2, 110), (58, 110)])
        if mapa == "barrio":
            for tx in (446, 612):
                surf.blit(cono, (tx - 28, 4))
    px, py = PANTALLAS[mapa]
    surf.fill((140, 200, 255) if noche > 0.3 else (90, 150, 220), (px, py, 34, 20))   # la pantalla gigante
    if mapa == "navidad":                                         # guirnaldas y luces del árbol
        cols = (ROJO, VERDE, AMARILLO, CIAN)
        for x in range(0, 640, 8):
            y = 112 + int(6 * math.sin(x / 40))
            if (x // 8 + int(t * 3)) % 4:
                surf.fill(cols[(x // 8) % 4], (x, y, 2, 2))
        arbol = packs.arbol_navidad(t)
        if arbol is not None:                                     # árbol de Karsiori con sus propias luces
            surf.blit(arbol, (300 - arbol.get_width() // 2, 262 - arbol.get_height()))
        rnd = random.Random(5)
        for _ in range(16 if arbol is None else 0):
            lx, ly = rnd.randrange(274, 326), rnd.randrange(196, 252)
            if abs(lx - 300) < (ly - 186) * 0.5 and (rnd.random() + t * 2) % 1 > 0.3:
                surf.fill(cols[rnd.randrange(4)], (lx, ly, 2, 2))
    parpadeo = 0.75 + 0.25 * math.sin(t * 9) if noche > 0.3 else 1
    if _letreros_gimp(surf, noche, parpadeo, mapa):
        texto(surf, f.chica(), "AMPAY TV", (px + 2, py + 4), ROSA)
        return
    for s, (cx, y), col, fondo in LETREROS[mapa]:
        img = f.media().render(s, True, col)
        w = img.get_width()
        surf.fill(fondo, (cx - w // 2 - 4, y - 1, w + 8, 16))
        if noche > 0.3:
            glow = f.media().render(s, True, col)
            glow.set_alpha(int(80 * noche * parpadeo))
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                surf.blit(glow, (cx - w // 2 + dx, y + dy))
        surf.blit(img, (cx - w // 2, y))
    if mapa == "barrio":
        texto(surf, f.chica(), "ESTADIO NACIONAL", (474, 30), AMARILLO)
        texto(surf, f.chica(), f"{DIARIO_CERO.upper()} · TROMBA · EL POPULACHO", (24, 223),
              TINTA if noche < 0.5 else ROSA)
        texto(surf, f.chica(), "EL PULPO LOCO", (514, 286), ROJO)
    elif mapa == "playa":
        texto(surf, f.chica(), "LAS BRISAS", (506, 8), (120, 90, 60))
        texto(surf, f.chica(), "CANILLITA", (52, 225), TINTA)
    else:
        texto(surf, f.chica(), "GAMARRITA", (508, 12), BLANCO, borde=TINTA)
        texto(surf, f.chica(), "¡FELIZ NAVIDAD!", (36, 270), AMARILLO, borde=TINTA)
        texto(surf, f.chica(), "PANETONES", (514, 264), ROJO, borde=BLANCO)
    texto(surf, f.chica(), "AMPAY TV", (px + 2, py + 4), ROSA)


# ------------------------------------------------------------------ personas
def _dir(mira):
    mx, my = mira
    if abs(mx) > abs(my) * 0.8:
        return "R" if mx > 0 else "L"
    return "D" if my >= 0 else "U"


def dibujar_persona(s, x, y, piel, pelo, polo, pant, mira=(0, 1), acc=None, paso=0.0, moviendo=False,
                    disfrazado=False, alto=0, alerta=False):
    x, y = int(x), int(y)
    d = _dir(mira)
    accs = (acc,) if isinstance(acc, str) else tuple(acc or ())
    acc = "pelo_largo" if "pelo_largo" in accs else ("gorra" if "gorra" in accs else
                                                      ("lentes" if "lentes" in accs else None))
    sombra = pygame.Surface((14, 5), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, (0, 0, 0, 80), (0, 0, 14, 5))
    s.blit(sombra, (x - 7, y - 2))
    pie = int(math.sin(paso) * 2) if moviendo else 0
    rebote = 1 if moviendo and math.sin(paso * 2) > 0 else 0
    y -= rebote
    s.fill(pant, (x - 3, y - 6 - alto + (pie if pie > 0 else 0), 3, 6 + alto - abs(pie)))
    s.fill(pant, (x + 1, y - 6 - alto + (-pie if pie < 0 else 0), 3, 6 + alto - abs(pie)))
    s.fill(polo, (x - 4, y - 13 - alto, 9, 7))
    brazo = int(math.sin(paso) * 1.5) if moviendo else 0
    s.fill(piel, (x - 6, y - 12 - alto + brazo, 2, 6))
    s.fill(piel, (x + 5, y - 12 - alto - brazo, 2, 6))
    cy = y - 21 - alto
    s.fill(piel, (x - 4, cy, 9, 8))
    if acc == "pelo_largo":
        s.fill(pelo, (x - 5, cy - 2, 11, 4))
        if d in ("D", "R"):
            s.fill(pelo, (x - 5, cy + 2, 2, 8))
        if d in ("D", "L"):
            s.fill(pelo, (x + 4, cy + 2, 2, 8))
        if d == "U":
            s.fill(pelo, (x - 5, cy, 11, 10))
    else:
        s.fill(pelo, (x - 4, cy - 2, 9, 3))
        if d == "U":
            s.fill(pelo, (x - 4, cy, 9, 6))
    if acc == "gorra" or disfrazado:
        col = (230, 30, 40) if not disfrazado else (60, 60, 70)
        s.fill(col, (x - 5, cy - 3, 11, 3))
        if d == "R":
            s.fill(col, (x + 4, cy, 4, 1))
        elif d == "L":
            s.fill(col, (x - 7, cy, 4, 1))
        elif d == "D":
            s.fill(col, (x - 3, cy, 7, 1))
    if d != "U":
        ojos = {"D": (x - 2, x + 2), "R": (x + 2, x + 4), "L": (x - 4, x - 2)}[d]
        for ox in ojos:
            s.fill(TINTA, (ox, cy + 4, 1, 1))
    if (("lentes" in accs) or disfrazado) and d != "U":
        s.fill(TINTA, (x - 4, cy + 3, 9, 2))
    if len(accs) > 1 or (accs and accs[0] not in ("pelo_largo", "gorra", "lentes", "corte")):
        _accesorios(s, x, y - alto, cy, d, accs, pelo, alerta)


def _accesorios(s, x, y, cy, d, accs, pelo, alerta):
    """Accesorios de los personajes nuevos (pixel art de pocos píxeles: fáciles de redibujar en Aseprite)."""
    t = pygame.time.get_ticks() / 1000
    mano = x + 6 if d != "L" else x - 7                        # mano libre (hacia donde mira)
    if "cachos" in accs:                                       # cachos de reno con lucecitas
        cafe = (120, 80, 40)
        for sx in (-1, 1):
            bx = x + sx * 3
            s.fill(cafe, (bx, cy - 7, 1, 6))
            s.fill(cafe, (bx + sx * 1, cy - 9, 1, 3))
            s.fill(cafe, (bx + sx * 2, cy - 6, 3 if sx > 0 else 1, 1))
            if sx < 0:
                s.fill(cafe, (bx - 3, cy - 6, 3, 1))
            on = alerta and int(t * 8) % 2 == 0
            s.fill((255, 60, 60) if on else (120, 40, 40), (bx + sx, cy - 10, 1, 1))
            s.fill((255, 230, 60) if on else (110, 100, 40), (bx + sx * 3, cy - 7, 1, 1))
    if "manchas" in accs:                                      # animal print
        for dx, dy in ((-3, 2), (1, 1), (3, 4), (-1, 5), (2, 6)):
            s.fill((60, 30, 10), (x + dx, y - 13 + dy, 1, 1))
    if "franja" in accs:                                       # camiseta con franja roja
        for i in range(7):
            s.fill(ROJO, (x - 4 + i, y - 13 + i, 2, 1))
    if "banda" in accs:                                        # banda de congresista
        for i in range(7):
            s.fill(AMARILLO, (x + 3 - i, y - 13 + i, 2, 1))
    if "corazon" in accs:
        s.fill(ROJO, (x - 1, y - 11, 1, 1))
        s.fill(ROJO, (x + 1, y - 11, 1, 1))
        s.fill(ROJO, (x - 1, y - 10, 3, 1))
        s.fill(ROJO, (x, y - 9, 1, 1))
    if "pollera" in accs:                                      # pollera ancha
        s.fill((200, 30, 120), (x - 6, y - 7, 13, 4))
        s.fill(AMARILLO, (x - 6, y - 4, 13, 1))
    if "cartera" in accs:
        s.fill((140, 40, 160), (mano - 1, y - 7, 4, 3))
    if "lampara" in accs:                                      # lámpara maravillosa
        s.fill(AMARILLO, (mano - 1, y - 8, 5, 2))
        s.fill(AMARILLO, (mano + 3, y - 9, 2, 1))
    if "celular" in accs:                                      # celular en alto (en vivo / selfie)
        s.fill(TINTA, (mano, y - 18, 2, 4))
        if int(t * 4) % 2:
            s.fill(ROJO, (mano, y - 19, 1, 1))
    if "micro" in accs:
        s.fill((150, 150, 160), (mano, y - 15, 2, 2))
        s.fill(TINTA, (mano, y - 13, 1, 3))
    if "camara" in accs:                                       # cámara de TV al hombro
        s.fill((40, 40, 50), (x - 8 if d != "L" else x + 2, cy + 6, 8, 5))
        s.fill((90, 140, 200), (x - 9 if d != "L" else x + 9, cy + 7, 1, 2))
    if "casco" in accs:
        s.fill(ROJO, (x - 5, cy - 3, 11, 7))
        if d != "U":
            s.fill((40, 40, 60), (x - 4, cy + 2, 9, 2))
    if "bigote" in accs and d != "U":
        s.fill((240, 240, 240), (x - 2, cy + 5, 5, 1))
    if "esponjado" in accs:                                    # pelo esponjado
        s.fill(pelo, (x - 7, cy - 5, 15, 6))
        s.fill(pelo, (x - 7, cy, 3, 6))
        s.fill(pelo, (x + 5, cy, 3, 6))
    if "rulos" in accs:                                        # rulos enormes
        for dx, dy in ((-6, -3), (-2, -5), (2, -5), (6, -3), (-7, 1), (7, 1)):
            pygame.draw.circle(s, pelo, (x + dx, cy + dy), 2)
    if "trenzas" in accs:                                      # trenzas y sombrerito
        s.fill(pelo, (x - 5, cy + 2, 1, 9))
        s.fill(pelo, (x + 5, cy + 2, 1, 9))
        s.fill((240, 240, 240), (x - 4, cy - 5, 9, 3))
        s.fill((240, 240, 240), (x - 6, cy - 2, 13, 1))
    if "brillo" in accs:                                       # peinado brillante
        s.fill(BLANCO, (x - 1, cy - 2, 2, 1))
    if "brillos" in accs and int(t * 6) % 3 == 0:              # destellos de diva
        s.fill(BLANCO, (x - 8, cy - 2, 1, 3))
        s.fill(BLANCO, (x - 9, cy - 1, 3, 1))
        s.fill(BLANCO, (x + 8, cy + 6, 1, 1))


def dibujar_entidad(s, e, t):
    tipo = e.tipo
    if tipo in ("famoso", "especial"):
        dibujar_famoso(s, e.datos["famoso"], e.x, e.y, e.mira, e.paso, e.moviendo)
        if e.datos.get("tigre"):                                # su chisme es un tigre: nubecita negra encima
            x, y = int(e.x), int(e.y) - 9 - config.CUERPO_H
            dy = int(math.sin(t * 3) * 1.5)
            for dx, r in ((-4, 3), (0, 4), (4, 3)):
                pygame.draw.circle(s, (60, 60, 70), (x + dx, y + dy), r)
            if int(t * 3) % 2 == 0:                             # rayito
                s.fill(AMARILLO, (x, y + dy + 4, 1, 3))
    elif tipo == "carrito":
        dibujar_carrito(s, e, t)
    elif tipo in ("extra", "chica", "musculoso") and packs.activo():
        packs.dibujar(s, packs.variante_extra(e), e.x, e.y, e.mira, e.paso, e.moviendo, packs.fase_de(e.id))
    elif tipo == "extra":
        dt = e.datos
        dibujar_persona(s, e.x, e.y, dt["piel"], dt["pelo"], dt["polo"], dt["pantalon"], e.mira,
                        "pelo_largo" if dt["largo"] else None, e.paso, e.moviendo)
    elif tipo == "chica":
        dibujar_chica(s, e, t)
    elif tipo == "musculoso":
        dibujar_musculoso(s, e, t)
    elif tipo == "perro" and packs.hay(packs.PERRO / "perro_camina.png"):    # Firulais de Shepardskin
        derecha = e.mira[0] >= 0
        img = (packs.perro("camina", int(e.paso * 2), derecha) if e.moviendo
               else packs.perro("mira", int(t * 3), derecha))
        s.blit(img, (int(e.x) - img.get_width() // 2, int(e.y) - img.get_height()))
    elif tipo == "perro":
        x, y = int(e.x), int(e.y)
        pata = int(math.sin(e.paso * 2)) if e.moviendo else 0
        lado = 1 if e.mira[0] >= 0 else -1
        s.fill((150, 100, 50), (x - 5, y - 6, 10, 4))
        s.fill((150, 100, 50), (x - 5 + pata, y - 2, 2, 2))
        s.fill((150, 100, 50), (x + 3 - pata, y - 2, 2, 2))
        s.fill((130, 85, 40), (x + 4 * lado - (2 if lado < 0 else 0), y - 9, 4, 4))
        s.fill(TINTA, (x + 5 * lado, y - 8, 1, 1))
        s.fill((130, 85, 40), (x - 6 * lado, y - 8 + (1 if math.sin(t * 15) > 0 else 0), 1, 3))  # cola


def dibujar_chica(s, e, t):
    """Chica del grupito: en bikini en la playa, de fiesta en los otros mapas."""
    d = e.datos
    piel, ropa = d["piel"], d["ropa"]
    if d["playa"]:
        dibujar_persona(s, e.x, e.y, piel, d["pelo"], piel, piel, e.mira, "pelo_largo", e.paso, e.moviendo)
        x, y = int(e.x), int(e.y)
        s.fill(ropa, (x - 4, y - 12, 9, 2))                     # top
        s.fill(ropa, (x - 3, y - 7, 7, 2))                      # calzón
    else:
        dibujar_persona(s, e.x, e.y, piel, d["pelo"], ropa, (30, 30, 40), e.mira, "pelo_largo", e.paso, e.moviendo)
        x, y = int(e.x), int(e.y)
        s.fill(piel, (x - 4, y - 13, 9, 2))                     # hombros al aire


def dibujar_musculoso(s, e, t):
    """Musculoso del grupito: en short en la playa, en bividí en los otros mapas. Brazos enormes."""
    d = e.datos
    piel, ropa = d["piel"], d["ropa"]
    polo = piel if d["playa"] else (240, 240, 240)
    dibujar_persona(s, e.x, e.y, piel, d["pelo"], polo, ropa, e.mira, None, e.paso, e.moviendo, alto=1)
    x, y = int(e.x), int(e.y)
    s.fill(polo, (x - 6, y - 14, 13, 3))                        # pecho ancho
    s.fill(piel, (x - 8, y - 14, 3, 6))                         # bíceps
    s.fill(piel, (x + 6, y - 14, 3, 6))
    if d["k"] == 1 and int(t * 2) % 2 == 0:                     # uno saca músculo
        s.fill(piel, (x + 8, y - 18, 3, 4))


def dibujar_famoso(s, f, x, y, mira=(0, 1), paso=0.0, moviendo=False, disfrazado=False, alerta=False):
    if packs.activo():
        packs.dibujar(s, packs.variante_de(f.id), x, y, mira, paso, moviendo, packs.fase_de(f.id))
        return
    dibujar_persona(s, x, y, PIELES[f.piel], f.pelo, f.polo, f.pantalon, mira, f.accs, paso, moviendo, disfrazado,
                    alerta=alerta)


CARRITOS = {   # color del carrito, color del toldo/letrero, texto
    "emoliente": ((150, 90, 40), (200, 200, 210), "EMOLIENTE"),
    "anticuchos": ((90, 90, 100), (230, 120, 40), "ANTICUCHOS"),
    "helados": ((240, 240, 250), (60, 170, 230), "HELADOS"),
    "salchipapas": ((230, 60, 40), (255, 210, 0), "SALCHIPAPAS"),
}


CARRITO_PACK = {"anticuchos": "vendor", "salchipapas": "hotdog"}   # camioncitos de comida del Pixel Vehicle Pack


def _carrito_pack(s, e, t, nombre):
    x, y = int(e.x), int(e.y)
    lado = 1 if e.mira[0] >= 0 else -1
    img = packs.vehiculo(nombre, 1, lado < 0)
    w, h = img.get_size()
    if e.datos["tipo"] == "anticuchos":                        # el humo de la parrilla sale del techo
        for i in range(2):
            vy = (t * 8 + i * 7) % 16
            s.fill((150, 150, 150), (x - 3 + i * 5 + int(math.sin(t * 2 + i) * 2), y - h - 2 - int(vy), 3, 2))
    s.blit(img, (x - w // 2, y - h))
    packs.dibujar(s, packs.VENDEDOR, x - (w // 2 + 7) * lado, y, (lado, 0.2), e.paso, e.moviendo, 1)


def _carretilla_propia(s, e, t, img):
    """Carretilla retocada (assets/aseprite/carritos/<tipo>.png, mira a la derecha) con el vendedor detrás."""
    x, y = int(e.x), int(e.y)
    lado = 1 if e.mira[0] >= 0 else -1
    if lado < 0:
        img = pygame.transform.flip(img, True, False)
    w, h = img.get_size()
    tipo = e.datos["tipo"]
    if tipo in ("anticuchos", "emoliente"):                    # humo de la parrilla o vapor de las ollas
        gris = (150, 150, 150) if tipo == "anticuchos" else (235, 235, 235)
        for i in range(3):
            vy = (t * 9 + i * 6) % 15
            s.fill(gris, (x - 6 + i * 5 + int(math.sin(t * 2.5 + i) * 2), y - h + 3 - int(vy), 2, 2))
    packs.dibujar(s, packs.VENDEDOR, x - (w // 2 + 4) * lado, y, (lado, 0.2), e.paso, e.moviendo, 1)
    s.blit(img, (x - w // 2, y - h))


def dibujar_carrito(s, e, t):
    """Carrito ambulante con su vendedor (empuja desde atrás)."""
    x, y = int(e.x), int(e.y)
    tipo = e.datos["tipo"]
    propia = packs.propio("carritos", tipo) if packs.activo() else None
    if propia is not None:
        _carretilla_propia(s, e, t, propia)
        return
    nombre = CARRITO_PACK.get(tipo)
    if nombre and packs.activo() and packs.hay(packs.VEHICULOS / f"{nombre}.png"):
        _carrito_pack(s, e, t, nombre)
        return
    cuerpo, detalle, _ = CARRITOS[tipo]
    lado = 1 if e.mira[0] >= 0 else -1
    s.fill(cuerpo, (x - 11, y - 14, 22, 10))
    s.fill(TINTA, (x - 11, y - 14, 22, 1))
    pygame.draw.circle(s, TINTA, (x - 7, y - 3), 2)
    pygame.draw.circle(s, TINTA, (x + 7, y - 3), 2)
    if tipo == "emoliente":                                    # ollas con vapor
        s.fill(detalle, (x - 9, y - 19, 6, 5))
        s.fill(detalle, (x - 1, y - 19, 6, 5))
        for i in range(3):
            vy = (t * 10 + i * 5) % 14
            s.fill((235, 235, 235), (x - 7 + i * 3 + int(math.sin(t * 3 + i) * 2), y - 21 - int(vy), 2, 2))
    elif tipo == "anticuchos":                                 # parrilla con humo y palitos
        s.fill((200, 60, 30), (x - 9, y - 16, 18, 2))
        for i in range(4):
            s.fill((150, 90, 50), (x - 8 + i * 5, y - 18, 1, 3))
        for i in range(2):
            vy = (t * 8 + i * 7) % 16
            s.fill((150, 150, 150), (x - 3 + i * 5 + int(math.sin(t * 2 + i) * 2), y - 20 - int(vy), 3, 2))
    elif tipo == "helados":                                    # triciclo con sombrilla
        s.fill(detalle, (x - 11, y - 11, 22, 2))
        s.fill((200, 200, 200), (x, y - 28, 1, 14))
        pygame.draw.ellipse(s, detalle, (x - 10, y - 32, 21, 7))
        s.fill(ROSA, (x - 3, y - 32, 6, 3))
    else:                                                      # salchipapas: vitrina y letrero
        s.fill((220, 240, 255), (x - 9, y - 20, 18, 6))
        s.fill(detalle, (x - 10, y - 23, 20, 3))
        s.fill(AMARILLO, (x - 6, y - 18, 3, 2))
        s.fill((200, 120, 60), (x + 1, y - 18, 4, 2))
    if packs.activo():
        packs.dibujar(s, packs.VENDEDOR, x - 16 * lado, y, (lado, 0.2), e.paso, e.moviendo, 1)
        return
    dibujar_persona(s, x - 16 * lado, y, PIELES[2], (20, 20, 20), (240, 240, 240), (40, 40, 60),
                    (lado, 0.2), None, e.paso, e.moviendo)


VEHICULO_PACK = {"combi": "van_large", "combi_navidad": "van", "cuatrimoto": "buggy"}   # Pixel Vehicle Pack, ×2
# variante de Szadi para el salvavidas de la cuatrimoto
SALVAVIDAS = ("Male3", 1)


def _luces_navidad(s, x0, x1, y, t):
    for i, lx in enumerate(range(x0, x1, 6)):
        if (i + int(t * 4)) % 3:
            s.fill((ROJO, VERDE, AMARILLO)[i % 3], (lx, y, 2, 2))


def _combi_pack(s, c, t, nombre):
    """Vehículo del pack con los pies (las ruedas) al borde de abajo del rectángulo que tapa la foto."""
    _, _, rw, rh = c["rect"]
    x, y = int(c["x"]), int(c["y"])
    d = c["dir"]
    img = packs.vehiculo(nombre, 2, d < 0)
    propia = packs.propio("vehiculos", c.get("tipo", "combi"), 2)   # combi retocada, si existe
    if propia is not None:
        img = pygame.transform.flip(propia, True, False) if d < 0 else propia
    w, h = img.get_size()
    ox, oy = x + rw // 2 - w // 2, y + rh - h
    if c.get("tipo") == "cuatrimoto":                           # el salvavidas sentado: se tapa con la cuatrimoto
        packs.dibujar(s, SALVAVIDAS, ox + w // 2 - 2 * d, oy + 22, (d, 0), 0, False, 2)
        s.blit(img, (ox, oy))
        return
    s.blit(img, (ox, oy))
    if c.get("tipo") == "combi_navidad":                       # luces y gorro de Papá Noel en el techo
        _luces_navidad(s, ox + 4, ox + w - 4, oy + 1, t)
        gx = ox + w // 2 - 7
        s.fill(ROJO, (gx, oy - 5, 14, 5))
        s.fill(BLANCO, (gx - 2, oy - 1, 18, 2))
        s.fill(BLANCO, (gx + 13, oy - 7, 3, 3))


def dibujar_combi(s, c, t):
    x, y = int(c["x"]), int(c["y"])
    nombre = VEHICULO_PACK.get(c.get("tipo", "combi"))
    if nombre and packs.activo() and packs.hay(packs.VEHICULOS / f"{nombre}.png"):
        _combi_pack(s, c, t, nombre)
        return
    if c.get("tipo") == "cuatrimoto":                          # el salvavidas en cuatrimoto
        s.fill((230, 40, 40), (x + 4, y + 6, 32, 9))
        s.fill(TINTA, (x + 8, y + 2, 10, 4))
        for rx in (x + 8, x + 32):
            pygame.draw.circle(s, TINTA, (rx, y + 17), 5)
            pygame.draw.circle(s, (120, 120, 120), (rx, y + 17), 2)
        dibujar_persona(s, x + 20, y + 8, PIELES[1], (20, 20, 20), AMARILLO, ROJO, (c["dir"], 0))
        return
    s.fill((240, 240, 230), (x, y, 66, 22))
    s.fill(AMARILLO, (x, y + 12, 66, 4))
    s.fill(ROJO, (x, y + 16, 66, 2))
    for wx in range(x + 6, x + 56, 12):
        s.fill((80, 120, 160), (wx, y + 3, 9, 7))
    frente = x + 60 if c["dir"] > 0 else x
    s.fill((80, 120, 160), (frente, y + 3, 6, 8))
    for rx in (x + 12, x + 52):
        pygame.draw.circle(s, TINTA, (rx, y + 22), 4)
        pygame.draw.circle(s, (120, 120, 120), (rx, y + 22), 2)
    s.fill((60, 60, 60), (x + 8, y + 18, 50, 1))
    if c.get("tipo") == "combi_navidad":                       # combi con luces y gorro de Papá Noel
        for i, lx in enumerate(range(x + 2, x + 64, 6)):
            if (i + int(t * 4)) % 3:
                s.fill((ROJO, VERDE, AMARILLO)[i % 3], (lx, y - 1, 2, 2))
        s.fill(ROJO, (x + 26, y - 6, 14, 5))
        s.fill(BLANCO, (x + 24, y - 2, 18, 2))
        s.fill(BLANCO, (x + 39, y - 8, 3, 3))


def dibujar_mundo(s, mundo, fondo, f, t):
    """Dibuja el barrio y la gente en `s` (lo que sale en la foto)."""
    s.blit(fondo, (0, 0))
    mapa_id = getattr(getattr(mundo, "mapa", None), "id", "barrio")
    if packs.activo():                                          # reparte los sprites del día sin repetir
        packs.fijar_dia([e.id for e in mundo.entidades if e.tipo in ("famoso", "especial")])
    cosas = [(e.y, "e", e) for e in mundo.entidades if e.visible]
    if mundo.combi:
        cosas.append((mundo.combi["y"] + 24, "c", mundo.combi))
    for _, k, cosa in sorted(cosas, key=lambda c: c[0]):
        if k == "e":
            dibujar_entidad(s, cosa, t)
        else:
            dibujar_combi(s, cosa, t)
    noche = max(0.0, min(1.0, (mundo.hora - config.INICIO_NOCHE + 0.15) / 0.3))
    if noche > 0:
        mult = tuple(int(255 * (1 - noche * (1 - k))) for k in (0.33, 0.36, 0.62))
        s.fill(mult, special_flags=pygame.BLEND_MULT)
    dibujar_luces(s, noche, t, f, mapa_id)
    return noche


# ------------------------------------------------------------------ partículas
class Particulas:
    def __init__(self):
        self.lista = []

    def agregar(self, x, y, tipo, n=1, color=None, texto=None):
        for _ in range(n):
            if tipo == "confeti":
                p = dict(x=x, y=y, vx=random.uniform(-90, 90), vy=random.uniform(-160, -40), g=220,
                         vida=random.uniform(1.0, 2.0), color=random.choice([ROSA, AMARILLO, VERDE, CIAN, NARANJA]))
            elif tipo == "estrella":
                p = dict(x=x + random.uniform(-6, 6), y=y + random.uniform(-20, 0), vx=random.uniform(-10, 10),
                         vy=random.uniform(-20, 5), g=0, vida=random.uniform(0.5, 1.0), color=AMARILLO)
            elif tipo == "corazon":
                p = dict(x=x, y=y, vx=random.uniform(-6, 6), vy=-18, g=0, vida=1.4, color=ROSA)
            else:                                                # texto flotante
                p = dict(x=x, y=y, vx=0, vy=-14, g=0, vida=1.6, color=color or BLANCO)
            p["tipo"], p["texto"], p["vida0"] = tipo, texto, p["vida"]
            self.lista.append(p)

    def actualizar(self, dt):
        for p in self.lista:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vy"] += p["g"] * dt
            p["vida"] -= dt
        self.lista = [p for p in self.lista if p["vida"] > 0]

    def dibujar(self, s, f):
        for p in self.lista:
            x, y = int(p["x"]), int(p["y"])
            if p["tipo"] == "confeti":
                s.fill(p["color"], (x, y, 3, 2))
            elif p["tipo"] == "estrella":
                s.fill(p["color"], (x, y - 1, 1, 3))
                s.fill(p["color"], (x - 1, y, 3, 1))
            elif p["tipo"] == "corazon":
                for dx, dy in ((-2, 0), (-1, 0), (1, 0), (2, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
                               (-1, 2), (0, 2), (1, 2), (0, 3), (-1, -1), (1, -1)):
                    s.fill(p["color"], (x + dx, y + dy, 1, 1))
            else:
                texto(s, f.media(), p["texto"], (x, y), p["color"], borde=TINTA, centro=True)


# ------------------------------------------------------------------ interfaz recurrente
def burbuja(s, f, x, y, txt, color_texto=TINTA, fondo=BLANCO):
    img = f.chica().render(txt, True, color_texto)
    w, h = img.get_width() + 6, img.get_height() + 2
    bx = max(2, min(config.ANCHO - w - 2, int(x - w / 2)))
    by = int(y - h - 4)
    pygame.draw.rect(s, fondo, (bx, by, w, h), border_radius=3)
    pygame.draw.rect(s, TINTA, (bx, by, w, h), 1, border_radius=3)
    pygame.draw.polygon(s, fondo, [(x - 2, by + h - 1), (x + 2, by + h - 1), (x, by + h + 3)])
    s.blit(img, (bx + 3, by + 1))


def logo(s, f, x, y, tam=22, t=0.0):
    w = f.titulo(tam).size("AMPAY")[0]
    img = packs.gimp("logo")
    if img is not None:                                        # logo hecho en GIMP, del mismo tamaño que la placa
        alto = int(tam * 1.75) + 8
        img = pygame.transform.smoothscale(img, (int(img.get_width() * alto / img.get_height()), alto))
        dy = int(math.sin(t * 3) * 2)
        s.blit(img, (x - 8 + (w + 16 - img.get_width()) // 2, y - 6 + dy))
        return
    pygame.draw.rect(s, ROSA, (x - 8, y - 2, w + 16, int(tam * 1.75)), border_radius=6)
    pygame.draw.rect(s, AMARILLO, (x - 8, y - 2, w + 16, int(tam * 1.75)), 2, border_radius=6)
    for i, letra in enumerate("AMPAY"):
        dx = f.titulo(tam).size("AMPAY"[:i])[0]
        dy = int(math.sin(t * 6 + i * 0.8) * 2)
        texto(s, f.titulo(tam), letra, (x + dx, y + dy), AMARILLO, borde=TINTA, ancho_borde=2)
    texto(s, f.media(), "TV", (x + w - 14, y + int(tam * 1.1)), BLANCO, borde=TINTA)


@lru_cache(maxsize=8)
def _cargar_retrato_magoly(nombre):
    ruta = ARTE_MAGOLY / nombre
    try:
        retrato = pygame.image.load(ruta)
    except FileNotFoundError:
        return None
    except (OSError, pygame.error) as error:
        warn(f"No se pudo cargar el retrato {ruta}: {error}")
        return None
    if retrato.get_size() != TAM_MAGOLY:
        warn(f"El retrato {ruta} debe medir 40 × 48 píxeles.")
        return None
    return retrato


def _magoly_original(boca_abierta):
    c = pygame.Surface(TAM_MAGOLY, pygame.SRCALPHA)
    c.fill((255, 120, 40), (6, 2, 28, 12))                      # pelo
    c.fill((255, 120, 40), (4, 8, 6, 22))
    c.fill((255, 120, 40), (30, 8, 6, 22))
    c.fill(PIELES[0], (10, 8, 20, 22))                           # cara
    c.fill((255, 150, 60), (10, 6, 20, 5))                       # flequillo
    c.fill(TINTA, (13, 15, 5, 3))                                # lentes
    c.fill(TINTA, (22, 15, 5, 3))
    c.fill(TINTA, (18, 16, 4, 1))
    boca = 3 if boca_abierta else 1
    c.fill(ROJO, (16, 24, 8, boca))
    c.fill(AMARILLO, (7, 24, 3, 4))                              # aretes
    c.fill(AMARILLO, (30, 24, 3, 4))
    c.fill(ROSA, (6, 30, 28, 18))                                # saco
    c.fill(BLANCO, (16, 30, 8, 10))
    c.fill(TINTA, (30, 30, 4, 10))                               # micro
    c.fill((150, 150, 160), (29, 26, 6, 5))
    return c


# Bocas por sílaba: la abierta sale más, y cada tanto una pausa corta (fin de palabra) cierra la boca.
_BOCAS_SILABA = ("hablando.png", "hablando.png", "hablando.png", "entreabierta.png", "entreabierta.png",
                 "entreabierta.png", "o.png", "o.png", "normal.png", "hablando.png")


def boca_magoly(t, hablando):
    """Qué cara toca en el instante t: ~8 sílabas por segundo con un patrón que no se repite a simple vista."""
    if not hablando:
        return "normal.png"
    silaba = int(t * 8)
    h = (silaba * 0x9E3779B1) & 0xFFFFFFFF
    h = ((h ^ (h >> 16)) * 0x85EBCA6B) & 0xFFFFFFFF          # mezcla para que no se note el patrón
    h ^= h >> 13
    if (h >> 7) % 6 == 0:                                   # pausa entre palabras
        return "normal.png"
    return _BOCAS_SILABA[(h >> 13) % len(_BOCAS_SILABA)]


def conductora(s, x, y, t, hablando=False, escala=1):
    """Dibuja el retrato de Magoly con su animación de boca."""
    retrato = _cargar_retrato_magoly("normal.png")
    if retrato is None:
        retrato = _magoly_original(hablando and math.sin(t * 18) > 0)
    else:
        cara = boca_magoly(t, hablando)
        if cara != "normal.png":
            retrato = (_cargar_retrato_magoly(cara) or _cargar_retrato_magoly("hablando.png") or retrato)
    if escala != 1:
        ancho, alto = TAM_MAGOLY
        retrato = pygame.transform.scale(retrato, (ancho * escala, alto * escala))
    s.blit(retrato, (x, y))


def urraco(s, x, y, escala=1):
    """El protagonista: gorra de PRENSA y cámara gigante."""
    c = pygame.Surface((30, 40), pygame.SRCALPHA)
    dibujar_persona(c, 15, 38, PIELES[1], (20, 20, 20), (60, 90, 60), (40, 40, 60), (0, 1), "gorra")
    c.fill((40, 40, 45), (7, 18, 16, 10))                        # cámara
    pygame.draw.circle(c, (20, 20, 25), (15, 23), 4)
    pygame.draw.circle(c, (90, 140, 200), (15, 23), 2)
    c.fill((240, 240, 240), (18, 16, 4, 2))                      # flash
    if escala != 1:
        c = pygame.transform.scale(c, (30 * escala, 40 * escala))
    s.blit(c, (x, y))


__all__ = ["Fuentes", "crear_fondo", "dibujar_mundo", "dibujar_famoso", "dibujar_carrito", "Particulas", "burbuja", "logo", "conductora", "urraco",
           "texto", "dibujar_persona", "LUGARES"]
