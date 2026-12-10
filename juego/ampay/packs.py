"""Arte con los packs descargados, usados tal como vienen (sin recolorear ni editar sus imágenes).

- Mapas: piezas de 16×16 del RPG Urban Pack de Kenney (CC0), colocadas sobre la plantilla del juego (3 locales
  arriba con su puerta donde la simulación la espera, pista al medio y 3 espacios abiertos abajo).
- Personajes: 3 Direction NPC Characters de Szadi art. (6 cuerpos × 4 versiones de color, cuadros de 32×48).
- Lo que no viene en ningún pack (pantalla gigante, quiosco, sombrillas, árbol de Navidad, carritos, combi, perro,
  letreros...) sigue dibujado por código (decorados.py y sprites.py).

Las versiones retocadas en Aseprite reemplazarán estos archivos más adelante (ver docs/06_assets_estado.md).
"""
from functools import lru_cache
from pathlib import Path

import pygame

from . import config, decorados
from .datos import ESPECIALES, FAMOSOS

RAIZ = Path(__file__).resolve().parents[1] / "assets" / "packs"
KENNEY = RAIZ / "kenney_rpg_urban" / "tilemap_packed.png"
SZADI = RAIZ / "szadi_npc"
T, COLS = 16, 27


def activo():
    return config.ARTE == "packs" and KENNEY.exists() and (SZADI / "Male1.png").exists()


ASEPRITE = RAIZ.parent / "aseprite"                     # versiones retocadas: reemplazan al pack si existen


def _ruta(ruta):
    propia = ASEPRITE / ruta.relative_to(RAIZ)
    return propia if propia.exists() else ruta


def _cargar(ruta):
    img = pygame.image.load(str(_ruta(ruta)))
    return img.convert_alpha() if pygame.display.get_surface() else img


# ====================================================================== Kenney: piezas de 16×16
@lru_cache(maxsize=None)
def _hoja_kenney():
    return _cargar(KENNEY)


def pieza(i):
    r, c = divmod(i, COLS)
    return _hoja_kenney().subsurface((c * T, r * T, T, T))


def _xs(x0, x1):
    """Posiciones de las piezas para cubrir [x0, x1): la última se encaja al borde (se superpone si sobra)."""
    xs = list(range(x0, x1 - T, T))
    return xs + [x1 - T]


def caja(s, x0, y0, x1, y1, esq):
    """Rectángulo con un juego de 9 piezas (esquinas, bordes y centro). `esq` = pieza de arriba a la izquierda."""
    xs, ys = _xs(x0, x1), _xs(y0, y1)
    for y in ys:
        fila = 0 if y == y0 else (2 if y == ys[-1] else 1)
        for x in xs:
            col = 0 if x == x0 else (2 if x == xs[-1] else 1)
            s.blit(pieza(esq + fila * COLS + col), (x, y))


MUROS = {"rojo": (17, 71, 98), "naranja": (125, 179, 206)}   # fila de arriba, del medio y de abajo (izq., centro, der.)
PISO = {"gris": 8, "beige": 89, "pasto": 0, "agua": 170}      # juegos de 9 piezas


def muro(s, x0, y0, x1, y1, color):
    arriba, medio, abajo = MUROS[color]
    xs, ys = _xs(x0, x1), _xs(y0, y1)
    for y in ys:
        base = arriba if y == y0 else (abajo if y == ys[-1] else medio)
        for x in xs:
            s.blit(pieza(base + (0 if x == x0 else (2 if x == xs[-1] else 1))), (x, y))


# ventanas que se encienden de noche: (x, y, w, h) del vidrio, por mapa (las llena _edificio)
_VENTANAS = {}


def ventanas(mapa):
    if mapa not in _VENTANAS:
        crear_fondo(mapa)
    return _VENTANAS[mapa]


def _edificio(s, mapa, x0, x1, techo, color, ventana, filas=(50, 72), puerta=None, vitrina=False, toldo=False):
    caja(s, x0, 0, x1, 34, PISO[techo])                   # techo plano visto desde arriba
    muro(s, x0, 30, x1, 112, color)                       # fachada (la puerta queda en y≈96-112)
    cx = (x0 + x1) // 2
    for vy in filas:
        for vx in range(x0 + 10, x1 - 22, 24):
            if vitrina and abs(vx + 8 - cx) < 40 and vy == filas[-1]:
                continue
            s.blit(pieza(ventana), (vx, vy))
            _VENTANAS[mapa].append((vx + 4, vy + 4, 8, 8))
    if toldo:
        for x in range(cx - 40, cx + 40, T):
            s.blit(pieza(329), (x, 80))
    if vitrina:                                            # vitrina de 3 piezas con la entrada al medio
        for k, i in enumerate((386, 387, 388)):
            s.blit(pieza(i), (cx - 24 + k * T, 96))
    elif puerta:
        s.blit(pieza(puerta), (cx - 8, 96))


