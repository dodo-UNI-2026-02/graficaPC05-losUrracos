"""El Ampayómetro: evalúa qué tan jugosa es una foto (lógica pura, sin pygame).

Cada entidad que se pasa necesita: id, tipo ("famoso", "extra", "beba", "perro", "guardia", ...), x, y (pies),
mira (vector unitario), visible, disfrazado, cita_con (id o None) y bloqueando (solo guardias).
"""
from dataclasses import dataclass, field
from itertools import combinations
import math

from . import config
from .datos import LUGARES, FAMOSOS, CORTOS

CUERPO_W, CUERPO_H = 12, 24


@dataclass
class Foto:
    tipo: str = "aburrida"          # "pareja", "solo", "beba", "aburrida", "arruinada"
    pareja: tuple | None = None     # ids de los famosos
    protagonista: str | None = None  # famoso de una foto "solo"
    jugosidad: int = 0              # 0..100
    evidencia: str | None = None    # "solida" o "floja"
    lugar: str | None = None
    escandalo: str | None = None    # "oficial", "infidelidad", "romance"
    motivos: list = field(default_factory=list)
    arruinada: str | None = None
    detalle: dict = field(default_factory=dict)
    noche: float = 0.0              # 0 = tarde, 1 = noche cerrada (para el retoque)
    similitud: float = 0.0          # parecido (histogramas) con la foto emitida ayer
    retocada: bool = False          # ecualizada en la sala de edición
    robada: bool = False            # el programa rival ya la había sacado

    @property
    def famosos(self):
        if self.pareja:
            return list(self.pareja)
        return [self.protagonista] if self.protagonista else []


def caja_cuerpo(e):
    return (e.x - CUERPO_W / 2, e.y - CUERPO_H, CUERPO_W, CUERPO_H)


