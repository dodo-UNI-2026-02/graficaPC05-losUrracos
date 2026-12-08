"""Simulación del barrio durante un día (lógica pura, sin pygame).

Famosos con agenda y citas, gente del barrio que se pasa los chismes, la combi, el emolientero,
Firulais, los guardaespaldas y la Beba Sideral.
"""
import math
import random

from . import config
from .datos import (FAMOSOS, LUGARES, PIELES, FRASES_BEBA, FRASES_CHISME, FRASES_COMBI, FRASES_EMOLIENTE,
                    ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO)
from .partida import clave

X_MIN, X_MAX = 8, config.ANCHO - 8
Y_MIN, Y_MAX = 118, 294
TELE_PLAZA = (365, 250)        # la tele de la plaza: quien pasa cerca se entera del chisme
COLORES_POLO = [ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO, (240, 240, 240), (120, 120, 130), (90, 160, 90),
                (200, 80, 40)]


class Persona:
    def __init__(self, id, tipo, x, y, vel=30.0, rng=None):
        self.id, self.tipo = id, tipo
        self.x, self.y = float(x), float(y)
        self.vel = vel
        self.mira = (0.0, 1.0)
        self.visible = True
        self.disfrazado = False
        self.cita_con = None
        self.bloqueando = False
        self.estado = "esperar"
        self.timer = (rng or random).uniform(0.2, 1.5)
        self.objetivo = None
        self.lugar = None
        self.burbuja = None            # (texto, segundos restantes)
        self.paso = 0.0                # fase de la animación al caminar
        self.moviendo = False
        self.datos = {}                # colores y cosas propias de cada tipo

    def decir(self, texto, seg=2.0):
        self.burbuja = [texto, seg]

    def ir_a(self, x, y):
        self.objetivo = (max(X_MIN, min(X_MAX, x)), max(Y_MIN, min(Y_MAX, y)))

    def avanzar(self, dt):
        """Camina hacia el objetivo. Devuelve True al llegar."""
        self.moviendo = False
        if self.objetivo is None:
            return True
        dx, dy = self.objetivo[0] - self.x, self.objetivo[1] - self.y
        d = math.hypot(dx, dy)
        if d < 1.5:
            self.x, self.y = self.objetivo
            self.objetivo = None
            return True
        paso = min(d, self.vel * dt)
        self.x += dx / d * paso
        self.y += dy / d * paso
        self.mira = (dx / d, dy / d)
        self.moviendo = True
        self.paso += dt * self.vel / 6
        return False

    def mirar_a(self, otro):
        dx, dy = otro.x - self.x, otro.y - self.y
        d = math.hypot(dx, dy) or 1
        self.mira = (dx / d, dy / d)


def punto_en(lugar_id, rng, dispersion=10):
    lugar = LUGARES[lugar_id]
    px, py = lugar.puerta
    if lugar.interior:
        return px + rng.uniform(-dispersion, dispersion), py + rng.uniform(0, 6)
    r = lugar.radio * 0.7
    return px + rng.uniform(-r, r), py + rng.uniform(-r / 2, r / 2)