def _veredas_y_pista(s, pista="asfalto"):
    caja(s, -T, 112, config.ANCHO + T, 140, PISO["gris"])          # vereda de arriba
    if pista == "asfalto":
        for y in _xs(140, 202):
            for x in range(0, config.ANCHO, T):
                s.blit(pieza(460), (x, y))
        for x in range(0, config.ANCHO, T):                          # línea discontinua al medio
            s.blit(pieza(433), (x, 162))
        for y in (140, 156, 172, 186):                               # cruce peatonal frente a la disco
            for x in (304, 320):
                s.blit(pieza(434), (x, y))
    else:                                                            # camino de arena de la playa
        caja(s, -T, 140, config.ANCHO + T, 202, PISO["beige"])
    caja(s, -T, 202, config.ANCHO + T, 222, PISO["gris"])          # vereda de abajo


def _arbol(s, x, y):
    """Árbol de 1×2 piezas con la base en (x, y)."""
    s.blit(pieza(232), (x - 8, y - 32))
    s.blit(pieza(259), (x - 8, y - 16))


def _fondo_barrio():
    s = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
    caja(s, -T, -T, config.ANCHO + T, 112, PISO["gris"])
    for x in (215, 428):
        _arbol(s, x, 110)
    _edificio(s, "barrio", 14, 206, "beige", "rojo", 363, puerta=285)                   # Hotel Pasión
    _edificio(s, "barrio", 224, 416, "gris", "naranja", 390, vitrina=True, toldo=True)  # Disco La Cumbia
    caja(s, 440, 6, 628, 112, PISO["pasto"])                                            # estadio: cancha
    for x in range(440, 628, T):
        if not 518 <= x <= 542:                                                         # deja la entrada libre
            s.blit(pieza(356), (min(x, 612), 96))
    decorados.torres_estadio(s)
    _veredas_y_pista(s)
    caja(s, -T, 222, config.ANCHO + T, 300 + T, PISO["gris"])
    caja(s, 14, 222, 162, 300, PISO["beige"])                                           # quiosco
    decorados.quiosco_diarios(s)
    caja(s, 176, 224, 456, 300 + T, PISO["pasto"])                                       # plaza
    caja(s, 268, 236, 324, 266, PISO["agua"])                                           # pileta
    for x, y in ((194, 250), (436, 252), (200, 300)):
        _arbol(s, x, y)
    for bx in (210, 400):
        s.blit(pieza(270), (bx, 278))
        s.blit(pieza(271), (bx + T, 278))
    decorados.pantalla_gigante(s)
    caja(s, 466, 230, 632, 300 + T, PISO["beige"])                                       # cevichería
    decorados.toldo_cevicheria(s)
    for x in (486, 586):
        s.blit(pieza(303), (x, 252))
    return s


def _fondo_playa():
    s = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
    caja(s, -T, -T, config.ANCHO + T, 112, PISO["gris"])
    for x in (215, 428):
        _arbol(s, x, 110)
    _edificio(s, "playa", 14, 206, "beige", "naranja", 363, puerta=285, toldo=True)     # Club Los Pitucos
    _edificio(s, "playa", 224, 416, "gris", "rojo", 390, vitrina=True)                  # Disco Sunset
    _edificio(s, "playa", 440, 628, "gris", "naranja", 390, filas=(40, 58, 76), puerta=412)  # Condominio Las Brisas
    _veredas_y_pista(s, pista="arena")
    caja(s, -T, 222, config.ANCHO + T, 282, PISO["beige"])                              # arena
    caja(s, -T, 274, config.ANCHO + T, 300 + 2 * T, PISO["agua"])                       # mar
    decorados.olas(s, 278)
    decorados.canillita(s)
    decorados.pantalla_gigante(s, -12)
    decorados.sombrillas_y_toallas(s)
    return s


def _fondo_navidad():
    s = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
    caja(s, -T, -T, config.ANCHO + T, 112, PISO["gris"])
    _edificio(s, "navidad", 14, 206, "beige", "naranja", 363, puerta=283)               # Hostal Noche Buena
    _edificio(s, "navidad", 224, 416, "gris", "rojo", 363, puerta=285, toldo=True)      # Chifa Dragón Feliz
    caja(s, 440, 0, 628, 34, PISO["gris"])                                              # Galería Gamarrita
    muro(s, 440, 30, 628, 112, "naranja")
    for y in (48, 72):
        for x in range(452, 612, 48):
            for k, i in enumerate((359, 360, 361) if y == 48 else (386, 387, 388)):
                s.blit(pieza(i), (x + k * T, y))
    s.blit(pieza(412), (526, 96))
    _veredas_y_pista(s)
    caja(s, -T, 222, config.ANCHO + T, 300 + T, PISO["gris"])                          # plaza de piedra
    decorados.quiosco_navideno(s)
    decorados.arbol_navidad(s)
    decorados.pantalla_gigante(s)
    caja(s, 466, 226, 632, 300 + T, PISO["beige"])
    decorados.feria_panetones(s)
    return s


