"""Simulación de un día en el mapa de ese día (lógica pura, sin pygame).

Famosos con agenda y citas, gente que se pasa los chismes, el vehículo que cruza, los carritos ambulantes,
Firulais, los guardaespaldas, la Beba Sideral y los especiales (Laura Bozo, la Chola Chabeca, el programa rival,
la Rulitos y el Tigre Garreca).
"""
import math
import random

from . import config
from .datos import (FAMOSOS, ESPECIALES, LUGARES, PIELES, FRASES_BEBA, FRASES_CHISME, FRASES_COMBI, FRASES_CARRITO,
                    ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO)
from .partida import clave

X_MIN, X_MAX = 8, config.ANCHO - 8
Y_MIN, Y_MAX = 118, 294
FUTBOLISTAS = ("paulin", "morsita", "gato", "focacha", "aladino")
VEHICULOS = {   # tamaño del rectángulo que tapa la foto, velocidad, nombre y frases
    "combi": (66, 26, 150, "combi", FRASES_COMBI),
    "combi_navidad": (66, 26, 140, "combi", ["¡Feliz Navidad, al fondo hay sitio!", "¡Jo, jo, baja!",
                                             "¡Todo Gamarra, todo Gamarra!"]),
    "cuatrimoto": (40, 22, 170, "cuatrimoto", ["¡Abran paso, salvavidas!", "¡Cuidado con la ola!", "¡Brrrum!"]),
}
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
        self.mapa = partida.mapa
        self.citas = partida.citas_del_dia()
        self.citas_estado = {id(c): "pendiente" for c in self.citas}
        self.prediccion = None         # (lugar, texto) cuando la Beba habla
        self.beba_hablo = False
        self.foco = {}                 # famoso -> segundos que el visor lleva encima
        self._crear_gente()
        self.combi = None
        self.combi_timer = self.rng.uniform(5, 9)
        self.corrillo_timer = 0.0
        self.enlaces = []
        self.robos = set()

    # ------------------------------------------------------------ creación
    def _crear_gente(self):
        rng = self.rng
        mapa = self.mapa
        self.famosos = {}
        for fid in self.partida.elenco:
            f = FAMOSOS[fid]
            p = Persona(f.id, "famoso", *punto_en(rng.choice(mapa.dia), rng, 30), vel=f.vel, rng=rng)
            p.datos["famoso"] = f
            p.datos["charla"] = rng.uniform(6, 20)
            p.disfrazado = f.id in self.partida.disfrazados
            if f.solo_noche:                                   # sale recién cuando oscurece
                p.estado, p.visible, p.timer, p.lugar = "dentro", False, 999, mapa.noche[0]
            self.famosos[f.id] = p
            self.entidades.append(p)
        self.guardias = {}
        for fid in sorted(self.partida.guardias & set(self.famosos)):
            f = self.famosos[fid]
            g = Persona(f"guardia_{fid}", "guardia", f.x - 12, f.y + 2, vel=48, rng=rng)
            g.datos["de"] = fid
            g.datos["enfriamiento"] = 0.0
            self.guardias[fid] = g
            self.entidades.append(g)
        especiales = self.partida.especiales.get(self.partida.dia, [])
        self.extras = []
        for i in range(12):
            x, y = rng.uniform(20, 620), rng.uniform(Y_MIN + 4, Y_MAX - 4)
            p = Persona(f"extra_{i}", "extra", x, y, vel=rng.uniform(22, 32), rng=rng)
            p.datos.update(piel=rng.choice(PIELES), pelo=rng.choice([(20, 20, 20), (60, 40, 30), (110, 70, 30)]),
                           polo=rng.choice(COLORES_POLO), pantalon=rng.choice([(30, 30, 60), (40, 40, 40), (60, 40, 30)]),
                           chismosa=(i == 0), largo=rng.random() < 0.45)
            if i == 0:                                         # Doña Cucha... o la Rulitos, si toca hoy
                p.datos.update(piel=PIELES[1], pelo=(200, 200, 210), polo=(160, 60, 160), largo=True)
                if "rulitos" in especiales:
                    p.datos["vip"] = ESPECIALES["rulitos"]
                p.vel = 26
            p.chismes = set()
            self.extras.append(p)
            self.entidades.append(p)
        self.carritos = []
        for i, (tipo, x0, x1, y) in enumerate(mapa.carritos):
            c = Persona(f"carrito_{tipo}", "carrito", rng.uniform(x0, x1), y, vel=9, rng=rng)
            c.datos.update(tipo=tipo, x0=x0, x1=x1, grito=3.0 + i * 4)
            self.carritos.append(c)
            self.entidades.append(c)
        self.perro = Persona("firulais", "perro", 420, 200, vel=55, rng=rng)
        self.entidades.append(self.perro)
        self.beba = Persona("beba", "beba", -20, 192, vel=26, rng=rng)
        self.beba.visible = False
        self.beba.datos["aparece"] = self.rng.uniform(0.12, 0.4)
        self.beba.estado = "esperando"
        self.entidades.append(self.beba)
        # especiales del día
        self.especiales = {}
        def nuevo(fid, x, y, visible=False):
            e = Persona(fid, "especial", x, y, vel=ESPECIALES[fid].vel, rng=rng)
            e.datos["famoso"] = ESPECIALES[fid]
            e.visible = visible
            self.especiales[fid] = e
            self.entidades.append(e)
            return e
        if "bozo" in especiales:
            e = nuevo("bozo", rng.uniform(100, 540), rng.uniform(Y_MIN + 10, Y_MAX - 10), True)
            e.datos["grito"] = rng.uniform(8, 12)
        if "chabeca" in especiales:
            e = nuevo("chabeca", -12, LUGARES[mapa.lugares[4]].puerta[1] + 8)
            e.datos.update(inicio=rng.uniform(0.18, 0.3), dura=0.3)
            e.estado = "fuera"
        if "rivales" in especiales:
            x, y = rng.uniform(100, 540), rng.uniform(Y_MIN + 10, Y_MAX - 10)
            nuevo("peluchon", x, y, True)
            nuevo("yiyi", x + 10, y + 2, True)
        self.tigre = nuevo("garreca", -12, 200)                # cameo: sale cuando se arma el primer corrillo
        self.tigre.estado = "fuera"

    # ------------------------------------------------------------ consultas
    @property
    def hora(self):
        return min(1.0, self.tiempo / config.DURACION_DIA)

    @property
    def terminado(self):
        return self.tiempo >= config.DURACION_DIA

    def obstaculos(self):
        return [self.combi["rect"] + (VEHICULOS[self.combi["tipo"]][3],)] if self.combi else []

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
        for c in self.carritos:
            self._carrito(c, dt)
        self._especiales(dt)
        self._contagio(dt)
        self._corrillos(dt)

    # ---- famosos
    def _famoso(self, f, dt):
        if f.estado.startswith("cita"):
            return                                    # lo maneja _citas
        fam = f.datos["famoso"]
        if fam.frases and f.visible:
            f.datos["charla"] -= dt
            if f.datos["charla"] <= 0:
                f.decir(self.rng.choice(fam.frases), 2.2)
                f.datos["charla"] = self.rng.uniform(12, 22)
        if fam.id == "cuerwen":                                # los cachos se prenden cerca del amor verdadero
            f.datos["alerta"] = any(p.cita_con and math.dist((p.x, p.y), (f.x, f.y)) < 110
                                    for p in self.famosos.values() if p is not f)
        if f.estado == "dentro":
            if fam.solo_noche and f.timer > 900:
                if self.hora >= config.INICIO_NOCHE - 0.08:
                    f.timer = 0
                return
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
                opciones = self.mapa.noche if self.hora >= config.INICIO_NOCHE else self.mapa.dia
                f.lugar = self.rng.choice(opciones)
                destino = punto_en(f.lugar, self.rng)
                if fam.id == "blanca":                         # se acerca a algún futbolista
                    cerca = [p for p in self.famosos.values() if p.id in FUTBOLISTAS and p.visible]
                    if cerca and self.rng.random() < 0.6:
                        o = self.rng.choice(cerca)
                        destino = (o.x + self.rng.choice((-16, 16)), o.y + self.rng.uniform(-4, 4))
                if fam.id == "aladino" and self.rng.random() < 0.35:   # ¡por arte de magia!
                    self.eventos.append(("magia", f.x, f.y - 12))
                    f.x, f.y = destino
                    self.eventos.append(("magia", f.x, f.y - 12))
                f.ir_a(*destino)
                f.estado = "caminar"
            return
        if f.estado == "caminar" and f.avanzar(dt):
            lugar = LUGARES.get(f.lugar) or LUGARES[self.mapa.dia[0]]
            if lugar.interior and self.rng.random() < 0.45:
                f.estado, f.visible, f.timer = "dentro", False, self.rng.uniform(3, 6)
            else:
                f.estado, f.timer = "esperar", self.rng.uniform(2, 5)
                if fam.id == "cheila":                         # pausa para la selfie
                    f.timer += 3
                    f.decir("¡Selfie!", 1.5)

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
                tele = self.mapa.pantalla
                cha = self.especiales.get("chabeca")
                if cha is not None and cha.estado == "concurso" and r < 0.45:
                    e.ir_a(cha.x + self.rng.uniform(-30, 30), cha.y + self.rng.uniform(-6, 14))
                elif r < 0.35:
                    e.ir_a(tele[0] + self.rng.uniform(-40, 30), tele[1] + self.rng.uniform(-8, 30))
                elif r < 0.52:
                    e.ir_a(*punto_en(self.mapa.diarios, self.rng, 24))
                elif r < 0.62 and self.carritos:
                    c = self.rng.choice(self.carritos)
                    e.ir_a(c.x + self.rng.uniform(-22, 22), c.y + self.rng.uniform(4, 14))
                else:
                    e.ir_a(self.rng.uniform(20, 620), self.rng.uniform(Y_MIN + 6, Y_MAX - 4))
                e.estado = "caminar"
        elif e.avanzar(dt):
            e.estado, e.timer = "esperar", self.rng.uniform(1, 4)
            if math.dist((e.x, e.y), self.mapa.pantalla) < 45:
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

    # ---- especiales
    def _especiales(self, dt):
        e = self.especiales
        if "bozo" in e:
            self._bozo(e["bozo"], dt)
        if "chabeca" in e:
            self._chabeca(e["chabeca"], dt)
        if "peluchon" in e:
            self._rivales(e["peluchon"], e["yiyi"], dt)
        self._tigre(dt)

    def _pasear(self, p, dt):
        if p.estado == "esperar":
            p.timer -= dt
            if p.timer <= 0:
                p.ir_a(self.rng.uniform(30, 610), self.rng.uniform(Y_MIN + 8, Y_MAX - 6))
                p.estado = "caminar"
        elif p.avanzar(dt):
            p.estado, p.timer = "esperar", self.rng.uniform(1.5, 4)

    def _bozo(self, b, dt):
        """Laura Bozo pasea y grita: las parejas que solo se saludan (citas falsas) se espantan."""
        self._pasear(b, dt)
        b.datos["grito"] -= dt
        if b.datos["grito"] > 0:
            return
        b.datos["grito"] = self.rng.uniform(10, 15)
        b.decir("¡QUE PASE EL DESGRACIADO!", 2.5)
        self.eventos.append(("bozo", b.x, b.y - 40))
        for c in self.citas:
            k = id(c)
            if c.real or self.citas_estado[k] not in ("yendo", "juntos"):
                continue
            a, o = self.famosos[c.a], self.famosos[c.b]
            if math.dist((a.x, a.y), (b.x, b.y)) < 90:
                a.decir("¡Ay, qué roche!", 1.5)
                self._soltar(a, o, k)

    def _chabeca(self, c, dt):
        """La Chola Chabeca arma su concurso en el centro del mapa y la gente se junta a mirar."""
        d = c.datos
        centro = LUGARES[self.mapa.lugares[4]].puerta
        if c.estado == "fuera" and self.hora >= d["inicio"]:
            c.visible, c.estado = True, "llegando"
            c.ir_a(centro[0] - 40, centro[1] + 8)
            c.decir("¡Concurso, concurso!", 2.5)
            self.eventos.append(("concurso", None))
        elif c.estado == "llegando" and c.avanzar(dt):
            c.estado = "concurso"
        elif c.estado == "concurso":
            c.mira = (0.0, 1.0)
            if self.rng.random() < dt * 0.2:
                c.decir(self.rng.choice(c.datos["famoso"].frases), 2)
            if self.hora >= d["inicio"] + d["dura"]:
                c.estado = "yendo"
                c.ir_a(config.ANCHO + 20, c.y)
        elif c.estado == "yendo" and c.avanzar(dt):
            c.estado, c.visible = "fin", False

    def _rivales(self, pel, yiyi, dt):
        """El programa rival busca citas de verdad: si llega primero, se roba la exclusiva."""
        objetivo = None
        for c in self.citas:
            if c.real and self.citas_estado[id(c)] == "juntos" and clave(c.a, c.b) not in self.robos:
                objetivo = c
                break
        if objetivo is not None:
            a, b = self.famosos[objetivo.a], self.famosos[objetivo.b]
            mx, my = (a.x + b.x) / 2, (a.y + b.y) / 2 + 14
            pel.objetivo = (max(X_MIN, min(X_MAX, mx + 18)), max(Y_MIN, min(Y_MAX, my)))
            pel.avanzar(dt)
            pel.estado = "persiguiendo"
            if math.dist((pel.x, pel.y), (mx, my)) < 30:
                k = clave(objetivo.a, objetivo.b)
                self.robos.add(k)
                self.partida.robados.add(k)
                pel.decir("¡Exclusiva nuestra!", 2.5)
                yiyi.decir("¡Lo vimos primero!", 2.5)
                self.eventos.append(("robo", f"{FAMOSOS[objetivo.a].corto} y {FAMOSOS[objetivo.b].corto}"))
                pel.estado, pel.timer = "esperar", 2.0
        else:
            if pel.estado == "persiguiendo":
                pel.estado, pel.timer = "esperar", 1.0
            self._pasear(pel, dt)
        yiyi.ir_a(pel.x + 11, pel.y + 2)
        yiyi.vel = max(40, pel.vel + 5)
        yiyi.avanzar(dt)
        yiyi.mira = pel.mira

    def cameo_tigre(self, x, y):
        t = self.tigre
        if t.estado != "fuera":
            return
        lado = -12 if x > config.ANCHO / 2 else config.ANCHO + 12
        t.x, t.y = (config.ANCHO + 12, y + 16) if lado < 0 else (-12, y + 16)
        t.visible, t.estado = True, "llegando"
        t.ir_a(x + (20 if t.x > x else -20), y + 16)
        t.datos["salida"] = (t.x, t.y)

    def _tigre(self, dt):
        t = self.tigre
        if t.estado == "llegando" and t.avanzar(dt):
            t.estado, t.timer = "hablando", 3.0
            t.decir("¡Tres personas hacen un tigre!", 3)
            self.eventos.append(("tigre", None))
        elif t.estado == "hablando":
            t.timer -= dt
            if t.timer <= 0:
                t.estado = "yendo"
                t.ir_a(*t.datos["salida"])
        elif t.estado == "yendo" and t.avanzar(dt):
            t.estado, t.visible = "fin", False

    # ---- chismes: tele de la plaza y quiosco -> gente -> gente
    def _contagio(self, dt):
        rumores = self.partida.rumores_activos()
        if not rumores:
            return
        qx, qy = LUGARES[self.mapa.diarios].puerta
        tele = self.mapa.pantalla
        for r in rumores:
            k = r.pareja
            for e in self.extras:
                if k in e.chismes:
                    continue
                fuente = math.dist((e.x, e.y), tele) < 42 or (r.diario and math.dist((e.x, e.y), (qx, qy)) < 32)
                if not fuente:
                    for o in self.extras:
                        if o is not e and k in o.chismes:
                            radio = config.RADIO_CONTAGIO
                            if o.datos["chismosa"]:
                                radio = config.RADIO_CONTAGIO_VIP if o.datos.get("vip") else config.RADIO_CONTAGIO_CHISMOSA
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
                self.cameo_tigre(cx, cy)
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
