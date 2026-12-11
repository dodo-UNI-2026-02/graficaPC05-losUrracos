"""Simulación de un día en el mapa de ese día (lógica pura, sin pygame).

Famosos que pasean, se cruzan, compran en los carritos y se acercan a los grupitos (chicas y musculosos);
Firulais, el vehículo que cruza, el programa rival (Peluchón y Yiyí) y la gente que persigue a los famosos
cuyo chisme ya es un tigre.
"""
import math
import random

from . import config
from .datos import (FAMOSOS, ESPECIALES, LUGARES, PIELES, FRASES_COMBI, FRASES_CARRITO, GRITOS_TIGRE,
                    FRASES_VICTIMA, ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO)
from .partida import clave

X_MIN, X_MAX = 8, config.ANCHO - 8
Y_MIN, Y_MAX = 118, 294
VEHICULOS = {   # tamaño del rectángulo que tapa la foto, velocidad, nombre y frases
    "combi": (66, 26, 150, "combi", FRASES_COMBI),
    "combi_navidad": (66, 26, 140, "combi", ["¡Feliz Navidad, al fondo hay sitio!", "¡Jo, jo, baja!",
                                             "¡Todo Gamarra, todo Gamarra!"]),
    "cuatrimoto": (40, 22, 170, "cuatrimoto", ["¡Abran paso, salvavidas!", "¡Cuidado con la ola!", "¡Brrrum!"]),
}
RUBIO_GRUPO = (240, 210, 90)
COLORES_POLO = [ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO, (240, 240, 240), (120, 120, 130), (90, 160, 90),
                (200, 80, 40)]


class Persona:
    def __init__(self, id, tipo, x, y, vel=30.0, rng=None):
        self.id, self.tipo = id, tipo
        self.x, self.y = float(x), float(y)
        self.vel = vel
        self.mira = (0.0, 1.0)
        self.visible = True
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


# Dónde se paran los grupitos (chicas / musculosos): espacios abiertos de los tres mapas
PUNTOS_GRUPO = [(200, 236), (440, 232), (300, 150), (150, 140), (500, 140), (420, 276), (200, 278)]


