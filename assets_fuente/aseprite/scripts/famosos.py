"""Hojas propias de los famosos (retoques sobre Szadi y sobre las hojas de Jorly).

Uso (desde la raíz del repo):  python assets_fuente/aseprite/scripts/famosos.py
Escribe, por cada famoso:
  assets_fuente/aseprite/famosos/<id>_base.png   la hoja de partida (Szadi o Jorly), sin tocar
  assets_fuente/aseprite/famosos/<id>.png        el resultado
  juego/assets/aseprite/famosos/<id>.png         la copia que carga el juego
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retoque as R  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]
SZADI = RAIZ / "juego" / "assets" / "packs" / "szadi_npc"
JORLY = RAIZ / "assets_fuente" / "piskel" / "jorly"
SALIDA = RAIZ / "assets_fuente" / "aseprite" / "famosos"
JUEGO = RAIZ / "juego" / "assets" / "aseprite" / "famosos"


# ------------------------------------------------------------------ fáciles (sobre Szadi)
def paulin():
    """Paulin Warrior (Male4 v0): gorra azul y polo blanco."""
    a = R.cargar(SZADI / "Male4.png", 0)
    k = R.contorno(a)
    pal = {"k": k, "b": (35, 55, 140, 255), "l": (250, 250, 250, 255), "d": (20, 30, 85, 255)}
    d = R.desplazamientos(a)
    R.recolorear(a, lambda c: c[1] > c[0] + 15 and not R.es_piel(c),
                 R.rampa([(150, 155, 170), (195, 200, 212), (232, 234, 240), (250, 250, 252)]), y_rango=(18, 28))
    R.recolorear(a, lambda c: c[1] > c[0] + 15 and not R.es_piel(c),
                 R.rampa([(20, 28, 70), (30, 42, 100), (45, 60, 135)]), y_rango=(28, 37))
    frente = ["...kkkkkkk...",
              "..kbbbbbbbk..",
              ".kbbblllbbbk.",
              ".kbbbbbbbbbk.",
              "kbbbbbbbbbbbk",
              "kdddddddddddk"]
    lado = ["......kkkkkk...",
            ".....kbbbbbbk..",
            "....kbbbbbbbbk.",
            "....kbbbbbbbbbk",
            "....kbbbbbbbbbk",
            "kkkkkddddddddk.",
            "kddddk........."]
    espalda = ["...kkkkkkk...",
               "..kbbbbbbbk..",
               ".kbbbbbbbbbk.",
               ".kbbbbbbbbbk.",
               "kbbbbbbbbbbbk",
               "kbbbkkkkkbbbk"]
    R.estampar(a, 1, frente, (10, 5), pal, d)
    R.estampar(a, 0, lado, (7, 5), pal, d)
    R.estampar(a, 2, espalda, (10, 5), pal, d)
    return a


def cuerwen():
    """Cuerwen el Cachudo (Male3 v0): cachos con lucecitas (y sin la pluma del sombrero)."""
    a = R.cargar(SZADI / "Male3.png", 0)
    k = R.contorno(a)
    d = R.desplazamientos(a)
    for fila in range(3):                                         # quita la pluma (blanco y azul petróleo)
        for col in range(R.COLS):
            fr = R.cuadro(a, fila, col)
            for y in range(0, 12):
                for x in range(R.W):
                    c = tuple(int(v) for v in fr[y, x, :3])
                    if fr[y, x, 3] and (sum(c) > 600 or c == (26, 56, 76)):
                        vecinos = [tuple(int(v) for v in fr[y + dy2, x + dx2, :3])
                                   for dy2, dx2 in ((0, -1), (0, 1), (1, 0), (-1, 0))
                                   if 0 <= y + dy2 < R.H and 0 <= x + dx2 < R.W and fr[y + dy2, x + dx2, 3]
                                   and 120 < sum(fr[y + dy2, x + dx2, :3].astype(int)) <= 600]
                        if len(vecinos) >= 2:
                            fr[y, x, :3] = vecinos[0]                # dentro del sombrero: color vecino
                        else:
                            fr[y, x] = 0
            for _ in range(3):                                    # contorno que quedó suelto
                quitar = []
                for y in range(0, 12):
                    for x in range(R.W):
                        if fr[y, x, 3] and sum(fr[y, x, :3].astype(int)) <= 120:
                            color = any(0 <= y + dy2 < R.H and 0 <= x + dx2 < R.W and fr[y + dy2, x + dx2, 3]
                                        and sum(fr[y + dy2, x + dx2, :3].astype(int)) > 120
                                        for dy2 in (-1, 0, 1) for dx2 in (-1, 0, 1))
                            if not color:
                                quitar.append((y, x))
                for y, x in quitar:
                    fr[y, x] = 0
    pal = {"k": k, "w": (238, 228, 205, 255), "r": (255, 60, 70, 255), "y": (255, 225, 40, 255),
           "g": (60, 230, 100, 255)}
    cachos = ["kk..............kk",
              "krk............kgk",
              "kwwk..........kwwk",
              ".kwyk........kywk.",
              "..kwwk......kwwk..",
              "...kwrk....kgwk...",
              "....kwwk..kwwk...."]
    for fila in range(3):
        R.estampar(a, fila, cachos, (6 if fila == 0 else 7, 0), pal, d)
    return a


def heart():
    """Mario Heart (Male1 v3): casco rojo con franja blanca y corazón en el pecho."""
    a = R.cargar(SZADI / "Male1.png", 3)
    d = R.desplazamientos(a)

    def es_pelo(c):
        return not R.es_piel(c) and 28 < R.luz(c) < 115 and max(c) - min(c) < 30

    R.recolorear(a, es_pelo, R.rampa([(120, 15, 25), (180, 25, 35), (225, 45, 50), (250, 110, 110)], 28, 110),
                 y_rango=(3, 12))
    franja = ["ww"] * 5
    pal = {"w": (250, 250, 250, 255), "r": (235, 40, 70, 255)}
    R.estampar(a, 1, franja, (15, 6), pal, d, solo_sobre_cuerpo=True)
    R.estampar(a, 2, franja, (15, 6), pal, d, solo_sobre_cuerpo=True)
    R.estampar(a, 0, franja, (15, 6), pal, d, solo_sobre_cuerpo=True)
    corazon = ["rr.rr", "rrrrr", ".rrr.", "..r.."]
    R.estampar(a, 1, corazon, (13, 22), pal, d)
    return a


def brenda():
    """Brenda Brillo (Female1 v2): corona de reina de belleza en lugar del lazo."""
    a = R.cargar(SZADI / "Female1.png", 2)
    k = R.contorno(a)
    d = R.desplazamientos(a)
    R.recolorear(a, lambda c: (c[1] > c[0] + 30 and c[2] > c[0]) or (c[0] > 180 and c[2] > 100 and c[1] < 140),
                 lambda c: (230, 200, 60), y_rango=(3, 11))       # el lazo (turquesa y rosa) pasa a dorado
    R.recolorear(a, lambda c: (c[1] > c[0] + 15 and c[2] >= c[0]) or (c[0] > 180 and c[1] < 140),
                 R.rampa([(95, 70, 30), (150, 115, 45), (200, 165, 70)], 30, 160), filas=[2], y_rango=(3, 16))
    pal = {"k": k, "g": (250, 205, 40, 255), "l": (255, 245, 160, 255), "d": (175, 125, 20, 255),
           "r": (220, 40, 100, 255)}
    frente = [".k...k...k.",
              "kgk.klk.kgk",
              "kggkgggkggk",
              "kggggrggggk",
              "kdddddddddk"]
    lado = [".k..k..k.",
            "kgkkgkkgk",
            "kgggggggk",
            "kgggrgggk",
            "kdddddddk"]
    R.estampar(a, 1, frente, (10, 3), pal, d)
    R.estampar(a, 2, frente, (10, 3), pal, d)
    R.estampar(a, 0, lado, (10, 3), pal, d)
    return a


def susy():
    """Susy Diez (Female2 v0): banda cruzada de miss."""
    a = R.cargar(SZADI / "Female2.png", 0)
    d = R.desplazamientos(a)
    pal = {"b": (235, 35, 60, 255), "d": (160, 20, 45, 255)}
    frente = ["." * j + "bd" for j in range(10)]
    espalda = ["." * (9 - j) + "bd" for j in range(10)]
    lado = ["." * (j // 2) + "bd" for j in range(9)]
    R.estampar(a, 1, frente, (11, 20), pal, d, solo_sobre_cuerpo=True)
    R.estampar(a, 2, espalda, (10, 20), pal, d, solo_sobre_cuerpo=True)
    R.estampar(a, 0, lado, (12, 20), pal, d, solo_sobre_cuerpo=True)
    return a


# ------------------------------------------------------------------ arreglos a las hojas de Jorly
def cristian():
    """Cristian Domingo (hoja de Jorly): lentes oscuros con brillo y todo de negro."""
    a = R.cargar(JORLY / "Cristian_Domingo.png")
    oscuro, brillo = (22, 24, 32), (175, 205, 240)
    for fila in range(3):
        for col in range(R.COLS):
            fr = R.cuadro(a, fila, col)
            lentes = [(y, x) for y in range(10, 18) for x in range(R.W)
                      if fr[y, x, 3] and int(fr[y, x, 1]) > int(fr[y, x, 0]) + 20 and int(fr[y, x, 2]) > int(fr[y, x, 0]) + 20]
            for y, x in lentes:
                fr[y, x, :3] = oscuro
            grupos = []
            for y, x in sorted(lentes, key=lambda p: (p[1], p[0])):
                if grupos and x - grupos[-1][-1][1] <= 1:
                    grupos[-1].append((y, x))
                else:
                    grupos.append([(y, x)])
            for g in grupos:
                y, x = min(g)
                fr[y, x, :3] = brillo
    R.recolorear(a, lambda c: not R.es_piel(c) and R.luz(c) > 30,
                 R.rampa([(28, 28, 34), (42, 42, 50), (60, 60, 70), (84, 84, 96)], 30, 120), y_rango=(18, 42))
    return a


def focacha():
    """Focacha Farfulla (hoja de Jorly): sin la túnica marrón que asomaba de lado y sin el punto rojo en la nuca."""
    a = R.cargar(JORLY / "Focacha_Farfulla_Camiseta_Peru.png")
    sombra = (200, 202, 212)
    for col in range(R.COLS):
        fr = R.cuadro(a, 2, col)                                # espalda: el rojo del cuello pasa a camiseta
        for y in range(16, 23):
            for x in range(R.W):
                r, g, b, al = (int(v) for v in fr[y, x])
                if al and r > 150 and g < 80:
                    fr[y, x, :3] = (240, 240, 244)
        fr = R.cuadro(a, 0, col)                                # de lado: la tira marrón detrás de la camiseta
        for y in range(19, 29):
            fila_blanca = [x for x in range(R.W) if fr[y, x, 3] and fr[y, x, :3].min() > 180]
            if not fila_blanca:
                continue
            x0 = min(fila_blanca)
            for x in range(max(0, x0 - 3), x0):
                c = tuple(int(v) for v in fr[y, x, :3])
                if fr[y, x, 3] and not R.es_piel(c) and 35 < R.luz(c) < 110 and not (c[0] > 120 and c[1] < 80):
                    fr[y, x, :3] = sombra
    return a


FAMOSOS = {   # id del juego -> (función, de dónde sale)
    "paulin": (paulin, ("szadi", "Male4", 0)),
    "cuerwen": (cuerwen, ("szadi", "Male3", 0)),
    "heart": (heart, ("szadi", "Male1", 3)),
    "brenda": (brenda, ("szadi", "Female1", 2)),
    "susy": (susy, ("szadi", "Female2", 0)),
    "cristian": (cristian, ("jorly", "Cristian_Domingo.png")),
    "focacha": (focacha, ("jorly", "Focacha_Farfulla_Camiseta_Peru.png")),
}
SIN_CAMBIOS = {"cheila": "Cheila_Riojas_Rubia_Falda_Corta.png"}   # hojas de Jorly que van tal cual


def base_de(origen):
    if origen[0] == "szadi":
        return R.cargar(SZADI / f"{origen[1]}.png", origen[2])
    return R.cargar(JORLY / origen[1])


def main(ids=None):
    for fid, (fn, origen) in FAMOSOS.items():
        if ids and fid not in ids:
            continue
        R.guardar(base_de(origen), SALIDA / f"{fid}_base.png")
        final = fn()
        R.guardar(final, SALIDA / f"{fid}.png")
        R.guardar(final, JUEGO / f"{fid}.png")
        print("ok", fid)
    for fid, archivo in SIN_CAMBIOS.items():
        JUEGO.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(JORLY / archivo, JUEGO / f"{fid}.png")
        print("ok", fid, "(Jorly, sin cambios)")


if __name__ == "__main__":
    main(sys.argv[1:])
