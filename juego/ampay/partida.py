"""Estado de la partida (lógica pura): rating, denuncias, rumores, citas del día y consecuencias."""
from dataclasses import dataclass, field
import random

from . import config, noticias
from .datos import FAMOSOS, FAMOSOS_POR_MAPA, LUGARES, ROMANCE_SECRETO, Relaciones
from .mapas import mapa_del_dia


@dataclass
class Cita:
    a: str
    b: str
    lugar: str
    t0: float                  # hora del día (0..1) en que se encuentran
    real: bool                 # True: de verdad están juntos (evidencia sólida)
    duracion: float = 5.0      # segundos juntos en la puerta

    @property
    def secreta(self):
        return {self.a, self.b} == set(ROMANCE_SECRETO)


@dataclass
class Rumor:
    pareja: tuple
    dia: int
    tv: bool = True
    diario: bool = False
    contagiados: set = field(default_factory=set)
    riesgo: float = 0.0        # riesgo que aportó (se devuelve si el chisme se vuelve verdad)
    completo: bool = False
    corrillo: int = 0          # tamaño del grupo conectado de chismosos más grande (componentes conectados)

    @property
    def efectivos(self):
        """Contagiados que cuentan para la CALLE: un corrillo de 3+ vale por más gente."""
        extra = config.BONO_CORRILLO if self.corrillo >= config.TAMANO_CORRILLO else 0
        return len(self.contagiados) + extra

    @property
    def calle(self):
        return self.efectivos >= config.CONTAGIADOS_PARA_CALLE

    @property
    def repeticiones(self):
        return int(self.tv) + int(self.diario) + int(self.calle)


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


def clave(a, b):
    return tuple(sorted((a, b)))


