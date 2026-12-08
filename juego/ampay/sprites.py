"""Dibujo procedural del barrio y los personajes (provisional hasta tener el arte del equipo en Aseprite)."""
import math
import random
from pathlib import Path

import pygame

from . import config
from .datos import (LUGARES, PIELES, ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO, ROJO, TINTA, BLANCO)

FUENTES_WIN = Path("C:/Windows/Fonts")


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
def crear_fondo():
    """Barrio sin gente (se dibuja una vez)."""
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
    for tx in (446, 612):
        s.fill((80, 80, 90), (tx, 0, 4, 30))
        s.fill((240, 240, 200), (tx - 4, 0, 12, 6))
    # quiosco
    s.fill((30, 110, 60), (25, 228, 125, 64))
    s.fill(AMARILLO, (20, 222, 135, 12))
    for i, col in enumerate([BLANCO, (255, 220, 220), BLANCO, (230, 240, 255), BLANCO]):
        px = 34 + i * 23
        s.fill(col, (px, 244, 18, 24))
        s.fill(ROJO if i % 2 == 0 else (30, 60, 200), (px + 2, 247, 14, 5))
        s.fill((120, 120, 120), (px + 3, 255, 12, 10))
    # plaza
    s.fill((90, 160, 80), (180, 226, 270, 72))
    for x in range(184, 448, 12):
        for y in range(230, 296, 12):
            if (x + y) % 24 == 0:
                s.fill((80, 148, 72), (x, y, 3, 2))
    pygame.draw.ellipse(s, (120, 170, 220), (270, 240, 50, 20))
    pygame.draw.ellipse(s, (200, 200, 200), (270, 240, 50, 20), 1)
    s.fill((60, 60, 60), (363, 226, 4, 34))                          # poste de la tele
    s.fill((30, 30, 30), (346, 206, 40, 26))
    for bx in (200, 410):
        s.fill((120, 80, 40), (bx, 282, 26, 4))
    for tx, ty in ((196, 232), (432, 234), (200, 290)):              # arbolitos
        pygame.draw.circle(s, (40, 110, 50), (tx, ty), 9)
        pygame.draw.circle(s, (60, 140, 60), (tx - 2, ty - 2), 5)
    # cevichería
    s.fill((230, 220, 200), (470, 236, 158, 60))
    for i in range(8):
        s.fill(ROJO, (470 + i * 20, 226, 10, 12))
        s.fill(BLANCO, (480 + i * 20, 226, 10, 12))
    for mx in (500, 600):
        pygame.draw.ellipse(s, (200, 160, 110), (mx - 9, 272, 18, 10))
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


