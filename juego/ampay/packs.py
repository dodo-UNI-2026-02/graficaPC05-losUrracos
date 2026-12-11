"""Arte con los packs descargados, usados tal como vienen (sin recolorear ni editar sus imágenes).

- Mapas: piezas de 16×16 del RPG Urban Pack de Kenney (CC0), colocadas sobre la plantilla del juego (3 locales
  arriba con su puerta donde la simulación la espera, pista al medio y 3 espacios abiertos abajo).
- Personajes: 3 Direction NPC Characters de Szadi art. (6 cuerpos × 4 versiones de color, cuadros de 32×48).
- Vehículos (Pixel Vehicle de Kenney), Firulais (Shepardskin) y piezas de los finales (Roguelike Indoors y prisión).
- Lo que no viene en ningún pack (pantalla gigante, quiosco, sombrillas, 2 carritos,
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


PROPIAS = ASEPRITE / "famosos"                           # hojas retocadas de cada famoso (<id>.png, 256×144)
GRUPOS = ASEPRITE / "grupos"                             # tres variantes de 256×144 apiladas por hoja
CHICAS_PLAYA = GRUPOS / "Chicas_playa_packs.png"
MUSCULOSOS = GRUPOS / "Musculosos_playa_packs.png"
TAMANOS_CHICAS_PLAYA = ((27, 40), (29, 44), (29, 44))         # siluetas de 32–34 px, como los NPC de Szadi


@lru_cache(maxsize=None)
def hoja_propia(fid):
    """("@<id>", 0) si el famoso tiene su hoja propia en assets/aseprite/famosos/, si no None."""
    return ("@" + fid, 0) if (PROPIAS / f"{fid}.png").exists() else None


@lru_cache(maxsize=None)
def propio(categoria, nombre, escala=1):
    """Imagen retocada assets/aseprite/<categoria>/<nombre>.png (escalada), o None si no hay."""
    ruta = ASEPRITE / categoria / f"{nombre}.png"
    if not ruta.exists():
        return None
    img = pygame.image.load(str(ruta))
    img = img.convert_alpha() if pygame.display.get_surface() else img
    return pygame.transform.scale_by(img, escala) if escala != 1 else img


GIMP = ASEPRITE.parent / "gimp"                          # interfaz hecha en GIMP (assets/gimp/<nombre>.png)


@lru_cache(maxsize=None)
def gimp(nombre):
    """Pieza de interfaz hecha en GIMP, o None si no está (entonces se dibuja por código)."""
    if config.ARTE != "packs":
        return None
    ruta = GIMP / f"{nombre}.png"
    if not ruta.exists():
        return None
    img = pygame.image.load(str(ruta))
    return img.convert_alpha() if pygame.display.get_surface() else img


def nueve(img, ancho, alto, borde):
    """Estira una imagen por 9 partes (las esquinas de `borde` px no se deforman)."""
    w, h = img.get_size()
    b = borde
    out = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    xs = [(0, b, 0, b), (b, w - 2 * b, b, ancho - 2 * b), (w - b, b, ancho - b, b)]
    ys = [(0, b, 0, b), (b, h - 2 * b, b, alto - 2 * b), (h - b, b, alto - b, b)]
    for sx, sw, dx, dw in xs:
        for sy, sh, dy, dh in ys:
            if dw > 0 and dh > 0:
                trozo = img.subsurface((sx, sy, sw, sh))
                out.blit(pygame.transform.scale(trozo, (dw, dh)), (dx, dy))
    return out


def fijar_dia(ids):
    """Reparte las variantes entre los personajes del día sin repetir (mientras alcancen).
    Los que tienen hoja propia no gastan una variante de Szadi: esa queda para los extras."""
    clave = tuple(sorted(set(ids), key=ORDEN.index))
    if clave == _dia["ids"]:
        return
    usadas, asig = set(), {}
    for fid in clave:
        if hoja_propia(fid):
            asig[fid] = hoja_propia(fid)
            continue
        pref = PREFERIDO[fid]
        pool = MUJERES if _es_mujer(fid) else HOMBRES
        var = pref if pref not in usadas else next((v for v in pool if v not in usadas), pref)
        asig[fid] = var
        usadas.add(var)
    _dia.update(ids=clave, asig=asig,
                libres={"m": [v for v in MUJERES if v not in usadas] or MUJERES,
                        "h": [v for v in HOMBRES if v not in usadas] or HOMBRES})


def variante_de(fid):
    return _dia["asig"].get(fid) or hoja_propia(fid) or PREFERIDO[fid]


def variante_extra(e):
    """Usa hojas propias para los grupitos cuando corresponde y variantes de Szadi para el resto."""
    n = int("".join(ch for ch in e.id if ch.isdigit()) or 0)
    if e.tipo == "chica":
        if e.datos.get("playa") and CHICAS_PLAYA.is_file():
            return CHICAS_PLAYA.stem, e.datos["k"]
        pool = _dia["libres"]["m"]
    elif e.tipo == "musculoso":
        if MUSCULOSOS.is_file():
            return MUSCULOSOS.stem, e.datos["k"]
        pool = _dia["libres"]["h"]
        n += 3                                             # que no coincidan con los primeros extras
    else:
        pool = _dia["libres"]["m" if e.datos.get("largo") else "h"]
    return pool[n % len(pool)]


@lru_cache(maxsize=None)
def _hoja_szadi(nombre):
    if nombre in (CHICAS_PLAYA.stem, MUSCULOSOS.stem):
        ruta = GRUPOS / f"{nombre}.png"
    elif nombre.startswith("@"):                             # hoja propia: 3 filas, versión 0
        ruta = PROPIAS / f"{nombre[1:]}.png"
    else:
        return _cargar(SZADI / f"{nombre}.png")
    img = pygame.image.load(str(ruta))
    return img.convert_alpha() if pygame.display.get_surface() else img


@lru_cache(maxsize=None)
def _cuadro(hoja, fila, col, espejo):
    img = _hoja_szadi(hoja).subsurface((col * 32, fila * 48, 32, 48))
    if hoja == CHICAS_PLAYA.stem:
        img = pygame.transform.scale(img, TAMANOS_CHICAS_PLAYA[fila // 3])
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
    img = _cuadro(hoja, fila, col, d == "R")
    pie = (41 * img.get_height() + 47) // 48                # misma línea de apoyo tras escalar
    s.blit(img, (int(x) - img.get_width() // 2, int(y) - pie))


def fase_de(ident):
    return sum(map(ord, str(ident))) % 4


# ====================================================================== otros packs (vehículos, perro, finales)
VEHICULOS = RAIZ / "kenney_pixel_vehicle"                 # Kenney, CC0: vehículos de lado, miran a la derecha
PERRO = RAIZ / "shepardskin_perro"                        # Shepardskin, CC0: tiras PNG, el perro mira a la izquierda
ARBOL_NAVIDAD = RAIZ / "karsiori_arbol_navidad" / "arbol_verde.png"   # Karsiori, CC0: tira de 51×85 con luces animadas


@lru_cache(maxsize=1)
def _cuadros_arbol():
    if not activo() or not ARBOL_NAVIDAD.exists():
        return ()
    tira = pygame.image.load(str(ARBOL_NAVIDAD)).convert_alpha()
    h = tira.get_height()
    w = 51
    return tuple(tira.subsurface((i * w, 0, w, h)) for i in range(tira.get_width() // w))


def arbol_navidad(t):
    """Cuadro del árbol de Navidad animado (luces) para el tiempo t, o None si no está el pack."""
    cuadros = _cuadros_arbol()
    return cuadros[int(t * 8) % len(cuadros)] if cuadros else None


INTERIOR = RAIZ / "kenney_roguelike_indoors" / "roguelikeIndoor_transparent.png"   # Kenney, CC0: 16×16 + 1 px
PRISION = RAIZ / "adarshs_prision"                        # Adarsh S: piezas sueltas en alta resolución


def hay(ruta):
    return config.ARTE == "packs" and _ruta(ruta).exists()


@lru_cache(maxsize=None)
def vehiculo(nombre, escala=2, espejo=False):
    """Vehículo del Pixel Vehicle Pack escalado (sin suavizar). Por defecto mira a la derecha."""
    img = _cargar(VEHICULOS / f"{nombre}.png")
    img = pygame.transform.scale_by(img, escala)
    return pygame.transform.flip(img, True, False) if espejo else img


@lru_cache(maxsize=None)
def _tira_perro(anim):
    return _cargar(PERRO / f"perro_{anim}.png")


@lru_cache(maxsize=None)
def perro(anim, i, a_la_derecha):
    """Cuadro i de la animación del perro (camina, mira, sentado)."""
    tira = _tira_perro(anim)
    h = tira.get_height()
    n = {"camina": 6, "mira": 4, "sentado": 2}[anim]
    w = tira.get_width() // n
    img = tira.subsurface((i % n * w, 0, w, h))
    return pygame.transform.flip(img, True, False) if a_la_derecha else img


@lru_cache(maxsize=None)
def _hoja_interior():
    return _cargar(INTERIOR)


@lru_cache(maxsize=None)
def pieza_interior(i, escala=1):
    """Pieza de 16×16 del Roguelike Indoors (27 columnas, 1 px de separación)."""
    r, c = divmod(i, 27)
    img = _hoja_interior().subsurface((c * 17, r * 17, 16, 16))
    return pygame.transform.scale_by(img, escala) if escala != 1 else img


@lru_cache(maxsize=None)
def prision(nombre, ancho):
    """Pieza del pack de prisión reducida a `ancho` px (son imágenes grandes)."""
    img = _cargar(PRISION / f"{nombre}.png")
    alto = round(img.get_height() * ancho / img.get_width())
    return pygame.transform.smoothscale(img, (ancho, alto))


@lru_cache(maxsize=None)
def prision_estirada(nombre, ancho, alto):
    """Pieza del pack de prisión llevada a ancho × alto (para angostar los barrotes de la reja)."""
    return pygame.transform.smoothscale(_cargar(PRISION / f"{nombre}.png"), (ancho, alto))


@lru_cache(maxsize=None)
def pieza_grande(i, escala):
    """Pieza del RPG Urban escalada (para los finales)."""
    return pygame.transform.scale_by(pieza(i), escala)


__all__ = ["gimp", "nueve", "propio", "hoja_propia", "PROPIAS", "activo", "crear_fondo", "ventanas", "fijar_dia", "variante_de", "variante_extra", "dibujar", "VENDEDOR",
           "fase_de", "pieza", "hay", "vehiculo", "perro", "pieza_interior", "prision", "pieza_grande", "VEHICULOS",
           "PERRO", "INTERIOR", "PRISION"]