class Partida:
    def __init__(self, semilla=None):
        self.rng = random.Random(semilla)
        self.dia = 1
        self.rating = 0.0
        self.riesgo = 0.0
        self.denuncias = 0
        self.relaciones = Relaciones()
        self.rumores = {}            # clave(pareja) -> Rumor
        self.ampayados = {}          # famoso -> veces que salió en la tele
        self.historial = []          # Emision de cada día
        self.estado = "jugando"      # "victoria", "derrota_denuncias", "derrota_rating"
        self.mensajes = []           # avisos para mostrar en pantalla
        self.robados = set()         # parejas que el programa rival ya sacó hoy (su foto rinde menos)
        # Quién sale cada día: el romance secreto siempre, el resto al azar (no están todos en todos los mapas)
        self.elencos, self.especiales = {}, {}
        otros = sorted(set(FAMOSOS) - set(ROMANCE_SECRETO))
        for d in range(1, config.DIAS + 1):
            hoy = self.rng.sample(otros, FAMOSOS_POR_MAPA - len(ROMANCE_SECRETO))
            self.elencos[d] = sorted(hoy + list(ROMANCE_SECRETO))
            esp = list(mapa_del_dia(d).especiales)
            self.rng.shuffle(esp)
            self.especiales[d] = esp[:2] + (["rulitos"] if self.rng.random() < 0.5 else [])

    @property
    def mapa(self):
        return mapa_del_dia(self.dia)

    @property
    def elenco(self):
        return self.elencos.get(self.dia, sorted(FAMOSOS))

    # ------------------------------------------------------------ consecuencias en el mundo
    @property
    def guardias(self):
        return {f for f, n in self.ampayados.items() if n >= 1}

    @property
    def disfrazados(self):
        return {f for f, n in self.ampayados.items() if n >= 2}

    # ------------------------------------------------------------ citas del día
    def citas_del_dia(self):
        rng = random.Random(self.rng.random())
        citas = []
        ocupados = set()
        mapa, elenco = self.mapa, set(self.elenco)
        lugares_dia = sorted(set(mapa.dia))
        lugares_noche = sorted(set(mapa.noche))
        a, b = ROMANCE_SECRETO          # se ven todas las noches, sean o no pareja oficial
        lugar = mapa.romanticos[0] if self.dia % 2 == 1 else rng.choice(mapa.romanticos)
        citas.append(Cita(a, b, lugar, rng.uniform(0.58, 0.72), True, 6.0))
        ocupados |= {a, b}
        # una pareja oficial sale (foto real pero aburrida)
        oficiales = sorted({clave(x, y) for x, y in self.relaciones.pareja.items()
                            if y and x in elenco and y in elenco and not ({x, y} & ocupados)})
        if oficiales:
            x, y = rng.choice(oficiales)
            citas.append(Cita(x, y, rng.choice(lugares_dia), rng.uniform(0.2, 0.5), True, 5.0))
            ocupados |= {x, y}
        # coincidencias: se cruzan y se saludan (evidencia floja, pero la foto puede picar)
        # Cualquiera puede cruzarse con cualquiera, salvo con su pareja y si ya tiene otra cita a esa hora.
        usados = {clave(c.a, c.b) for c in citas}
        franjas = [(0.1, 0.24), (0.3, 0.45), (0.5, 0.62), (0.76, 0.9)]
        for franja in franjas:
            t0 = rng.uniform(*franja)
            candidatos = [clave(x, y) for x in sorted(elenco) for y in sorted(elenco) if x < y
                          and not self.relaciones.son_pareja(x, y) and clave(x, y) not in usados
                          and not any(abs(c.t0 - t0) < 0.14 and ({x, y} & {c.a, c.b}) for c in citas)]
            if not candidatos:
                continue
            x, y = rng.choice(candidatos)
            usados.add(clave(x, y))
            lugar = rng.choice(lugares_noche if t0 > 0.5 else lugares_dia)
            citas.append(Cita(x, y, lugar, t0, False, 4.5))
        return sorted(citas, key=lambda c: c.t0)

    def prediccion(self, citas):
        """Lugar de la cita secreta del día (lo que 've' la Beba Sideral)."""
        return next((c.lugar for c in citas if c.secreta), None)

    # ------------------------------------------------------------ emitir la foto del día
    def calcular(self, foto, tono):
        """(ganancia de rating, riesgo) de emitir `foto` con el titular `tono`."""
        mult, r_solida, r_floja = config.TONOS[tono]
        if foto is None or foto.tipo in ("aburrida", "arruinada") or foto.jugosidad < config.UMBRAL_ABURRIDO:
            riesgo = r_floja * 0.4 if tono == "bomba" else 0
            ganancia = config.RATING_ABURRIDO if tono != "bomba" else config.RATING_ABURRIDO + 1
            return ganancia, riesgo
        ganancia = foto.jugosidad / 10 * mult
        if foto.similitud >= config.SIMILITUD_REPETIDA:        # Sem03: "¡eso ya lo pasaron ayer!"
            ganancia *= config.MULT_REPETIDA
        if foto.retocada and foto.noche > 0.5:                # Sem01: ecualizada, de noche se ve mejor
            ganancia *= config.MULT_RETOQUE_NOCHE
        if getattr(foto, "robada", False):                    # el programa rival lo pasó primero
            ganancia *= config.MULT_ROBADA
        riesgo = r_solida if foto.evidencia == "solida" else r_floja
        if tono == "bomba" and "senito" in foto.famosos:      # la Señito es intocable: riesgo doble
            riesgo *= 2
        if foto.tipo == "beba":
            riesgo = 0
        return round(ganancia, 1), riesgo

    def emitir(self, foto, tono, rng=None):
        rng = rng or self.rng
        ganancia, riesgo = self.calcular(foto, tono)
        self.rating = max(0.0, self.rating + ganancia)
        self.riesgo += riesgo
        denuncia = False
        while self.riesgo >= config.RIESGO_DENUNCIA:
            self.riesgo -= config.RIESGO_DENUNCIA
            self.denuncias += 1
            denuncia = True
        if foto is not None and foto.tipo == "pareja" and foto.escandalo != "oficial":
            k = clave(*foto.pareja)
            rumor = self.rumores.get(k)
            if rumor is None or rumor.completo:
                rumor = Rumor(k, self.dia)
                self.rumores[k] = rumor
                if "lopera" in foto.famosos:                   # lo transmitió en vivo: ya hay gente que lo sabe
                    rumor.contagiados |= {"en_vivo_1", "en_vivo_2"}
            rumor.riesgo += riesgo
        if foto is not None:
            for f in foto.famosos:
                self.ampayados[f] = self.ampayados.get(f, 0) + 1
        foto_portada = foto if foto is not None else _foto_vacia()
        em = Emision(foto, tono, noticias.titular(foto_portada, tono, rng), ganancia, riesgo, denuncia,
                     noticias.portada(foto_portada, rng), noticias.reacciones(ganancia, rng))
        self.historial.append(em)
        if self.denuncias >= config.MAX_DENUNCIAS:
            self.estado = "derrota_denuncias"
        elif self.dia >= config.DIAS:
            self.estado = "victoria" if self.rating >= config.META_RATING else "derrota_rating"
        return em

    def nuevo_dia(self):
        """Pasa al día siguiente: los chismes de ayer salen en el diario (2.ª repetición)."""
        self.dia += 1
        self.robados = set()
        for r in self.rumores.values():
            if not r.completo:
                r.diario = True

    # ------------------------------------------------------------ el chisme se vuelve verdad
    def rumores_activos(self):
        return [r for r in self.rumores.values() if not r.completo and r.dia < self.dia]

    def contagiar(self, rumor, persona_id):
        """Una persona de la calle repite el chisme. Devuelve un mensaje si se completó."""
        if rumor.completo:
            return None
        rumor.contagiados.add(persona_id)
        return self.revisar(rumor)

    def revisar(self, rumor):
        """Completa el rumor si ya lo repitieron TV, diario y calle. Devuelve el mensaje o None."""
        if not rumor.completo and rumor.tv and rumor.diario and rumor.calle:
            return self.completar(rumor)
        return None

    def completar(self, rumor):
        rumor.completo = True
        a, b = rumor.pareja
        ya_eran = self.relaciones.son_pareja(a, b)
        ex = self.relaciones.juntar(a, b)
        self.riesgo = max(0.0, self.riesgo - rumor.riesgo)
        self.rating += config.BONO_PROFECIA
        na, nb = FAMOSOS[a].nombre, FAMOSOS[b].nombre
        if ya_eran:
            msg = f"¡{na} y {nb} lo hacen oficial!"
        else:
            msg = f"¡Ahora {na} y {nb} SÍ están juntos!"
        if ex:
            msg += " " + ", ".join(FAMOSOS[e].nombre for e in ex) + (" quedó soltero/a." if len(ex) == 1 else " quedaron solteros.")
        self.mensajes.append(msg)
        return msg


def _foto_vacia():
    from .foto import Foto
    return Foto(tipo="aburrida")


__all__ = ["Partida", "Cita", "Rumor", "Emision", "clave", "LUGARES"]