def dibujar_luces(surf, noche, t, f):
    """Letreros de neón (siempre) y ventanas encendidas (de noche)."""
    rnd = random.Random(3)
    if noche > 0.05:
        for vx, vy in VENTANAS:
            if rnd.random() < 0.6:
                c = (255, 220, 120)
                img = pygame.Surface((10, 10))
                img.fill(c)
                img.set_alpha(int(255 * noche))
                surf.blit(img, (vx, vy))
        cono = pygame.Surface((60, 110), pygame.SRCALPHA)
        pygame.draw.polygon(cono, (255, 250, 200, int(30 * noche)), [(30, 0), (2, 110), (58, 110)])
        for tx in (446, 612):
            surf.blit(cono, (tx - 28, 4))
    surf.fill((140, 200, 255) if noche > 0.3 else (90, 150, 220), (349, 209, 34, 20))   # la tele de la plaza
    parpadeo = 0.75 + 0.25 * math.sin(t * 9) if noche > 0.3 else 1
    letreros = [("HOTEL PASIÓN", (110, 35), ROSA, (60, 20, 30)), ("DISCO LA CUMBIA", (320, 35), CIAN, (10, 5, 15))]
    for s, (cx, y), col, fondo in letreros:
        img = f.media().render(s, True, col)
        w = img.get_width()
        surf.fill(fondo, (cx - w // 2 - 4, y - 1, w + 8, 16))
        if noche > 0.3:
            glow = f.media().render(s, True, col)
            glow.set_alpha(int(80 * noche * parpadeo))
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                surf.blit(glow, (cx - w // 2 + dx, y + dy))
        surf.blit(img, (cx - w // 2, y))
    texto(surf, f.chica(), "ESTADIO NACIONAL", (474, 30), AMARILLO)
    texto(surf, f.chica(), "UJÚ · TROMBA · EL POPULACHO", (24, 223), TINTA if noche < 0.5 else ROSA)
    texto(surf, f.chica(), "EL PULPO LOCO", (514, 286), ROJO)
    texto(surf, f.chica(), "AMPAY TV", (351, 213), ROSA)


# ------------------------------------------------------------------ personas
def _dir(mira):
    mx, my = mira
    if abs(mx) > abs(my) * 0.8:
        return "R" if mx > 0 else "L"
    return "D" if my >= 0 else "U"


def dibujar_persona(s, x, y, piel, pelo, polo, pant, mira=(0, 1), acc=None, paso=0.0, moviendo=False,
                    disfrazado=False, alto=0):
    x, y = int(x), int(y)
    d = _dir(mira)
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
    if (acc == "lentes" or disfrazado) and d != "U":
        s.fill(TINTA, (x - 4, cy + 3, 9, 2))


def dibujar_entidad(s, e, t):
    tipo = e.tipo
    if tipo == "famoso":
        f = e.datos["famoso"]
        dibujar_persona(s, e.x, e.y, PIELES[f.piel], f.pelo, f.polo, f.pantalon, e.mira, f.accesorio,
                        e.paso, e.moviendo, e.disfrazado)
    elif tipo == "extra":
        dt = e.datos
        dibujar_persona(s, e.x, e.y, dt["piel"], dt["pelo"], dt["polo"], dt["pantalon"], e.mira,
                        "pelo_largo" if dt["largo"] else None, e.paso, e.moviendo)
        if dt["chismosa"]:                                      # Doña Cucha: ruleros
            for dx in (-3, 0, 3):
                s.fill(ROSA, (int(e.x) + dx, int(e.y) - 25, 2, 2))
    elif tipo == "guardia":
        dibujar_persona(s, e.x, e.y, PIELES[2], (10, 10, 10), (25, 25, 30), (25, 25, 30), e.mira, "lentes",
                        e.paso, e.moviendo, alto=2)
        if e.bloqueando:                                        # la mano al lente
            x, y = int(e.x), int(e.y)
            s.fill(PIELES[2], (x - 4, y - 34, 9, 9))
            s.fill(PIELES[1], (x - 3, y - 33, 7, 7))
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
    elif tipo == "beba":
        x, y = int(e.x), int(e.y)
        dibujar_persona(s, x, y, PIELES[0], (255, 80, 200), MORADO, MORADO, e.mira, "pelo_largo", e.paso, e.moviendo)
        s.fill(MORADO, (x - 6, y - 8, 13, 5))                    # vestido
        for i in range(4):
            if (int(t * 8) + i) % 2:
                s.fill(BLANCO, (x - 5 + i * 3, y - 11 + (i % 2) * 3, 1, 1))  # lentejuelas
        s.fill(AMARILLO, (x - 2, y - 27, 5, 2))                  # tiara
        s.fill(AMARILLO, (x, y - 29, 1, 2))
    elif tipo == "emolientero":
        x, y = int(e.x), int(e.y)
        s.fill((150, 90, 40), (x - 14, y - 14, 22, 10))           # carrito
        s.fill((200, 200, 210), (x - 12, y - 19, 6, 5))
        s.fill((200, 200, 210), (x - 4, y - 19, 6, 5))
        pygame.draw.circle(s, TINTA, (x - 10, y - 3), 2)
        pygame.draw.circle(s, TINTA, (x + 5, y - 3), 2)
        dibujar_persona(s, x + 12, y, PIELES[2], (20, 20, 20), (240, 240, 240), (40, 40, 60), (-1, 0.2))
        for i in range(3):                                       # vapor
            vy = (t * 10 + i * 5) % 14
            s.fill((235, 235, 235), (x - 10 + i * 3 + int(math.sin(t * 3 + i) * 2), y - 21 - int(vy), 2, 2))


def dibujar_combi(s, c, t):
    x, y = int(c["x"]), int(c["y"])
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
    cob = x - 3 if c["dir"] > 0 else x + 66                      # el cobrador colgado de la puerta
    s.fill(PIELES[2], (cob, y + 2, 4, 4))
    s.fill(NARANJA, (cob, y + 6, 4, 7))
    s.fill((60, 60, 60), (x + 8, y + 18, 50, 1))


def dibujar_mundo(s, mundo, fondo, f, t):
    """Dibuja el barrio y la gente en `s` (lo que sale en la foto)."""
    s.blit(fondo, (0, 0))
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
    dibujar_luces(s, noche, t, f)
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
    pygame.draw.rect(s, ROSA, (x - 8, y - 2, w + 16, int(tam * 1.75)), border_radius=6)
    pygame.draw.rect(s, AMARILLO, (x - 8, y - 2, w + 16, int(tam * 1.75)), 2, border_radius=6)
    for i, letra in enumerate("AMPAY"):
        dx = f.titulo(tam).size("AMPAY"[:i])[0]
        dy = int(math.sin(t * 6 + i * 0.8) * 2)
        texto(s, f.titulo(tam), letra, (x + dx, y + dy), AMARILLO, borde=TINTA, ancho_borde=2)
    texto(s, f.media(), "TV", (x + w - 14, y + int(tam * 1.1)), BLANCO, borde=TINTA)


def conductora(s, x, y, t, hablando=False, escala=1):
    """Magoly, la conductora (retrato de 40x48 px)."""
    c = pygame.Surface((40, 48), pygame.SRCALPHA)
    c.fill((255, 120, 40), (6, 2, 28, 12))                      # pelo
    c.fill((255, 120, 40), (4, 8, 6, 22))
    c.fill((255, 120, 40), (30, 8, 6, 22))
    c.fill(PIELES[0], (10, 8, 20, 22))                           # cara
    c.fill((255, 150, 60), (10, 6, 20, 5))                       # flequillo
    c.fill(TINTA, (13, 15, 5, 3))                                # lentes
    c.fill(TINTA, (22, 15, 5, 3))
    c.fill(TINTA, (18, 16, 4, 1))
    boca = 3 if hablando and math.sin(t * 18) > 0 else 1
    c.fill(ROJO, (16, 24, 8, boca))
    c.fill(AMARILLO, (7, 24, 3, 4))                              # aretes
    c.fill(AMARILLO, (30, 24, 3, 4))
    c.fill(ROSA, (6, 30, 28, 18))                                # saco
    c.fill(BLANCO, (16, 30, 8, 10))
    c.fill(TINTA, (30, 30, 4, 10))                               # micro
    c.fill((150, 150, 160), (29, 26, 6, 5))
    if escala != 1:
        c = pygame.transform.scale(c, (40 * escala, 48 * escala))
    s.blit(c, (x, y))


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


__all__ = ["Fuentes", "crear_fondo", "dibujar_mundo", "Particulas", "burbuja", "logo", "conductora", "urraco",
           "texto", "dibujar_persona", "LUGARES"]