def crear_fondo(mapa="barrio"):
    _VENTANAS[mapa] = []
    return {"barrio": _fondo_barrio, "playa": _fondo_playa, "navidad": _fondo_navidad}[mapa]()


# ====================================================================== Szadi: personajes
# Cada variante = (hoja, versión de color 0..3). Se eligió por parecido con los colores de cada famoso.
PREFERIDO = {
    # hombres
    "paulin": ("Male4", 0), "cristian": ("Male2", 3), "morsita": ("Male2", 0), "gato": ("Male1", 1),
    "cuerwen": ("Male3", 0), "focacha": ("Male4", 1), "aladino": ("Male4", 2), "heart": ("Male1", 3),
    "peluchon": ("Male2", 2),
    # mujeres (solo hay 8 variantes para 10 famosas: dos se repiten si coinciden el mismo día)
    "brenda": ("Female1", 2), "yamila": ("Female2", 0), "pancera": ("Female2", 2), "blanca": ("Female1", 3),
    "carlota": ("Female1", 0), "cheila": ("Female1", 1), "lopera": ("Female2", 1), "senito": ("Female2", 3),
    "susy": ("Female2", 0), "yiyi": ("Female1", 2),
}
VENDEDOR = ("Male3", 2)                                   # el de los carritos: señor calvo de bigote
MUJERES = [(h, v) for h in ("Female1", "Female2") for v in range(4)]
HOMBRES = [(h, v) for h in ("Male4", "Male1", "Male2", "Male3") for v in range(4) if (h, v) != VENDEDOR]
ORDEN = list(FAMOSOS) + list(ESPECIALES)
_dia = {"ids": None, "asig": {}, "libres": {"m": MUJERES, "h": HOMBRES}}


def _es_mujer(fid):
    f = FAMOSOS.get(fid) or ESPECIALES.get(fid)
    return bool(f and f.mujer)


def fijar_dia(ids):
    """Reparte las variantes entre los personajes del día sin repetir (mientras alcancen)."""
    clave = tuple(sorted(set(ids), key=ORDEN.index))
    if clave == _dia["ids"]:
        return
    usadas, asig = set(), {}
    for fid in clave:
        pref = PREFERIDO[fid]
        pool = MUJERES if _es_mujer(fid) else HOMBRES
        var = pref if pref not in usadas else next((v for v in pool if v not in usadas), pref)
        asig[fid] = var
        usadas.add(var)
    _dia.update(ids=clave, asig=asig,
                libres={"m": [v for v in MUJERES if v not in usadas] or MUJERES,
                        "h": [v for v in HOMBRES if v not in usadas] or HOMBRES})


def variante_de(fid):
    return _dia["asig"].get(fid) or PREFERIDO[fid]


def variante_extra(e):
    """Extras, chicas y musculosos: toman las variantes que no usa ningún famoso ese día."""
    n = int("".join(ch for ch in e.id if ch.isdigit()) or 0)
    if e.tipo == "chica":
        pool = _dia["libres"]["m"]
    elif e.tipo == "musculoso":
        pool = _dia["libres"]["h"]
        n += 3                                             # que no coincidan con los primeros extras
    else:
        pool = _dia["libres"]["m" if e.datos.get("largo") else "h"]
    return pool[n % len(pool)]


@lru_cache(maxsize=None)
def _hoja_szadi(nombre):
    return _cargar(SZADI / f"{nombre}.png")


@lru_cache(maxsize=None)
def _cuadro(hoja, fila, col, espejo):
    img = _hoja_szadi(hoja).subsurface((col * 32, fila * 48, 32, 48))
    return pygame.transform.flip(img, True, False) if espejo else img


def direccion(mira):
    mx, my = mira
    if abs(mx) > abs(my) * 0.8:
        return "R" if mx > 0 else "L"
    return "D" if my >= 0 else "U"


def dibujar(s, var, x, y, mira=(0, 1), paso=0.0, moviendo=False, fase=0.0):
    """Dibuja la variante con los pies en (x, y). Filas: lado (mira a la izquierda), frente, espalda."""
    hoja, v = var
    d = direccion(mira)
    fila = v * 3 + {"L": 0, "R": 0, "D": 1, "U": 2}[d]
    if moviendo:
        col = 4 + int(paso * 1.3) % 4                      # 4 cuadros de caminar
    else:
        col = int(pygame.time.get_ticks() / 250 + fase) % 4  # 4 cuadros de respirar
    s.blit(_cuadro(hoja, fila, col, d == "R"), (int(x) - 16, int(y) - 41))


def fase_de(ident):
    return sum(map(ord, str(ident))) % 4


__all__ = ["activo", "crear_fondo", "ventanas", "fijar_dia", "variante_de", "variante_extra", "dibujar", "VENDEDOR",
           "fase_de", "pieza"]
