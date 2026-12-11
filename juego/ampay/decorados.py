"""Decorados de los mapas dibujados por código que no vienen en ningún pack descargado.

Los usan los dos modos de arte: el fondo hecho por código (sprites.py) y el armado con piezas de Kenney (packs.py).
Cuando el equipo los dibuje en Aseprite, se reemplazan aquí.
"""
import math

import pygame

from .datos import AMARILLO, BLANCO, CIAN, ROJO, ROSA, VERDE


def quiosco_diarios(s):
    """Puesto de diarios del barrio: techito amarillo y diarios colgados."""
    s.fill((30, 110, 60), (25, 228, 125, 64))
    s.fill(AMARILLO, (20, 222, 135, 12))
    for i, col in enumerate([BLANCO, (255, 220, 220), BLANCO, (230, 240, 255), BLANCO]):
        px = 34 + i * 23
        s.fill(col, (px, 244, 18, 24))
        s.fill(ROJO if i % 2 == 0 else (30, 60, 200), (px + 2, 247, 14, 5))
        s.fill((120, 120, 120), (px + 3, 255, 12, 10))


def quiosco_navideno(s):
    s.fill((30, 110, 60), (25, 228, 125, 64))
    for x in range(20, 155, 12):
        s.fill(ROJO if (x // 12) % 2 else BLANCO, (x, 222, 12, 12))
    for i in range(5):
        s.fill(BLANCO, (34 + i * 23, 244, 18, 24))
        s.fill(ROJO if i % 2 == 0 else VERDE, (36 + i * 23, 247, 14, 5))


def canillita(s):
    s.fill((30, 110, 60), (25, 230, 110, 40))
    s.fill(AMARILLO, (20, 224, 120, 10))
    for i in range(4):
        s.fill(BLANCO, (32 + i * 25, 240, 18, 22))
        s.fill(ROJO if i % 2 == 0 else (30, 60, 200), (34 + i * 25, 243, 14, 5))


def pantalla_gigante(s, dy=0):
    """Poste y marco de la pantalla gigante (la imagen la pone dibujar_luces)."""
    s.fill((60, 60, 60), (363, 226 + dy, 4, 34))
    s.fill((30, 30, 30), (346, 206 + dy, 40, 26))


def torres_estadio(s):
    for tx in (446, 612):
        s.fill((80, 80, 90), (tx, 0, 4, 30))
        s.fill((240, 240, 200), (tx - 4, 0, 12, 6))


def toldo_cevicheria(s):
    for i in range(8):
        s.fill(ROJO, (470 + i * 20, 226, 10, 12))
        s.fill(BLANCO, (480 + i * 20, 226, 10, 12))
    for mx in (500, 600):
        pygame.draw.ellipse(s, (200, 160, 110), (mx - 9, 272, 18, 10))


def sombrillas_y_toallas(s):
    for ux, uy, col in ((236, 244, ROSA), (280, 262, AMARILLO), (420, 246, CIAN), (470, 258, VERDE)):
        s.fill((200, 200, 200), (ux, uy - 12, 1, 14))
        pygame.draw.ellipse(s, col, (ux - 12, uy - 18, 25, 9))
        s.fill(BLANCO, (ux - 3, uy - 18, 6, 3))
    for tx, ty, col in ((250, 268, (230, 90, 90)), (440, 264, (90, 160, 230))):
        s.fill(col, (tx, ty, 18, 7))
        s.fill(BLANCO, (tx, ty + 3, 18, 1))


def olas(s, y=276):
    for x in range(0, 640, 22):
        pygame.draw.arc(s, (230, 245, 255), (x, y, 22, 8), 0, math.pi, 1)


def arbol_navidad(s):
    from . import packs                                         # aquí para no crear un ciclo de imports
    if packs.activo() and packs.ARBOL_NAVIDAD.exists():         # el árbol animado de Karsiori va en dibujar_luces
        _regalos(s)
        return
    for i, (w, y) in enumerate(((60, 236), (46, 220), (32, 204), (18, 190))):
        pygame.draw.polygon(s, (30, 110 + i * 10, 50), [(300 - w // 2, y + 18), (300 + w // 2, y + 18), (300, y - 4)])
    s.fill((100, 60, 30), (296, 254, 8, 8))
    pygame.draw.polygon(s, AMARILLO, [(300, 178), (303, 185), (297, 185)])
    _regalos(s)


def _regalos(s):
    for gx, gy, col in ((280, 250, ROSA), (318, 248, CIAN), (290, 268, AMARILLO), (312, 270, ROJO)):  # regalos
        s.fill(col, (gx, gy + 6, 10, 8))
        s.fill(BLANCO, (gx + 4, gy + 6, 2, 8))


def feria_panetones(s):
    for i in range(3):
        fx = 476 + i * 52
        for k in range(5):
            s.fill(ROJO if k % 2 == 0 else VERDE, (fx + k * 9, 232, 9, 8))
        s.fill((230, 220, 200), (fx, 240, 45, 22))
        for k in range(3):
            s.fill((240, 200, 60), (fx + 3 + k * 14, 244, 11, 12))     # cajas de panetón
            s.fill((60, 120, 200), (fx + 3 + k * 14, 248, 11, 3))
