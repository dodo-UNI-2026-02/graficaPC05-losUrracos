"""Bot que juega Ampay TV sin ventana: sirve para los tests, para balancear y para sacar capturas.

Uso:
  python herramientas/bot.py capturas         # guarda capturas de cada escena en ../previa/juego/ (o juego_packs/ con los packs)
  python herramientas/bot.py balance [N]      # juega N partidas y resume rating, denuncias y finales
"""
import math
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame  # noqa: E402

from ampay import config  # noqa: E402
from ampay.app import App  # noqa: E402
from ampay.escenas import AlAire, Calle, Edicion, Final, InicioDia, Portada, Tutorial  # noqa: E402
from ampay.foto import evaluar  # noqa: E402

DT = 1 / 30


def ev_clic(pos, boton=1):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(pos[0] * config.ESCALA, pos[1] * config.ESCALA),
                              button=boton)


def ev_mover(pos):
    return pygame.event.Event(pygame.MOUSEMOTION, pos=(pos[0] * config.ESCALA, pos[1] * config.ESCALA),
                              rel=(0, 0), buttons=(0, 0, 0))


class Bot:
    """Jugador automático. `habilidad` (0..1) = qué tan bueno es esperando el momento justo."""

    def __init__(self, app, habilidad=0.8, tono="picante", reaccion=0.6):
        self.app = app
        self.habilidad = habilidad
        self.tono = tono
        self.reaccion = reaccion              # segundos que tarda en apuntar a algo nuevo
        self.objetivo = None
        self.apuntando = 0.0
        self.pensar = 0.0
        self.pos = (320, 150)
        self.espera_menu = 0.7
        self.rng = random.Random(1)

    def mejor_toma(self, calle, radio=None):
        """Busca el encuadre más jugoso alrededor de los famosos visibles (cerca de donde mira, si hay radio)."""
        m = calle.mundo
        mejor = (0, None, 0)
        for zoom in (0, 1, 2):
            w, h = config.ZOOMS[zoom]
            for f in m.famosos.values():
                if not f.visible:
                    continue
                if radio is not None and math.dist((f.x, f.y), self.pos) > radio:
                    continue
                for dx in (-14, 0, 14):
                    cx, cy = f.x + dx, f.y - 12
                    rect = (max(0, min(config.ANCHO - w, cx - w // 2)), max(0, min(config.ALTO_CALLE - h, cy - h // 2)), w, h)
                    foto = evaluar(rect, m.entidades, m.hora, m.obstaculos(), m.mapa.lugares)
                    j = foto.jugosidad - (40 if m.grabando and m.grabando in foto.famosos else 0)
                    if j > mejor[0]:
                        mejor = (j, (rect[0] + w // 2, rect[1] + h // 2), zoom)
        return mejor

    def eventos(self, dt):
        esc = self.app.escena
        ev = []
        if isinstance(esc, (Portada, Tutorial, InicioDia)):
            if esc.t > self.espera_menu:
                ev.append(ev_clic((320, 200)))
        elif isinstance(esc, Calle):
            ev += self._calle(esc, dt)
        elif isinstance(esc, Edicion):
            esc.tono = self.tono
            if self.tono == "mixto":                       # inventa todo lo que puede sin llegar a la carceleta
                p = self.app.partida
                for t in ("bomba", "picante", "suave"):
                    esc.tono = t
                    if p.denuncias < config.MAX_DENUNCIAS - 1 or p.riesgo + config.TONOS[t][1] < config.RIESGO_DENUNCIA:
                        break
            if esc.t > self.espera_menu:
                ev.append(ev_clic(esc.boton_aire.rect.center))
        elif isinstance(esc, AlAire):
            if esc.t > 2.4:
                ev.append(ev_clic((320, 200)))
        return ev

    def _calle(self, calle, dt):
        ev = []
        restan = config.FOTOS_POR_DIA - len(calle.fotos)
        if restan <= 0:
            return [ev_clic(calle.boton_canal().center)]
        # Como una persona: mira cerca de donde está y de vez en cuando barre toda la pantalla
        self.pensar -= dt
        if self.pensar <= 0:
            self.pensar = 0.25
            radio = None if self.rng.random() < 0.15 + 0.5 * self.habilidad else 140
            j, pos, zoom = self.mejor_toma(calle, radio)
            if pos is not None and (self.objetivo is None or j > self.objetivo[0] + 10 or radio is None):
                if self.objetivo is None or math.dist(pos, self.objetivo[1]) > 30:
                    self.apuntando = 0.0
                self.objetivo = (j, pos, zoom)
            elif self.objetivo is not None:
                jj, pp, zz = self.mejor_toma(calle, 60)
                self.objetivo = (jj, pp or self.objetivo[1], zz)
        if self.objetivo is None:
            return ev
        j, pos, zoom = self.objetivo
        dx, dy = pos[0] - self.pos[0], pos[1] - self.pos[1]
        d = math.hypot(dx, dy)
        paso = min(d, 420 * dt)
        if d > 0:
            self.pos = (self.pos[0] + dx / d * paso, self.pos[1] + dy / d * paso)
        pos = self.pos
        if calle.zoom != zoom:
            ev.append(pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=1 if zoom > calle.zoom else -1, flipped=False,
                                         precise_x=0.0, precise_y=0.0, touch=False))
        ev.append(ev_mover((int(pos[0]), int(pos[1]))))
        self.apuntando += dt
        umbral = 40 + 50 * self.habilidad
        fin_cerca = calle.mundo.tiempo > config.DURACION_DIA - 4 * restan
        if j == 999 or (self.apuntando > self.reaccion and d < 8 and (j >= umbral or fin_cerca)):
            ev.append(ev_clic((int(pos[0]), int(pos[1]))))
            self.apuntando = 0.0
        return ev


def jugar(semilla, habilidad=0.8, tono="picante", capturas=None, max_seg=900):
    app = App(semilla=semilla, sonido=False)
    bot = Bot(app, habilidad, tono)
    if capturas is not None:
        bot.espera_menu = 1.5
    vistos = set()
    t = 0.0
    while app.corriendo and t < max_seg:
        app.paso(bot.eventos(DT), DT)
        t += DT
        esc = app.escena
        nombre = type(esc).__name__
        if capturas is not None:
            clave = f"{nombre}_{app.partida.dia if app.partida else 0}"
            if isinstance(esc, Calle):
                clave += f"_{int(esc.mundo.hora * 3)}"
            if clave not in vistos and esc.t > (1.2 if not isinstance(esc, (Calle,)) else 0.5):
                vistos.add(clave)
                pygame.image.save(pygame.transform.scale(app.pantalla, (1280, 720)), str(capturas / f"{len(vistos):02d}_{clave}.png"))
        if isinstance(esc, Final) and esc.t > 2.0:
            if capturas is not None and esc.estado == "victoria" and esc.fase == 0:
                app.paso([ev_clic((320, 200))], DT)
                for _ in range(40):
                    app.paso([], DT)
                pygame.image.save(pygame.transform.scale(app.pantalla, (1280, 720)), str(capturas / "99_final_ampayado.png"))
            break
    p = app.partida
    return dict(estado=p.estado, rating=round(p.rating, 1), denuncias=p.denuncias,
                tigres=len(p.tigres), dias=p.dia,
                ganancias=[round(e.ganancia, 1) for e in p.historial])


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "balance"
    if modo == "especiales":
        destino = Path(__file__).resolve().parents[2] / "previa" / ("juego" if config.ARTE == "codigo" else "juego_packs")
        destino.mkdir(parents=True, exist_ok=True)
        capturas_especiales(destino)
        print("Capturas especiales en", destino)
    elif modo == "capturas":
        carpeta = Path(__file__).resolve().parents[2] / "previa" / ("juego" if config.ARTE == "codigo" else "juego_packs")
        carpeta.mkdir(parents=True, exist_ok=True)
        for f in carpeta.glob("[0-9]*.png"):
            f.unlink()
        print(jugar(7, capturas=carpeta))
        print("Capturas en", carpeta)
    else:
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        for hab, tono in ((0.9, "picante"), (0.5, "picante"), (0.9, "bomba"), (0.9, "mixto"), (0.5, "mixto"),
                          (0.9, "suave")):
            res = [jugar(s, hab, tono) for s in range(n)]
            fin = {}
            for r in res:
                fin[r["estado"]] = fin.get(r["estado"], 0) + 1
            prom = sum(r["rating"] for r in res) / n
            print(f"habilidad {hab} tono {tono:8s} rating prom {prom:5.1f}  finales {fin}  "
                  f"tigres prom {sum(r['tigres'] for r in res) / n:.1f}  ej: {res[0]['ganancias']}")


def capturas_especiales(carpeta):
    """Pantallas que el bot no siempre alcanza: el tigre en la calle, denuncia, victoria y los finales."""
    from ampay.foto import Foto

    def guardar(app, nombre):
        pygame.image.save(pygame.transform.scale(app.pantalla, (1280, 720)), str(carpeta / nombre))

    app = App(semilla=3, sonido=False)
    app.nueva_partida()
    p = app.partida
    # 1) el tigre: un famoso de mañana con su chisme inventado; sale en la pantalla previa y la calle lo persigue
    victima = p.elencos[2][0]
    p.emitir(Foto(tipo="chisme", situacion="carrito", protagonista=victima, otro="emoliente", jugosidad=80,
                  lugar="quiosco"), "bomba")
    p.nuevo_dia()
    app.cambiar(InicioDia(app))
    for _ in range(int(1.2 / DT)):
        app.paso([], DT)
    guardar(app, "e1_inicio_con_tigre.png")
    calle = Calle(app)
    app.cambiar(calle)
    m = calle.mundo
    while not m.terminado and not isinstance(app.escena, Edicion):
        f = m.famosos[victima]
        app.paso([ev_mover((int(f.x), int(f.y) - 12))], DT)
        gritan = sum(1 for e in m.extras if e.burbuja and math.dist((e.x, e.y), (f.x, f.y)) < 60)
        if gritan >= 2 and m.tiempo > 3:
            guardar(app, "e2_tigre_en_la_calle.png")
            break
    # 2) al aire con denuncia
    app2 = App(semilla=4, sonido=False)
    app2.nueva_partida()
    app2.partida.riesgo = 70
    foto = Foto(tipo="chisme", situacion="perro", protagonista="cristian", jugosidad=88, lugar="disco")
    img = app2.fondo("barrio").subsurface((260, 60, 124, 84)).copy()
    antes = app2.partida.rating
    em = app2.partida.emitir(foto, "bomba")
    app2.cambiar(AlAire(app2, em, img, antes))
    for _ in range(int(3.4 / DT)):
        app2.paso([], DT)
    guardar(app2, "e3_al_aire_denuncia.png")
    # 3) victoria y giro final
    app3 = App(semilla=5, sonido=False)
    app3.nueva_partida()
    app3.partida.estado = "victoria"
    app3.partida.rating = 44.5
    app3.cambiar(Final(app3))
    for _ in range(int(2 / DT)):
        app3.paso([], DT)
    guardar(app3, "e4_victoria.png")
    app3.paso([ev_clic((320, 200))], DT)
    for _ in range(int(3 / DT)):
        app3.paso([], DT)
    guardar(app3, "e5_final_contratado.png")
    # 4) los dos finales malos
    for estado, nombre in (("derrota_rating", "e6_final_sin_chamba.png"), ("derrota_denuncias", "e7_final_carceleta.png")):
        app4 = App(semilla=6, sonido=False)
        app4.nueva_partida()
        app4.partida.estado = estado
        app4.partida.denuncias = 2 if estado == "derrota_denuncias" else 0
        app4.cambiar(Final(app4))
        for _ in range(int(2 / DT)):
            app4.paso([], DT)
        app4.paso([ev_clic((320, 200))], DT)
        for _ in range(int(3 / DT)):
            app4.paso([], DT)
        guardar(app4, nombre)


if __name__ == "__main__":
    main()
