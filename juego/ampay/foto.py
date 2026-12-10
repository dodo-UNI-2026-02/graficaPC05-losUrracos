"""El Ampayómetro: evalúa qué tan jugosa es una foto (lógica pura, sin pygame).

Idea simple: el chisme sale de lo que el famoso tiene al lado. Otro famoso, un carrito ambulante, el perro,
el grupito de chicas (si es famoso) o el de musculosos (si es famosa). Si no tiene nada al lado, es una foto
"solo" que pica poco.

Cada entidad que se pasa necesita: id, tipo ("famoso", "carrito", "perro", "chica", "musculoso", ...),
x, y (pies) y visible. Los carritos llevan datos["tipo"] (emoliente, anticuchos...).
"""
from dataclasses import dataclass, field
import math

from . import config
from .datos import LUGARES, FAMOSOS, CORTOS

CUERPO_W, CUERPO_H = config.CUERPO_W, config.CUERPO_H   # 12×24 con el arte por código, 14×34 con los packs


@dataclass
class Foto:
    tipo: str = "aburrida"          # "chisme", "aburrida" o "arruinada"
    situacion: str | None = None    # "pareja", "carrito", "perro", "chicas", "musculosos" o "solo"
    protagonista: str | None = None  # famoso de la foto
    otro: str | None = None         # el otro famoso (pareja) o el tipo de carrito
    jugosidad: int = 0              # 0..100
    lugar: str | None = None
    motivos: list = field(default_factory=list)
    arruinada: str | None = None
    noche: float = 0.0              # 0 = tarde, 1 = noche cerrada
    robada: bool = False            # Peluchón y Yiyí ya lo estaban grabando

    @property
    def famosos(self):
        fs = [self.protagonista] if self.protagonista else []
        if self.situacion == "pareja" and self.otro:
            fs.append(self.otro)
        return fs


def caja_cuerpo(e):
    return (e.x - CUERPO_W / 2, e.y - CUERPO_H, CUERPO_W, CUERPO_H)


def area_interseccion(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    w = min(ax + aw, bx + bw) - max(ax, bx)
    h = min(ay + ah, by + bh) - max(ay, by)
    return max(0.0, w) * max(0.0, h)


def fraccion_dentro(e, rect):
    return area_interseccion(caja_cuerpo(e), rect) / (CUERPO_W * CUERPO_H)


def lugar_cercano(x, y, lugares=None):
    """Lugar más cercano entre los del mapa de hoy (`lugares` = ids; por defecto, todos)."""
    mejor, dmin = None, 1e9
    for lugar in (LUGARES[i] for i in lugares) if lugares else LUGARES.values():
        d = math.dist((x, y), lugar.puerta)
        if d < lugar.radio * 1.6 and d < dmin:
            mejor, dmin = lugar, d
    return mejor


def _clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def nivel_noche(hora):
    return _clamp((hora - config.INICIO_NOCHE + 0.15) / 0.3)


def _encuadre(px, py, rect):
    """1 si el chisme está al centro del visor, 0 si está en el borde."""
    rx, ry, rw, rh = rect
    centro = math.dist((px, py - CUERPO_H / 2), (rx + rw / 2, ry + rh / 2))
    return 1 - _clamp(centro / (0.5 * min(rw, rh)))


def _situaciones(f, dentro):
    """Lo que el famoso `f` tiene al lado: [(situación, entidad, distancia)]."""
    fam = FAMOSOS[f.id]
    res = []
    for e in dentro:
        if e is f:
            continue
        d = math.dist((f.x, f.y), (e.x, e.y))
        if e.tipo == "famoso" and d < 44:
            res.append(("pareja", e, d))
        elif d > config.RADIO_SITUACION:
            continue
        elif e.tipo == "carrito":
            res.append(("carrito", e, d))
        elif e.tipo == "perro":
            res.append(("perro", e, d))
        elif e.tipo == "chica" and not fam.mujer:
            res.append(("chicas", e, d))
        elif e.tipo == "musculoso" and fam.mujer:
            res.append(("musculosos", e, d))
    return res


MOTIVO = {"pareja": "+ ¡con {o}!", "carrito": "+ junto al {o}", "perro": "+ con Firulais",
          "chicas": "+ ¡rodeado de chicas!", "musculosos": "+ ¡entre musculosos!", "solo": "- solito, sin chisme"}


def evaluar(rect, entidades, hora, obstaculos=(), lugares=None):
    """Evalúa la foto que se tomaría con el visor `rect` (x, y, w, h) en este instante."""
    noche = nivel_noche(hora)
    # ¿Algo tapa la foto?
    for o in obstaculos:
        nombre = o[4] if len(o) > 4 else "combi"
        if area_interseccion(o[:4], rect) > 0.3 * rect[2] * rect[3]:
            return Foto(tipo="arruinada", arruinada=f"¡Se cruzó la {nombre}!", motivos=[f"- ¡{nombre}!"], noche=noche)
    dentro = [e for e in entidades if e.visible and fraccion_dentro(e, rect) >= 0.6]
    famosos = [e for e in dentro if e.tipo == "famoso"]
    if not famosos:
        return Foto(tipo="aburrida", jugosidad=2 if dentro else 0, motivos=["- nadie famoso"], noche=noche)

    mejor = None                                   # (jugosidad, famoso, situación, otra entidad)
    for f in famosos:
        opciones = _situaciones(f, dentro) or [("solo", None, 0.0)]
        for sit, e, d in opciones:
            if e is None:
                cerca, px, py = 1.0, f.x, f.y
            else:
                cerca = _clamp((44 - d) / 30) if sit == "pareja" else _clamp((config.RADIO_SITUACION + 8 - d) / 30)
                px, py = (f.x + e.x) / 2, (f.y + e.y) / 2
            j = config.SITUACIONES[sit] * (cerca ** 0.7) * (0.55 + 0.45 * _encuadre(px, py, rect))
            j = int(round(_clamp(j) * 100))
            if mejor is None or j > mejor[0]:
                mejor = (j, f, sit, e)

    j, f, sit, e = mejor
    otro = None
    if sit == "pareja":
        otro = e.id
    elif sit == "carrito":
        otro = e.datos.get("tipo", "carrito")
    lugar = lugar_cercano(f.x, f.y, lugares)
    nombre_otro = CORTOS.get(otro, otro) if otro else ""
    motivos = [MOTIVO[sit].format(o=nombre_otro)]
    if sit != "solo" and j < 40:
        motivos.append("- acércate más / céntralo")
    return Foto(tipo="chisme", situacion=sit, protagonista=f.id, otro=otro, jugosidad=j,
                lugar=lugar.id if lugar else None, motivos=motivos, noche=noche)
