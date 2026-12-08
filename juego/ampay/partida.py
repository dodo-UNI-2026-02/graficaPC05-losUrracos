"""Estado de la partida (lógica pura): rating, denuncias, encuentros del día y los tigres (víctimas del chisme)."""
from dataclasses import dataclass
import random

from . import config, noticias
from .datos import FAMOSOS, FAMOSOS_POR_MAPA, LUGARES
from .mapas import mapa_del_dia


@dataclass
class Cita:
    """Dos famosos que se cruzan y conversan un rato en algún lugar del mapa."""
    a: str
    b: str
    lugar: str
    t0: float                  # hora del día (0..1) en que se encuentran
    duracion: float = 5.0      # segundos juntos


@dataclass
class Tigre:
    """Un chisme exagerado o inventado que la tele, el diario y la calle repitieron: le trae un problema al famoso."""
    famosos: tuple
    situacion: str
    tono: str
    titular: str
    consecuencia: str
    dia: int


@dataclass
class Emision:
    foto: object
    tono: str
    titular: str
    ganancia: float
    riesgo: float
    denuncia: bool
    portada: tuple
    reacciones: list
    tigre: Tigre | None = None


def clave(a, b):
    return tuple(sorted((a, b)))


class Partida:
    def __init__(self, semilla=None):
        self.rng = random.Random(semilla)
        self.dia = 1
        self.rating = 0.0
        self.riesgo = 0.0
        self.denuncias = 0
        self.historial = []          # Emision de cada día
        self.tigres = []             # Tigre: famosos perjudicados por tus chismes
        self.estado = "jugando"      # "victoria", "derrota_denuncias", "derrota_rating"
        # Quién sale cada día: 6 famosos al azar (no están todos en todos los mapas)
        self.elencos = {d: sorted(self.rng.sample(sorted(FAMOSOS), FAMOSOS_POR_MAPA))
                        for d in range(1, config.DIAS + 1)}

    @property
    def mapa(self):
        return mapa_del_dia(self.dia)

    @property
    def elenco(self):
        return self.elencos.get(self.dia, sorted(FAMOSOS))

    @property
    def perseguidos(self):
        """Famoso -> lo que le grita la calle (su chisme ya es un tigre)."""
        return {f: t.situacion for t in self.tigres for f in t.famosos}

    # ------------------------------------------------------------ encuentros del día
    def citas_del_dia(self):
        rng = random.Random(self.rng.random())
        citas = []
        mapa, elenco = self.mapa, sorted(self.elenco)
        usados = set()
        for franja in [(0.08, 0.2), (0.28, 0.42), (0.5, 0.62), (0.72, 0.86)]:
            t0 = rng.uniform(*franja)
            candidatos = [clave(x, y) for x in elenco for y in elenco if x < y and clave(x, y) not in usados
                          and not any(abs(c.t0 - t0) < 0.14 and ({x, y} & {c.a, c.b}) for c in citas)]
            if not candidatos:
                continue
            x, y = rng.choice(candidatos)
            usados.add(clave(x, y))
            lugar = rng.choice(mapa.noche if t0 > 0.5 else mapa.dia)
            citas.append(Cita(x, y, lugar, t0, 5.0))
        return citas

    # ------------------------------------------------------------ emitir la foto del día
    def calcular(self, foto, tono):
        """(ganancia de rating, riesgo) de emitir `foto` con el titular `tono`."""
        mult, riesgo = config.TONOS[tono]
        if foto is None or foto.tipo != "chisme" or foto.jugosidad < config.UMBRAL_ABURRIDO:
            return config.RATING_ABURRIDO, riesgo * 0.5      # inventar sobre nada también se paga
        ganancia = foto.jugosidad / 10 * mult
        if foto.robada:                                      # Peluchón y Yiyí lo pasaron primero
            ganancia *= config.MULT_ROBADA
        return round(ganancia, 1), riesgo

    def emitir(self, foto, tono, titular=None, rng=None):
        rng = rng or self.rng
        ganancia, riesgo = self.calcular(foto, tono)
        self.rating = max(0.0, self.rating + ganancia)
        self.riesgo += riesgo
        denuncia = False
        while self.riesgo >= config.RIESGO_DENUNCIA:
            self.riesgo -= config.RIESGO_DENUNCIA
            self.denuncias += 1
            denuncia = True
        foto_portada = foto if foto is not None else _foto_vacia()
        titular = titular or noticias.titular(foto_portada, tono, rng)
        tigre = None
        consecuencia = noticias.tigre(foto, tono)
        if consecuencia:
            tigre = Tigre(tuple(foto.famosos), foto.situacion, tono, titular, consecuencia, self.dia)
            self.tigres.append(tigre)
        em = Emision(foto, tono, titular, ganancia, riesgo, denuncia, noticias.portada(foto_portada, rng),
                     noticias.reacciones(ganancia, rng), tigre)
        self.historial.append(em)
        if self.denuncias >= config.MAX_DENUNCIAS:
            self.estado = "derrota_denuncias"
        elif self.dia >= config.DIAS:
            self.estado = "victoria" if self.rating >= config.META_RATING else "derrota_rating"
        return em

    def nuevo_dia(self):
        self.dia += 1


def _foto_vacia():
    from .foto import Foto
    return Foto(tipo="aburrida")


__all__ = ["Partida", "Cita", "Tigre", "Emision", "clave", "LUGARES"]