class Mundo:
    def __init__(self, partida, semilla=None):
        self.partida = partida
        self.rng = random.Random(semilla)
        self.tiempo = 0.0
        self.entidades = []
        self.eventos = []              # (tipo, ...) para que la escena los muestre
        self.mapa = partida.mapa
        self.citas = partida.citas_del_dia()
        self.citas_estado = {id(c): "pendiente" for c in self.citas}
        self.grabando = None           # famoso que Peluchón y Yiyí están grabando ahora
        self._crear_gente()
        self.combi = None
        self.combi_timer = self.rng.uniform(5, 9)

    # ------------------------------------------------------------ creación
    def _crear_gente(self):
        rng = self.rng
        mapa = self.mapa
        perseguidos = self.partida.perseguidos
        self.famosos = {}
        for fid in self.partida.elenco:
            f = FAMOSOS[fid]
            p = Persona(f.id, "famoso", *punto_en(rng.choice(mapa.dia), rng, 30), vel=f.vel, rng=rng)
            p.datos["famoso"] = f
            p.datos["charla"] = rng.uniform(6, 20)
            p.datos["tigre"] = perseguidos.get(fid)        # su chisme ya es un tigre: la calle lo persigue
            self.famosos[f.id] = p
            self.entidades.append(p)
        self.extras = []
        for i in range(10):
            x, y = rng.uniform(20, 620), rng.uniform(Y_MIN + 4, Y_MAX - 4)
            p = Persona(f"extra_{i}", "extra", x, y, vel=rng.uniform(22, 32), rng=rng)
            p.datos.update(piel=rng.choice(PIELES), pelo=rng.choice([(20, 20, 20), (60, 40, 30), (110, 70, 30)]),
                           polo=rng.choice(COLORES_POLO), pantalon=rng.choice([(30, 30, 60), (40, 40, 40), (60, 40, 30)]),
                           largo=rng.random() < 0.45)
            self.extras.append(p)
            self.entidades.append(p)
        # grupitos: tres chicas y tres musculosos que se paran juntos y cambian de sitio de vez en cuando
        self.grupos = {}
        puntos = rng.sample(PUNTOS_GRUPO, 2)
        playa = mapa.id == "playa"
        for (tipo, n), (cx, cy) in zip((("chica", 3), ("musculoso", 3)), puntos):
            miembros = []
            separacion = 11
            if config.ARTE == "packs":
                if tipo == "musculoso":
                    separacion = 22
                elif playa:
                    separacion = 20
            for k in range(n):
                p = Persona(f"{tipo}_{k}", tipo, cx + (k - 1) * separacion, cy + rng.uniform(-3, 3), vel=24, rng=rng)
                p.datos.update(piel=rng.choice(PIELES), playa=playa, k=k,
                               pelo=rng.choice([(20, 20, 20), (110, 60, 30), RUBIO_GRUPO]),
                               ropa=rng.choice([ROSA, CIAN, AMARILLO, VERDE, NARANJA, MORADO]))
                miembros.append(p)
                self.entidades.append(p)
            self.grupos[tipo] = dict(centro=(cx, cy), miembros=miembros, timer=rng.uniform(12, 18), separacion=separacion)
        self.carritos = []
        for i, (tipo, x0, x1, y) in enumerate(mapa.carritos):
            c = Persona(f"carrito_{tipo}", "carrito", rng.uniform(x0, x1), y, vel=9, rng=rng)
            c.datos.update(tipo=tipo, x0=x0, x1=x1, grito=3.0 + i * 4)
            self.carritos.append(c)
            self.entidades.append(c)
        self.perro = Persona("firulais", "perro", 420, 200, vel=55, rng=rng)
        self.entidades.append(self.perro)
        # el programa rival: siempre anda por ahí buscando a quién grabar
        self.especiales = {}
        x, y = rng.uniform(100, 540), rng.uniform(Y_MIN + 10, Y_MAX - 10)
        for fid, dx in (("peluchon", 0), ("yiyi", 10)):
            e = Persona(fid, "especial", x + dx, y, vel=ESPECIALES[fid].vel, rng=rng)
            e.datos["famoso"] = ESPECIALES[fid]
            self.especiales[fid] = e
            self.entidades.append(e)
        self.especiales["peluchon"].datos.update(objetivo=None, grabar=0.0, pausa=rng.uniform(3, 6))

    # ------------------------------------------------------------ consultas
    @property
    def hora(self):
        return min(1.0, self.tiempo / config.DURACION_DIA)

    @property
    def terminado(self):
        return self.tiempo >= config.DURACION_DIA

    def obstaculos(self):
        return [self.combi["rect"] + (VEHICULOS[self.combi["tipo"]][3],)] if self.combi else []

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
        for e in self.extras:
            self._extra(e, dt)
        for tipo, g in self.grupos.items():
            self._grupo(g, dt)
        self._perro(dt)
        self._combi(dt)
        for c in self.carritos:
            self._carrito(c, dt)
        self._rivales(self.especiales["peluchon"], self.especiales["yiyi"], dt)

    # ---- famosos: pasean, compran en un carrito o se acercan al grupito que les gusta
    def _destino(self, f):
        fam = f.datos["famoso"]
        r = self.rng.random()
        if r < 0.22 and self.carritos:                                  # antojo: algo del carrito
            c = self.rng.choice(self.carritos)
            return c.x + self.rng.choice((-14, 14)), c.y + self.rng.uniform(2, 6)
        if r < 0.42:                                                    # ¡ahí están las chicas / los musculosos!
            g = self.grupos["musculoso" if fam.mujer else "chica"]
            cx, cy = g["centro"]
            return cx + self.rng.choice((-26, 26)), cy + self.rng.uniform(-3, 3)
        opciones = self.mapa.noche if self.hora >= config.INICIO_NOCHE else self.mapa.dia
        f.lugar = self.rng.choice(opciones)
        return punto_en(f.lugar, self.rng)

    def _famoso(self, f, dt):
        if f.estado.startswith("cita"):
            return                                    # lo maneja _citas
        fam = f.datos["famoso"]
        f.datos["charla"] -= dt
        if f.visible and f.datos["charla"] <= 0:
            if f.datos["tigre"]:
                f.decir(self.rng.choice(FRASES_VICTIMA), 2.2)
            elif fam.frases:
                f.decir(self.rng.choice(fam.frases), 2.2)
            f.datos["charla"] = self.rng.uniform(10, 18)
        if f.datos["tigre"]:
            self._perseguir(f, dt)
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
                f.lugar = None
                f.ir_a(*self._destino(f))
                f.estado = "caminar"
            return
        if f.estado == "caminar" and f.avanzar(dt):
            lugar = LUGARES.get(f.lugar) if f.lugar else None
            if lugar is not None and lugar.interior and self.rng.random() < 0.3:
                f.estado, f.visible, f.timer = "dentro", False, self.rng.uniform(3, 5)
            else:
                f.estado, f.timer = "esperar", self.rng.uniform(2.5, 5)

    def _perseguir(self, f, dt):
        """El tigre: la gente que pasa cerca del famoso perjudicado le grita su chisme."""
        if not f.visible:
            return
        for e in self.extras:
            if math.dist((e.x, e.y), (f.x, f.y)) < 46 and not e.burbuja and self.rng.random() < dt * 0.5:
                e.mirar_a(f)
                e.decir(self.rng.choice(GRITOS_TIGRE[f.datos["tigre"]]), 1.8)

    def _citas(self, dt):
        for c in self.citas:
            k = id(c)
            est = self.citas_estado[k]
            a, b = self.famosos[c.a], self.famosos[c.b]
            if est == "pendiente" and self.hora >= c.t0 - 0.09:
                if a.estado.startswith("cita") or b.estado.startswith("cita"):
                    if self.hora > c.t0 + 0.12:
                        self.citas_estado[k] = "hecha"
                    continue
                lx, ly = LUGARES[c.lugar].puerta
                for p, dx in ((a, -7), (b, 7)):
                    p.estado, p.visible, p.lugar = "cita_ir", True, c.lugar
                    p.ir_a(lx + dx, ly + 4)
                self.citas_estado[k] = "yendo"
                c._espera = 0.0
            elif est == "yendo":
                llego_a, llego_b = a.avanzar(dt * 1.5), b.avanzar(dt * 1.5)
                c._espera += dt
                if llego_a and llego_b:
                    a.mirar_a(b)
                    b.mirar_a(a)
                    a.decir("¡Hola, causa!" if self.rng.random() < .5 else "¡Qué tal!", 1.5)
                    a.estado = b.estado = "cita_juntos"
                    c._resta = c.duracion
                    self.citas_estado[k] = "juntos"
                elif c._espera > 14:
                    self._soltar(a, b, k)
            elif est == "juntos":
                c._resta -= dt
                if c._resta <= 0:
                    self._soltar(a, b, k)

    def _soltar(self, a, b, k):
        for p in (a, b):
            p.estado, p.timer = "esperar", self.rng.uniform(0.2, 1.0)
            p.visible = True
        self.citas_estado[k] = "hecha"

    # ---- gente del barrio
    def _extra(self, e, dt):
        if e.estado == "esperar":
            e.timer -= dt
            if e.timer <= 0:
                r = self.rng.random()
                tele = self.mapa.pantalla
                if r < 0.2:
                    e.ir_a(tele[0] + self.rng.uniform(-40, 30), tele[1] + self.rng.uniform(-8, 30))
                elif r < 0.3:
                    e.ir_a(*punto_en(self.mapa.diarios, self.rng, 24))
                elif r < 0.4 and self.carritos:
                    c = self.rng.choice(self.carritos)
                    e.ir_a(c.x + self.rng.uniform(-22, 22), c.y + self.rng.uniform(4, 14))
                elif r < 0.75:                                   # la vereda de arriba, frente a los locales
                    px, py = LUGARES[self.rng.choice(self.mapa.lugares[:3])].puerta
                    e.ir_a(px + self.rng.uniform(-60, 60), py + self.rng.uniform(4, 34))
                else:
                    e.ir_a(self.rng.uniform(20, 620), self.rng.uniform(Y_MIN + 6, Y_MAX - 4))
                e.estado = "caminar"
        elif e.avanzar(dt):
            e.estado, e.timer = "esperar", self.rng.uniform(1, 4)
            if math.dist((e.x, e.y), self.mapa.pantalla) < 45:
                e.mira = (0.3, -0.95)

    def _grupo(self, g, dt):
        """El grupito se queda conversando y cada cierto rato se muda a otro sitio."""
        g["timer"] -= dt
        if g["timer"] <= 0:
            otros = [p for p in PUNTOS_GRUPO if p != g["centro"]
                     and all(p != h["centro"] for h in self.grupos.values())]
            g["centro"] = self.rng.choice(otros)
            g["timer"] = self.rng.uniform(14, 20)
        cx, cy = g["centro"]
        for p in g["miembros"]:
            k = p.datos["k"]
            x = cx + (k - 1) * g["separacion"]
            if p.objetivo is None and math.dist((p.x, p.y), (x, cy)) > 3:
                p.ir_a(x, cy + (k % 2) * 3)
            if not p.avanzar(dt):
                continue
            p.mira = (1.0 if k == 0 else (-1.0 if k == 2 else 0.0), 0.0 if k != 1 else 1.0)

    def _perro(self, dt):
        p = self.perro
        if p.estado == "esperar":
            p.timer -= dt
            if p.timer <= 0:
                famosos = [f for f in self.famosos.values() if f.visible]
                if famosos and self.rng.random() < 0.6:          # Firulais sigue a los famosos
                    o = self.rng.choice(famosos)
                    p.ir_a(o.x + self.rng.uniform(-12, 12), o.y + 4)
                else:
                    p.ir_a(self.rng.uniform(20, 620), self.rng.uniform(Y_MIN + 10, Y_MAX - 4))
                p.estado = "caminar"
        elif p.avanzar(dt):
            p.estado, p.timer = "esperar", self.rng.uniform(1.5, 3.5)
            if self.rng.random() < 0.3:
                p.decir("¡Guau!", 1.0)

    # ---- la combi: cruza la pista y arruina las fotos
    def _combi(self, dt):
        if self.combi is None:
            self.combi_timer -= dt
            if self.combi_timer <= 0:
                derecha = self.rng.random() < 0.5
                w, h, _, _, frases = VEHICULOS[self.mapa.vehiculo]
                y = 146 if derecha else 172
                x = -70 if derecha else config.ANCHO + 4
                self.combi = dict(x=x, y=y, dir=1 if derecha else -1, rect=(x, y, w, h), tipo=self.mapa.vehiculo,
                                  frase=self.rng.choice(frases))
                self.eventos.append(("combi", self.combi["frase"]))
            return
        c = self.combi
        w, h, vel, _, _ = VEHICULOS[c["tipo"]]
        c["x"] += c["dir"] * vel * dt
        c["rect"] = (c["x"], c["y"], w, h)
        if c["x"] < -90 or c["x"] > config.ANCHO + 30:
            self.combi = None
            self.combi_timer = self.rng.uniform(7, 13)

    # ---- carritos ambulantes: avanzan despacito por la vereda, paran y pregonan
    def _carrito(self, c, dt):
        d = c.datos
        d["grito"] -= dt
        if d["grito"] <= 0:
            c.decir(self.rng.choice(FRASES_CARRITO[d["tipo"]]), 2.5)
            d["grito"] = self.rng.uniform(9, 15)
        if c.estado == "esperar":
            c.timer -= dt
            if c.timer <= 0:
                c.ir_a(self.rng.uniform(d["x0"], d["x1"]), c.y)
                c.estado = "caminar"
        elif c.avanzar(dt):
            c.estado, c.timer = "esperar", self.rng.uniform(5, 9)

    # ---- el programa rival: se pega a un famoso y lo graba; si le tomas foto a ese famoso, ya no es exclusiva
    def _rivales(self, pel, yiyi, dt):
        d = pel.datos
        self.grabando = None
        if d["objetivo"] is None:
            d["pausa"] -= dt
            if d["pausa"] <= 0:
                visibles = [f for f in self.famosos.values() if f.visible]
                if visibles:
                    d["objetivo"], d["grabar"] = self.rng.choice(visibles).id, 0.0
            else:
                self._pasear(pel, dt)
        else:
            f = self.famosos[d["objetivo"]]
            pel.objetivo = (max(X_MIN, min(X_MAX, f.x + 18)), max(Y_MIN, min(Y_MAX, f.y + 10)))
            pel.avanzar(dt * 1.2)
            if math.dist((pel.x, pel.y), (f.x, f.y)) < 32 and f.visible:
                if d["grabar"] == 0.0:
                    pel.decir("¡Exclusiva nuestra!", 2.5)
                    yiyi.decir("¡Lo vimos primero!", 2.5)
                    self.eventos.append(("rival", f.id))
                d["grabar"] += dt
                self.grabando = f.id
                pel.mirar_a(f)
            if d["grabar"] > 6 or not f.visible:
                d["objetivo"], d["pausa"] = None, self.rng.uniform(6, 10)
                pel.estado, pel.timer = "esperar", 0.5
        yiyi.ir_a(pel.x + 11, pel.y + 2)
        yiyi.vel = max(40, pel.vel + 8)
        yiyi.avanzar(dt)
        yiyi.mira = pel.mira

    def _pasear(self, p, dt):
        if p.estado == "esperar":
            p.timer -= dt
            if p.timer <= 0:
                p.ir_a(self.rng.uniform(30, 610), self.rng.uniform(Y_MIN + 8, Y_MAX - 6))
                p.estado = "caminar"
        elif p.avanzar(dt):
            p.estado, p.timer = "esperar", self.rng.uniform(1.5, 4)


def _contiene(rect, x, y):
    rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


__all__ = ["Mundo", "Persona", "clave"]