class Mundo:
    def __init__(self, partida, semilla=None):
        self.partida = partida
        self.rng = random.Random(semilla)
        self.tiempo = 0.0
        self.entidades = []
        self.eventos = []              # (tipo, texto) para que la escena los muestre
        self.citas = partida.citas_del_dia()
        self.citas_estado = {id(c): "pendiente" for c in self.citas}
        self.prediccion = None         # (lugar, texto) cuando la Beba habla
        self.beba_hablo = False
        self.foco = {}                 # famoso -> segundos que el visor lleva encima
        self._crear_gente()
        self.combi = None
        self.combi_timer = self.rng.uniform(5, 9)
        self.emoliente_timer = 4.0
        self.corrillo_timer = 0.0
        self.enlaces = []

    # ------------------------------------------------------------ creación
    def _crear_gente(self):
        rng = self.rng
        self.famosos = {}
        for f in FAMOSOS.values():
            p = Persona(f.id, "famoso", *punto_en(rng.choice(f.lugares_dia), rng, 30), vel=38, rng=rng)
            p.datos["famoso"] = f
            p.disfrazado = f.id in self.partida.disfrazados
            self.famosos[f.id] = p
            self.entidades.append(p)
        self.guardias = {}
        for fid in sorted(self.partida.guardias):
            f = self.famosos[fid]
            g = Persona(f"guardia_{fid}", "guardia", f.x - 12, f.y + 2, vel=48, rng=rng)
            g.datos["de"] = fid
            g.datos["enfriamiento"] = 0.0
            self.guardias[fid] = g
            self.entidades.append(g)
        self.extras = []
        for i in range(16):
            x, y = rng.uniform(20, 620), rng.uniform(Y_MIN + 4, Y_MAX - 4)
            p = Persona(f"extra_{i}", "extra", x, y, vel=rng.uniform(22, 32), rng=rng)
            p.datos.update(piel=rng.choice(PIELES), pelo=rng.choice([(20, 20, 20), (60, 40, 30), (110, 70, 30)]),
                           polo=rng.choice(COLORES_POLO), pantalon=rng.choice([(30, 30, 60), (40, 40, 40), (60, 40, 30)]),
                           chismosa=(i == 0), largo=rng.random() < 0.45)
            if i == 0:
                p.datos.update(piel=PIELES[1], pelo=(200, 200, 210), polo=(160, 60, 160), largo=True)
                p.vel = 26
            p.chismes = set()
            self.extras.append(p)
            self.entidades.append(p)
        self.emolientero = Persona("emolientero", "emolientero", 196, 214, vel=0, rng=rng)
        self.entidades.append(self.emolientero)
        self.perro = Persona("firulais", "perro", 420, 200, vel=55, rng=rng)
        self.entidades.append(self.perro)
        self.beba = Persona("beba", "beba", -20, 192, vel=26, rng=rng)
        self.beba.visible = False
        self.beba.datos["aparece"] = self.rng.uniform(0.12, 0.4)
        self.beba.estado = "esperando"
        self.entidades.append(self.beba)

    # ------------------------------------------------------------ consultas
    @property
    def hora(self):
        return min(1.0, self.tiempo / config.DURACION_DIA)

    @property
    def terminado(self):
        return self.tiempo >= config.DURACION_DIA

    def obstaculos(self):
        return [self.combi["rect"]] if self.combi else []

    def citas_de(self, fid):
        return [c for c in self.citas if fid in (c.a, c.b) and self.citas_estado[id(c)] != "hecha"]

    # ------------------------------------------------------------ actualización
    def actualizar(self, dt, visor=None):
        self.tiempo += dt
        for p in self.entidades:
            if p.burbuja:
                p.burbuja[1] -= dt
                if p.burbuja[1] <= 0:
                    p.burbuja = None
        for f in self.famosos.values():
            self._famoso(f, dt)
        self._citas(dt)
        for g in self.guardias.values():
            self._guardia(g, dt, visor)
        for e in self.extras:
            self._extra(e, dt)
        self._perro(dt)
        self._beba(dt)
        self._combi(dt)
        self._emoliente(dt)
        self._contagio(dt)
        self._corrillos(dt)

    # ---- famosos
    def _famoso(self, f, dt):
        if f.estado.startswith("cita"):
            return                                    # lo maneja _citas
        if f.estado == "dentro":
            f.timer -= dt
            if f.timer <= 0:
                f.visible = True
                f.y = LUGARES[f.lugar].puerta[1] + 2
                f.estado = "esperar"
                f.timer = self.rng.uniform(0.5, 1.5)
            return
        if f.estado == "esperar":
            f.timer -= dt
            if f.timer <= 0:
                fam = f.datos["famoso"]
                opciones = fam.lugares_noche if self.hora >= config.INICIO_NOCHE else fam.lugares_dia
                f.lugar = self.rng.choice(opciones)
                f.ir_a(*punto_en(f.lugar, self.rng))
                f.estado = "caminar"
            return
        if f.estado == "caminar" and f.avanzar(dt):
            lugar = LUGARES[f.lugar]
            if lugar.interior and self.rng.random() < 0.45:
                f.estado, f.visible, f.timer = "dentro", False, self.rng.uniform(3, 6)
            else:
                f.estado, f.timer = "esperar", self.rng.uniform(2, 5)

    def _citas(self, dt):
        for c in self.citas:
            k = id(c)
            est = self.citas_estado[k]
            a, b = self.famosos[c.a], self.famosos[c.b]
            if est == "pendiente" and self.hora >= c.t0 - 0.09:
                if a.estado.startswith("cita") or b.estado.startswith("cita"):
                    if self.hora > c.t0 + 0.12:          # siguen ocupados en otra cita: esta se pierde
                        self.citas_estado[k] = "hecha"
                    continue
                lx, ly = LUGARES[c.lugar].puerta
                for p, dx in ((a, -7), (b, 7)):
                    p.estado, p.visible, p.lugar = "cita_ir", True, c.lugar
                    p.ir_a(lx + dx, ly + 4)
                self.citas_estado[k] = "yendo"
                c._espera = 0.0
            elif est == "yendo":
                llego_a, llego_b = a.avanzar(dt), b.avanzar(dt)
                c._espera += dt
                if llego_a and llego_b:
                    a.mirar_a(b)
                    b.mirar_a(a)
                    if c.real:
                        a.cita_con, b.cita_con = b.id, a.id
                    else:
                        a.decir("¡Hola, causa!" if self.rng.random() < .5 else "¡Qué tal!", 1.5)
                    a.estado = b.estado = "cita_juntos"
                    c._resta = c.duracion
                    self.citas_estado[k] = "juntos"
                elif c._espera > 14:
                    self._soltar(a, b, k)
            elif est == "juntos":
                c._resta -= dt
                if c.real and self.rng.random() < dt * 0.6:
                    self.eventos.append(("corazon", (a.x + b.x) / 2, min(a.y, b.y) - 26))
                if c._resta <= 0:
                    if c.real and LUGARES[c.lugar].interior:
                        for p in (a, b):
                            p.estado, p.visible, p.timer = "dentro", False, self.rng.uniform(5, 8)
                        a.cita_con = b.cita_con = None
                        self.citas_estado[k] = "hecha"
                    else:
                        self._soltar(a, b, k)

    def _soltar(self, a, b, k):
        for p in (a, b):
            p.cita_con = None
            p.estado, p.timer = "esperar", self.rng.uniform(0.2, 1.0)
            p.visible = True
        self.citas_estado[k] = "hecha"

    # ---- guardaespaldas: siguen al famoso y tapan el lente si lo apuntas mucho rato
    def _guardia(self, g, dt, visor):
        f = self.famosos[g.datos["de"]]
        g.visible = f.visible
        if not f.visible:
            g.x, g.y = f.x - 12, f.y
            return
        g.datos["enfriamiento"] = max(0.0, g.datos["enfriamiento"] - dt)
        apuntado = visor is not None and _contiene(visor, f.x, f.y - 12)
        self.foco[f.id] = self.foco.get(f.id, 0.0) + dt if apuntado else 0.0
        if g.bloqueando:
            g.timer -= dt
            g.ir_a(f.x, f.y + 10)
            g.avanzar(dt)
            g.mira = (0.0, 1.0)
            if g.timer <= 0:
                g.bloqueando = False
                g.datos["enfriamiento"] = 3.0
            return
        if self.foco[f.id] > 1.1 and g.datos["enfriamiento"] <= 0:
            g.bloqueando, g.timer = True, 2.4
            g.decir("¡SIN FOTOS!", 2.0)
            self.eventos.append(("sin_fotos", f.id))
            return
        lado = -12 if f.mira[0] >= 0 else 12
        g.ir_a(f.x + lado, f.y + 2)
        g.avanzar(dt)

    # ---- gente del barrio
    def _extra(self, e, dt):
        if e.estado == "esperar":
            e.timer -= dt
            if e.timer <= 0:
                r = self.rng.random()
                if r < 0.35:
                    e.ir_a(TELE_PLAZA[0] + self.rng.uniform(-40, 30), TELE_PLAZA[1] + self.rng.uniform(-8, 30))
                elif r < 0.55:
                    e.ir_a(*punto_en("quiosco", self.rng, 24))
                else:
                    e.ir_a(self.rng.uniform(20, 620), self.rng.uniform(Y_MIN + 6, Y_MAX - 4))
                e.estado = "caminar"
        elif e.avanzar(dt):
            e.estado, e.timer = "esperar", self.rng.uniform(1, 4)
            if TELE_PLAZA and math.dist((e.x, e.y), TELE_PLAZA) < 45:
                e.mira = (0.3, -0.95)

    def _perro(self, dt):
        p = self.perro
        if p.estado == "esperar":
            p.timer -= dt
            if p.timer <= 0:
                objetivo = self.rng.choice(list(self.famosos.values()) + self.extras)
                if objetivo.visible and self.rng.random() < 0.5:
                    p.ir_a(objetivo.x + self.rng.uniform(-10, 10), objetivo.y + 6)
                else:
                    p.ir_a(self.rng.uniform(20, 620), self.rng.uniform(Y_MIN + 10, Y_MAX - 4))
                p.estado = "caminar"
        elif p.avanzar(dt):
            p.estado, p.timer = "esperar", self.rng.uniform(1, 3)
            if self.rng.random() < 0.3:
                p.decir("¡Guau!", 1.0)

    # ---- la Beba Sideral: cruza el barrio una vez al día; si le tomas foto, revela un secreto
    def _beba(self, dt):
        b = self.beba
        if b.estado == "esperando" and self.hora >= b.datos["aparece"]:
            b.estado, b.visible = "caminar", True
            b.x, b.y = -10, 192
            b.ir_a(config.ANCHO + 20, 186)
            b.decir("¡Sideraaal!", 2.5)
            self.eventos.append(("beba", None))
        elif b.estado == "caminar":
            b.objetivo = (config.ANCHO + 20, 186)
            dx = config.ANCHO + 20 - b.x
            b.x += min(dx, b.vel * dt)
            b.y = 189 + 3 * math.sin(self.tiempo * 3)
            b.mira = (1.0, 0.0)
            b.moviendo = True
            b.paso += dt * 4
            if self.rng.random() < dt * 0.25:
                b.decir(self.rng.choice(["¡Los astros!", "¡Sideral!", "Mercurio retrógrado...", "¡Brilla, brilla!"]), 2)
            if b.x >= config.ANCHO + 10:
                b.estado, b.visible = "fuera", False

    def revelar_prediccion(self):
        """Se llama cuando el jugador fotografía a la Beba."""
        if self.beba_hablo:
            return None
        self.beba_hablo = True
        lugar = self.partida.prediccion(self.citas)
        if lugar is None:
            return None
        texto = self.rng.choice(FRASES_BEBA).format(lugar=LUGARES[lugar].nombre.upper())
        self.prediccion = (lugar, texto)
        self.beba.decir(texto, 4)
        self.eventos.append(("prediccion", texto))
        return texto

    # ---- la combi: cruza la pista y arruina las fotos
    def _combi(self, dt):
        if self.combi is None:
            self.combi_timer -= dt
            if self.combi_timer <= 0:
                derecha = self.rng.random() < 0.5
                y = 146 if derecha else 172
                x = -70 if derecha else config.ANCHO + 4
                self.combi = dict(x=x, y=y, dir=1 if derecha else -1, rect=(x, y, 66, 26),
                                  frase=self.rng.choice(FRASES_COMBI))
                self.eventos.append(("combi", self.combi["frase"]))
            return
        c = self.combi
        c["x"] += c["dir"] * 150 * dt
        c["rect"] = (c["x"], c["y"], 66, 26)
        if c["x"] < -90 or c["x"] > config.ANCHO + 30:
            self.combi = None
            self.combi_timer = self.rng.uniform(7, 13)

    def _emoliente(self, dt):
        self.emoliente_timer -= dt
        if self.emoliente_timer <= 0:
            self.emolientero.decir(self.rng.choice(FRASES_EMOLIENTE), 2.5)
            self.emoliente_timer = self.rng.uniform(7, 12)

    # ---- chismes: tele de la plaza y quiosco -> gente -> gente
    def _contagio(self, dt):
        rumores = self.partida.rumores_activos()
        if not rumores:
            return
        qx, qy = LUGARES["quiosco"].puerta
        for r in rumores:
            k = r.pareja
            for e in self.extras:
                if k in e.chismes:
                    continue
                fuente = math.dist((e.x, e.y), TELE_PLAZA) < 42 or (r.diario and math.dist((e.x, e.y), (qx, qy)) < 32)
                if not fuente:
                    for o in self.extras:
                        if o is not e and k in o.chismes:
                            radio = config.RADIO_CONTAGIO_CHISMOSA if o.datos["chismosa"] else config.RADIO_CONTAGIO
                            if math.dist((e.x, e.y), (o.x, o.y)) < radio:
                                fuente = True
                                break
                if fuente and self.rng.random() < config.PROB_CONTAGIO * dt * 4:
                    e.chismes.add(k)
                    e.decir(self.rng.choice(FRASES_CHISME), 1.8)
                    msg = self.partida.contagiar(r, e.id)
                    if msg:
                        self.eventos.append(("verdad", msg))
                        break

    # ---- corrillos: componentes conectados de chismosos (union-find, como en la clase de segmentación)
    def _corrillos(self, dt):
        self.corrillo_timer -= dt
        if self.corrillo_timer > 0:
            return
        self.corrillo_timer = 0.4
        self.enlaces = []
        for r in self.partida.rumores_activos():
            nodos = [e for e in self.extras if r.pareja in e.chismes and e.visible]
            grupos, enlaces = componentes_conectados(nodos, config.RADIO_CORRILLO)
            self.enlaces += enlaces
            mayor = max((len(g) for g in grupos), default=0)
            if mayor >= config.TAMANO_CORRILLO and r.corrillo < config.TAMANO_CORRILLO:
                g = max(grupos, key=len)
                cx = sum(e.x for e in g) / len(g)
                cy = min(e.y for e in g)
                self.eventos.append(("corrillo", cx, cy - 30, mayor))
            r.corrillo = max(r.corrillo, mayor)
            msg = self.partida.revisar(r)
            if msg:
                self.eventos.append(("verdad", msg))

    def progreso_rumores(self):
        return [(r, r.efectivos) for r in self.partida.rumores_activos()]