def area_interseccion(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    w = min(ax + aw, bx + bw) - max(ax, bx)
    h = min(ay + ah, by + bh) - max(ay, by)
    return max(0.0, w) * max(0.0, h)


def fraccion_dentro(e, rect):
    caja = caja_cuerpo(e)
    return area_interseccion(caja, rect) / (CUERPO_W * CUERPO_H)


def lugar_cercano(x, y, lugares=None):
    """Lugar más cercano entre los del mapa de hoy (`lugares` = ids; por defecto, todos)."""
    mejor, dmin = None, 1e9
    for lugar in (LUGARES[i] for i in lugares) if lugares else LUGARES.values():
        d = math.dist((x, y), lugar.puerta)
        if d < lugar.radio and d < dmin:
            mejor, dmin = lugar, d
    return mejor


def _clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def valor_lugar(lugar, noche):
    """Lo que aporta el lugar: el hotel y la disco pican mucho más de noche."""
    if lugar is None:
        return 0.05
    if lugar.nocturno:
        return lugar.valor * (0.55 + 0.45 * noche)
    return lugar.valor


def puntuar_pareja(a, b, rect, noche, relaciones, perro=False, lugares=None):
    """Devuelve (jugosidad 0..100, detalle) para dos famosos dentro del encuadre."""
    d = max(1e-6, math.dist((a.x, a.y), (b.x, b.y)))
    cercania = _clamp((60 - d) / 48)
    ux, uy = (b.x - a.x) / d, (b.y - a.y) / d
    miradas = (max(0.0, a.mira[0] * ux + a.mira[1] * uy) + max(0.0, -(b.mira[0] * ux + b.mira[1] * uy))) / 2
    mx, my = (a.x + b.x) / 2, (a.y + b.y) / 2
    lugar = lugar_cercano(mx, my, lugares)
    v_lugar = valor_lugar(lugar, noche)

    rx, ry, rw, rh = rect
    centro = math.dist((mx, my - CUERPO_H / 2), (rx + rw / 2, ry + rh / 2))
    centrado = 1 - _clamp(centro / (0.5 * min(rw, rh)))
    bw = abs(a.x - b.x) + CUERPO_W
    bh = abs(a.y - b.y) + CUERPO_H
    llenado = _clamp(bw * bh / (rw * rh) * 4)
    encuadre = 0.6 * centrado + 0.4 * llenado

    # Multiplicativo: para un ampay de 100 hace falta TODO a la vez (cerca, mirándose, buen lugar, buen encuadre)
    base = (cercania ** 0.7) * (0.35 + 0.65 * miradas) * (0.3 + 0.7 * v_lugar) * (0.7 + 0.3 * encuadre)
    if relaciones.son_pareja(a.id, b.id):
        escandalo, mult = "oficial", 0.4
    elif {a.id, b.id} == {"carlota", "cristian"}:          # los ex: ¿volvieron?
        escandalo, mult = "reconciliacion", 1.5
    elif relaciones.tiene_pareja(a.id) or relaciones.tiene_pareja(b.id):
        escandalo, mult = "infidelidad", 1.6
    else:
        escandalo, mult = "romance", 1.25
    if perro:
        mult *= 1.1
    jugosidad = int(round(_clamp(base * mult) * 100))
    return jugosidad, dict(cercania=cercania, miradas=miradas, lugar=lugar.id if lugar else None,
                           v_lugar=v_lugar, encuadre=encuadre, escandalo=escandalo, distancia=d)


def motivos_pareja(det, noche, perro):
    m = []
    if det["cercania"] < 0.3:
        m.append("- muy lejos")
    elif det["cercania"] > 0.75:
        m.append("+ pegaditos")
    if det["miradas"] < 0.3:
        m.append("- ni se miran")
    elif det["miradas"] > 0.7:
        m.append("+ ¡se miran!")
    if det["lugar"] and LUGARES[det["lugar"]].nocturno:
        m.append(f"+ {LUGARES[det['lugar']].corto}" + (" de noche" if noche > 0.5 else ""))
    if det["encuadre"] < 0.35:
        m.append("- mal encuadre")
    if det["escandalo"] == "oficial":
        m.append("- pareja oficial (bostezo)")
    elif det["escandalo"] == "reconciliacion":
        m.append("+ ¡los ex juntos otra vez!")
    elif det["escandalo"] == "infidelidad":
        m.append("+ ¡le saca la vuelta!")
    if perro:
        m.append("+ Firulais (ternura)")
    return m


def nivel_noche(hora):
    return _clamp((hora - config.INICIO_NOCHE + 0.15) / 0.3)


def evaluar(rect, entidades, hora, relaciones, obstaculos=(), zoom=0, lugares=None):
    """Evalúa la foto que se tomaría con el visor `rect` (x, y, w, h) en este instante."""
    foto = _evaluar(rect, entidades, hora, relaciones, obstaculos, zoom, lugares)
    foto.noche = nivel_noche(hora)
    return foto


def _evaluar(rect, entidades, hora, relaciones, obstaculos=(), zoom=0, lugares=None):
    noche = nivel_noche(hora)
    dentro = [e for e in entidades if e.visible and fraccion_dentro(e, rect) >= 0.6]

    # ¿Algo tapa la foto?
    for o in obstaculos:
        nombre = o[4] if len(o) > 4 else "combi"
        if area_interseccion(o[:4], rect) > 0.3 * rect[2] * rect[3]:
            return Foto(tipo="arruinada", arruinada=f"¡Se cruzó la {nombre}!", motivos=[f"- ¡{nombre}!"])
    for e in dentro:
        if e.tipo == "guardia" and e.bloqueando:
            return Foto(tipo="arruinada", arruinada="¡Mano en el lente!", motivos=["- guardaespaldas"])

    max_zoom = zoom >= len(config.ZOOMS) - 1
    famosos = [e for e in dentro if e.tipo == "famoso" and (not e.disfrazado or max_zoom)]
    disfrazados = [e for e in dentro if e.tipo == "famoso" and e.disfrazado and not max_zoom]
    perro = any(e.tipo == "perro" for e in dentro)
    beba = next((e for e in dentro if e.tipo == "beba"), None)

    mejor = None
    for a, b in combinations(famosos, 2):
        j, det = puntuar_pareja(a, b, rect, noche, relaciones, perro, lugares)
        if mejor is None or j > mejor[0]:
            mejor = (j, a, b, det)

    if mejor:
        j, a, b, det = mejor
        evidencia = "solida" if (a.cita_con == b.id and b.cita_con == a.id) else "floja"
        foto = Foto(tipo="pareja", pareja=(a.id, b.id), jugosidad=j, evidencia=evidencia, lugar=det["lugar"],
                    escandalo=det["escandalo"], motivos=motivos_pareja(det, noche, perro), detalle=det)
        if beba is None or j >= 45:
            return foto

    if beba is not None:
        return Foto(tipo="beba", jugosidad=45, evidencia="solida", motivos=["+ ¡La Beba Sideral!"])

    if famosos:
        f = famosos[0]
        lugar = lugar_cercano(f.x, f.y, lugares)
        j = int(round(8 + 22 * valor_lugar(lugar, noche) + (5 if perro else 0)))
        return Foto(tipo="solo", protagonista=f.id, jugosidad=j, evidencia="solida",
                    lugar=lugar.id if lugar else None,
                    motivos=[f"- {CORTOS[f.id]} solito"] + (["+ Firulais"] if perro else []))

    motivos = ["- ¿y este quién es? (disfrazado)"] if disfrazados else ["- nadie famoso"]
    return Foto(tipo="aburrida", jugosidad=2 if dentro else 0, motivos=motivos)