class UnionFind:
    """Conjuntos disjuntos con compresión de caminos y unión por tamaño."""

    def __init__(self, n):
        self.padre = list(range(n))
        self.tam = [1] * n

    def raiz(self, i):
        while self.padre[i] != i:
            self.padre[i] = self.padre[self.padre[i]]
            i = self.padre[i]
        return i

    def unir(self, a, b):
        ra, rb = self.raiz(a), self.raiz(b)
        if ra == rb:
            return False
        if self.tam[ra] < self.tam[rb]:
            ra, rb = rb, ra
        self.padre[rb] = ra
        self.tam[ra] += self.tam[rb]
        return True


def componentes_conectados(nodos, radio):
    """Agrupa a las personas que están a menos de `radio` entre sí (directa o indirectamente).
    Devuelve (lista de grupos, lista de enlaces ((x1, y1), (x2, y2)) para dibujar la red del chisme)."""
    uf = UnionFind(len(nodos))
    enlaces = []
    for i in range(len(nodos)):
        for j in range(i + 1, len(nodos)):
            a, b = nodos[i], nodos[j]
            if math.dist((a.x, a.y), (b.x, b.y)) < radio:
                uf.unir(i, j)
                enlaces.append(((a.x, a.y), (b.x, b.y)))
    grupos = {}
    for i, n in enumerate(nodos):
        grupos.setdefault(uf.raiz(i), []).append(n)
    return list(grupos.values()), enlaces


def _contiene(rect, x, y):
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


__all__ = ["Mundo", "Persona", "clave"]
