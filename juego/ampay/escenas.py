"""Escenas del juego: portada, tutorial, inicio del día, calle, sala de edición, al aire y final."""
import math
import random

import pygame

from . import config, filtros, noticias
from .datos import CORTOS, ESPECIALES, FAMOSOS, PERSONAJES, LUGARES, ROSA, AMARILLO, VERDE, NARANJA, CIAN, MORADO, ROJO, TINTA, BLANCO, PIELES
from .foto import evaluar
from .mundo import Mundo
from .partida import Partida
from .sprites import (Particulas, burbuja, conductora, dibujar_famoso, dibujar_mundo, dibujar_persona, logo, texto,
                      urraco)

GRIS = (110, 104, 120)


class Escena:
    def __init__(self, app):
        self.app = app
        self.f = app.f
        self.t = 0.0

    def evento(self, e):
        pass

    def actualizar(self, dt):
        self.t += dt

    def dibujar(self, s):
        pass

    # utilidades
    def clic(self, e):
        return e.type == pygame.MOUSEBUTTONDOWN and e.button == 1

    def continuar(self, e):
        return self.clic(e) or (e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_RETURN))


def fondo_chicha(s, t, c1=ROSA, c2=(255, 90, 160), paso=40):
    s.fill(c1)
    off = int(t * 30) % paso
    for i in range(-config.ALTO - paso, config.ANCHO + paso, paso):
        x = i + off
        pygame.draw.polygon(s, c2, [(x, config.ALTO), (x + paso // 2, config.ALTO),
                                    (x + paso // 2 + config.ALTO, 0), (x + config.ALTO, 0)])


def caja(s, rect, fondo=TINTA, borde=AMARILLO, radio=6, grosor=2):
    pygame.draw.rect(s, fondo, rect, border_radius=radio)
    if borde:
        pygame.draw.rect(s, borde, rect, grosor, border_radius=radio)


def parrafo(s, fuente, txt, x, y, ancho, color, interlinea=None):
    """Texto con salto de línea automático. Devuelve la y final."""
    interlinea = interlinea or fuente.get_linesize()
    for linea_original in txt.split("\n"):
        palabras, linea = linea_original.split(" "), ""
        for p in palabras:
            prueba = (linea + " " + p).strip()
            if fuente.size(prueba)[0] > ancho and linea:
                s.blit(fuente.render(linea, True, color), (x, y))
                y += interlinea
                linea = p
            else:
                linea = prueba
        s.blit(fuente.render(linea, True, color), (x, y))
        y += interlinea
    return y


class Boton:
    def __init__(self, rect, txt, color=AMARILLO, color_txt=TINTA):
        self.rect = pygame.Rect(rect)
        self.txt, self.color, self.color_txt = txt, color, color_txt

    def dibujar(self, s, f, raton, activo=False):
        sobre = self.rect.collidepoint(raton)
        r = self.rect.move(0, -1 if sobre else 0)
        pygame.draw.rect(s, TINTA, self.rect.move(2, 2), border_radius=6)
        pygame.draw.rect(s, self.color if (sobre or activo) else tuple(int(c * 0.7) for c in self.color), r,
                         border_radius=6)
        if activo:
            pygame.draw.rect(s, BLANCO, r, 2, border_radius=6)
        texto(s, f.media(), self.txt, (r.centerx, r.centery - 7), self.color_txt, centro=True)

    def pulsado(self, e, raton):
        return e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.rect.collidepoint(raton)


# ======================================================================= portada
class Portada(Escena):
    def __init__(self, app):
        super().__init__(app)
        self.desfile = list(PERSONAJES.values())
        app.son.musica_on(0.3)

    def evento(self, e):
        if self.continuar(e):
            self.app.son.tocar("pop")
            self.app.cambiar(Tutorial(self.app))

    def dibujar(self, s):
        fondo_chicha(s, self.t)
        logo(s, self.f, 238, 70, 64, self.t)
        texto(s, self.f.titulo(26), "EL URRACO", (320, 190), BLANCO, borde=TINTA, centro=True, ancho_borde=2)
        texto(s, self.f.media(), "Aspirante a urraco: 3 días para ganarte la chamba", (320, 224), TINTA,
              centro=True)
        # desfile: pasan todos los personajes (y la Beba Sideral al final)
        s.fill((70, 70, 78), (0, 300, config.ANCHO, 30))
        for x in range(0, config.ANCHO, 28):
            s.fill((240, 220, 120), (x - int(self.t * 40) % 28, 328, 14, 2))
        sep = 76
        n = len(self.desfile) + 1
        for i in range(n):
            x = (i * sep + self.t * 36) % (n * sep) - 30
            if x < -40 or x > config.ANCHO + 40:
                continue
            alto = 333 if i % 2 == 0 else 345                  # nombres bajo la pista, a dos alturas
            if i < len(self.desfile):
                fam = self.desfile[i]
                dibujar_famoso(s, fam, x, 322, (1, 0), self.t * 8 + i, True, alerta=True)
                texto(s, self.f.chica(), fam.nombre, (x, alto), AMARILLO, borde=TINTA, centro=True)
            else:
                dibujar_persona(s, x, 322, PIELES[0], (255, 80, 200), MORADO, MORADO, (1, 0), "pelo_largo",
                                self.t * 8, True)
                s.fill(AMARILLO, (int(x) - 2, 295, 5, 2))
                texto(s, self.f.chica(), "La Beba Sideral", (x, alto), (255, 150, 255), borde=TINTA, centro=True)
        if int(self.t * 2) % 2 == 0:
            texto(s, self.f.titulo(20), "CLIC PARA EMPEZAR", (320, 252), AMARILLO, borde=TINTA, centro=True,
                  ancho_borde=2)
        texto(s, self.f.chica(), "M o el parlante: sonido   ESC: salir", (6, 4), TINTA)


# ======================================================================= tutorial
PAGINAS = [
    "¡Así que quieres ser mi URRACO! Soy Magoly. Te pongo a prueba 3 días: hoy el barrio, mañana la playa y el "
    "último día, ¡Nochebuena! Si llenas la barra de RATING, la chamba es tuya.",
    "Mueve el MOUSE: es tu cámara. CLIC para tomar la foto y RUEDA para el zoom. Tienes solo 3 fotos por día.",
    "Quiero FAMOSOS JUNTITOS: cerca, mirándose, en la puerta de un hotel o una disco, y mejor de noche. Si uno ya "
    "tiene pareja... ¡uyuyuy, más rating! Mira el AMPAYÓMETRO antes de disparar.",
    "Pero ojo: si te inventas un romance y lo vendes como BOMBA, te denuncian por DIFAMACIÓN. Tres denuncias y "
    "terminas en la CARCELETA. Cuando sale un corazoncito, es amor de verdad.",
    "Y el secreto del oficio: si la TELE, el DIARIO y la CALLE repiten tu chisme... ¡se vuelve verdad! Tres "
    "personas hacen un tigre. ¡A chambear, aspirante!",
]


class Tutorial(Escena):
    def __init__(self, app):
        super().__init__(app)
        self.pagina = 0

    def evento(self, e):
        if self.continuar(e):
            self.app.son.tocar("pop")
            self.pagina += 1
            if self.pagina >= len(PAGINAS):
                self.app.nueva_partida()
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_s:
            self.app.nueva_partida()

    def dibujar(self, s):
        fondo_chicha(s, self.t, (40, 20, 60), (55, 30, 80))
        caja(s, (20, 40, 180, 230), (255, 90, 160), AMARILLO, 10, 3)
        conductora(s, 50, 70, self.t, hablando=True, escala=3)
        texto(s, self.f.titulo(18), "MAGOLY", (110, 240), BLANCO, borde=TINTA, centro=True)
        caja(s, (220, 60, 400, 170), BLANCO, TINTA, 10, 3)
        pygame.draw.polygon(s, BLANCO, [(222, 130), (204, 140), (222, 150)])
        pygame.draw.lines(s, TINTA, False, [(222, 130), (204, 140), (222, 150)], 3)
        parrafo(s, self.f.get("arialbd.ttf", 14), PAGINAS[self.pagina], 236, 76, 370, TINTA, 19)
        for i in range(len(PAGINAS)):
            pygame.draw.circle(s, AMARILLO if i == self.pagina else GRIS, (380 + i * 14, 250), 4)
        texto(s, self.f.media(), "clic: seguir   ·   S: saltar", (420, 300), BLANCO)


# ======================================================================= inicio de cada día
class InicioDia(Escena):
    def __init__(self, app):
        super().__init__(app)
        p = app.partida
        self.lineas = []
        if p.historial:
            em = p.historial[-1]
            self.portada = em.portada
            self.foto = app.ultima_foto
        else:
            self.portada = None
            self.foto = None
        for r in p.rumores.values():
            if r.completo:
                continue
            a, b = (CORTOS[x] for x in r.pareja)
            self.lineas.append((f"Chisme {a} + {b}:", r))
        # Sem05: la foto de ayer circula por WhatsApp; cada reenvío la vuelve a comprimir en JPEG
        self.wsp, self.reenvios = None, 0
        if p.historial and self.foto is not None and p.historial[-1].foto is not None                 and p.historial[-1].foto.tipo == "pareja":
            from .partida import clave
            r = p.rumores.get(clave(*p.historial[-1].foto.pareja))
            if r is not None:
                self.reenvios = 2 + len(r.contagiados)          # la tele + el diario + cada vecino que lo pasa
                img = filtros.reenviar(self.foto, self.reenvios, config.CALIDAD_WHATSAPP)
                k = 84 / img.get_width()
                self.wsp = pygame.transform.scale(img, (84, int(img.get_height() * k)))
        self.avisos = []
        hoy = set(p.elenco)
        self.avisos.append("Hoy salen: " + ", ".join(CORTOS[f] for f in p.elenco) + ".")
        for fid in sorted(p.disfrazados & hoy):
            self.avisos.append(f"{FAMOSOS[fid].nombre} sale DISFRAZADO: usa el zoom máximo.")
        for fid in sorted((p.guardias - p.disfrazados) & hoy):
            self.avisos.append(f"{FAMOSOS[fid].nombre} ahora anda con GUARDAESPALDAS.")
        rng = random.Random(p.dia * 7 + (app.semilla or 0))
        con_truco = [FAMOSOS[f] for f in p.elenco if FAMOSOS[f].habilidad]
        if con_truco:
            f = rng.choice(con_truco)
            self.avisos.append(f"{f.nombre}: {f.habilidad}")
        for e in p.especiales.get(p.dia, []):
            fam = ESPECIALES["peluchon" if e == "rivales" else e]
            nombre = "Peluchón y Yiyí" if e == "rivales" else fam.nombre
            self.avisos.append(f"Ojo, anda {nombre}: {fam.habilidad.replace('Con Yiyí, el', 'el')}")
        if p.dia == 1:
            self.avisos.append("Pista: la Beba Sideral sabe dónde se esconde el amor...")
        app.son.tocar("jingle", 0.6)

    def evento(self, e):
        if self.t > 0.6 and self.continuar(e):
            self.app.cambiar(Calle(self.app))

    def dibujar_whatsapp(self, s, x, y):
        """Celular con el grupo de las tías: la foto reenviada N veces (artefactos de bloque 8x8 del JPEG)."""
        caja(s, (x, y, 100, 200), (30, 30, 34), (90, 90, 96), 10, 2)
        s.fill((230, 222, 210), (x + 6, y + 14, 88, 172))
        s.fill((30, 110, 90), (x + 6, y + 14, 88, 22))
        texto(s, self.f.chica(), "Tías del barrio", (x + 10, y + 15), BLANCO)
        texto(s, self.f.chica(), "37 participantes", (x + 10, y + 25), (190, 230, 210))
        texto(s, self.f.chica(), "Reenviado", (x + 10, y + 40), (110, 110, 110))
        texto(s, self.f.chica(), "muchas veces", (x + 10, y + 49), (110, 110, 110))
        s.fill(BLANCO, (x + 6, y + 60, 88, self.wsp.get_height() + 30))
        s.blit(self.wsp, (x + 8, y + 62))
        yy = y + 64 + self.wsp.get_height()
        texto(s, self.f.chica(), "¡¡pásalo!!", (x + 10, yy), TINTA)
        texto(s, self.f.chica(), f"x{self.reenvios} reenvíos", (x + 10, yy + 10), ROJO)
        calidad = max(5, config.CALIDAD_WHATSAPP - 4 * (self.reenvios - 1))       # igual que filtros.reenviar_arr
        texto(s, self.f.chica(), f"JPEG calidad {calidad}", (x + 10, y + 172), (90, 90, 90))

    def dibujar(self, s):
        fondo_chicha(s, self.t, (255, 200, 0), (255, 220, 60))
        p = self.app.partida
        texto(s, self.f.titulo(46), f"DÍA {p.dia}", (180, 20), ROSA, borde=TINTA, centro=True, ancho_borde=3)
        mapa = p.mapa
        texto(s, self.f.titulo(20), mapa.nombre.upper(), (180, 72), TINTA, centro=True)
        texto(s, self.f.media(), f"día {p.dia} de {config.DIAS}  ·  meta: {config.META_RATING:.0f} pts de rating",
              (180, 98), TINTA, centro=True)
        y = 118
        if self.lineas:
            texto(s, self.f.titulo(16), "TRES PERSONAS HACEN UN TIGRE", (30, y), TINTA)
            y += 24
            for txt, r in self.lineas[:3]:
                texto(s, self.f.media(), txt, (30, y), TINTA)
                y += 15
                marcas = [("TV", r.tv), ("DIARIO", r.diario),
                          (f"CALLE {min(r.efectivos, config.CONTAGIADOS_PARA_CALLE)}/{config.CONTAGIADOS_PARA_CALLE}",
                           r.calle)]
                x = 40
                for nombre, ok in marcas:
                    col = VERDE if ok else GRIS
                    w = self.f.media().size(nombre)[0] + 10
                    caja(s, (x, y, w, 15), col, TINTA, 4, 1)
                    texto(s, self.f.media(), nombre, (x + 5, y), TINTA)
                    x += w + 6
                y += 22
        ancho = 222 if self.wsp is not None else 300
        fuente = self.f.media() if len(self.avisos) <= 4 else self.f.get("arialbd.ttf", 10)
        for a in self.avisos:
            if y > 300:
                break
            y = parrafo(s, fuente, "• " + a, 30, y + 2, ancho, TINTA)
        if self.wsp is not None:
            self.dibujar_whatsapp(s, 262, 104)
        if self.portada:
            dibujar_portada(s, self.f, 372, 14, self.portada, self.foto, escala=1)
        else:
            caja(s, (372, 30, 240, 280), BLANCO, TINTA, 4, 2)
            texto(s, self.f.titulo(30), "UJÚ!", (492, 50), ROJO, borde=TINTA, centro=True)
            parrafo(s, self.f.media(), "Hoy no hay portada... ¡porque todavía no tomaste ninguna foto! Sal a la calle "
                    "y consigue el primer ampay.", 388, 110, 210, TINTA)
        if self.t > 0.6 and int(self.t * 2) % 2 == 0:
            texto(s, self.f.titulo(18), "CLIC: ¡A LA CALLE!", (180, 322), ROSA, borde=TINTA, centro=True, ancho_borde=2)


def dibujar_portada(s, f, x, y, portada, foto_surf, escala=1):
    diario, grande, bajada = portada
    w, h = 248, 332
    caja(s, (x, y, w, h), BLANCO, TINTA, 2, 2)
    s.fill(ROJO, (x + 2, y + 2, w - 4, 52))
    texto(s, f.titulo(40), diario, (x + 10, y + 2), AMARILLO, borde=TINTA, ancho_borde=2)
    texto(s, f.chica(), "S/ 0.50", (x + w - 52, y + 8), BLANCO)
    texto(s, f.chica(), "¡el que TODO", (x + w - 74, y + 22), BLANCO)
    texto(s, f.chica(), "lo sabe!", (x + w - 74, y + 32), BLANCO)
    if foto_surf is not None:
        img = filtros.periodico(foto_surf)
        img = pygame.transform.scale(img, (w - 20, int((w - 20) * img.get_height() / img.get_width())))
        img = img.subsurface((0, 0, img.get_width(), min(img.get_height(), 170)))
        s.blit(img, (x + 10, y + 60))
        pygame.draw.rect(s, TINTA, (x + 10, y + 60, img.get_width(), img.get_height()), 2)
    tam = 34 if len(grande) < 14 else 26
    texto(s, f.titulo(tam), grande, (x + w // 2, y + 236), ROJO, borde=TINTA, centro=True)
    parrafo(s, f.media(), bajada, x + 12, y + 282, w - 24, TINTA)


# ======================================================================= la calle
class Calle(Escena):
    def __init__(self, app):
        super().__init__(app)
        p = app.partida
        self.mundo = Mundo(p, (app.semilla or 0) * 100 + p.dia)
        self.lienzo = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
        self.fotos = []                    # (Foto, Surface)
        self.zoom = 0
        self.previa = None
        self.flash = 0.0
        self.temblor = 0.0
        self.avisos = []                   # [texto, color, segundos]
        self.part = Particulas()
        self.fin = False
        self.noche = 0.0
        self.verdades = []
        app.son.musica_on(0.3)

    @property
    def visor(self):
        w, h = config.ZOOMS[self.zoom]
        mx, my = self.app.raton
        x = max(0, min(config.ANCHO - w, mx - w // 2))
        y = max(0, min(config.ALTO_CALLE - h, my - h // 2))
        return (x, y, w, h)

    def avisar(self, txt, color=AMARILLO, seg=3.0):
        self.avisos = [a for a in self.avisos if a[0] != txt]
        self.avisos.append([txt, color, seg])

    def evento(self, e):
        if e.type == pygame.MOUSEWHEEL:
            self.zoom = max(0, min(len(config.ZOOMS) - 1, self.zoom + (1 if e.y > 0 else -1)))
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button in (4, 5):
            self.zoom = max(0, min(len(config.ZOOMS) - 1, self.zoom + (1 if e.button == 4 else -1)))
        elif self.clic(e):
            self.disparar()
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 3:
            self.zoom = (self.zoom + 1) % len(config.ZOOMS)
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_RETURN) and self.fotos:
            self.fin = True

    def disparar(self):
        if len(self.fotos) >= config.FOTOS_POR_DIA:
            self.avisar("¡Rollo lleno! ESPACIO para ir al canal", NARANJA)
            self.app.son.tocar("zumbido", 0.5)
            return
        m = self.mundo
        rect = self.visor
        foto = evaluar(rect, m.entidades, m.hora, self.app.partida.relaciones, m.obstaculos(), self.zoom, m.mapa.lugares)
        img = self.lienzo.subsurface(rect).copy()
        from .partida import clave
        if foto.tipo == "pareja" and clave(*foto.pareja) in self.app.partida.robados:
            foto.robada = True                             # el programa rival lo sacó antes
            foto.motivos.append("- ¡ya lo pasó Peluchón!")
        self.fotos.append((foto, img))
        self.flash, self.temblor = 0.25, 0.2
        self.app.son.tocar("obturador")
        cx, cy = rect[0] + rect[2] // 2, rect[1]
        col = ROSA if foto.jugosidad >= 50 else (AMARILLO if foto.jugosidad >= 20 else BLANCO)
        if foto.arruinada:
            etiqueta = foto.arruinada
        else:
            etiqueta = f"¡{foto.jugosidad}!" if foto.jugosidad else "aburrida..."
        self.part.agregar(cx, cy, "texto", texto=etiqueta, color=col)
        if foto.jugosidad >= 60:
            self.part.agregar(cx, cy + 10, "confeti", 25)
        if any(e.tipo == "beba" and e.visible for e in m.entidades if _dentro(e, rect)):
            m.revelar_prediccion()
        if len(self.fotos) == config.FOTOS_POR_DIA:
            self.avisar("Rollo lleno: ESPACIO para ir al canal (o espera)", NARANJA, 4)

    def actualizar(self, dt):
        super().actualizar(dt)
        m = self.mundo
        if self.fin or m.terminado:
            self.app.cambiar(Edicion(self.app, self.fotos))
            return
        m.actualizar(dt, self.visor)
        self.previa = evaluar(self.visor, m.entidades, m.hora, self.app.partida.relaciones, m.obstaculos(), self.zoom, m.mapa.lugares)
        for ev in m.eventos:
            tipo = ev[0]
            if tipo == "corazon":
                self.part.agregar(ev[1], ev[2], "corazon")
            elif tipo == "combi":
                self.app.son.tocar("bocina", 0.5)
            elif tipo == "beba":
                self.app.son.tocar("estrellas", 0.6)
                self.avisar("¡Apareció la BEBA SIDERAL! Tómale una foto...", MORADO, 4)
            elif tipo == "prediccion":
                self.app.son.tocar("estrellas")
                self.avisar("La Beba Sideral: «" + ev[1] + "»", MORADO, 6)
            elif tipo == "sin_fotos":
                self.app.son.tocar("zumbido", 0.6)
                self.avisar("¡El guardaespaldas tapa el lente! Espera un toque", NARANJA, 2.5)
            elif tipo == "corrillo":
                self.app.son.tocar("pop")
                self.part.agregar(ev[1], ev[2], "texto", texto=f"¡CORRILLO DE {ev[3]}!", color=ROSA)
                self.avisar(f"¡Se armó un corrillo de {ev[3]}! Tres personas hacen un tigre: cuenta doble", ROSA, 4)
            elif tipo == "magia":
                self.part.agregar(ev[1], ev[2], "estrella", 10)
            elif tipo == "bozo":
                self.app.son.tocar("zumbido", 0.4)
                self.avisar("Laura Bozo: «¡QUE PASE EL DESGRACIADO!» (las parejitas se espantan)", ROJO, 3)
            elif tipo == "concurso":
                self.app.son.tocar("jingle", 0.4)
                self.avisar("¡La Chola Chabeca armó su concurso! La gente se junta a mirar...", NARANJA, 4)
            elif tipo == "robo":
                self.app.son.tocar("trombon", 0.6)
                self.avisar(f"¡Peluchón y Yiyí sacaron primero a {ev[1]}! Su foto ahora vale la mitad", CIAN, 4)
            elif tipo == "tigre":
                self.avisar("El Tigre Garreca: «¡Tres personas hacen un tigre!»", AMARILLO, 4)
            elif tipo == "verdad":
                self.verdades = [r.pareja for r in self.app.partida.rumores.values() if r.completo]
                self.app.son.tocar("caja")
                self.avisar("¡EL CHISME SE HIZO REALIDAD! " + ev[1], VERDE, 6)
                self.part.agregar(320, 120, "confeti", 60)
        m.eventos.clear()
        if m.beba.visible and random.random() < dt * 20:
            self.part.agregar(m.beba.x, m.beba.y, "estrella")
        self.part.actualizar(dt)
        self.flash = max(0.0, self.flash - dt)
        self.temblor = max(0.0, self.temblor - dt)
        for a in self.avisos:
            a[2] -= dt
        self.avisos = [a for a in self.avisos if a[2] > 0]

    # ---------------------------------------------------------------- dibujo
    def dibujar(self, s):
        m = self.mundo
        self.noche = dibujar_mundo(self.lienzo, m, self.app.fondo(m.mapa.id), self.f, self.t)
        dx = int(random.uniform(-2, 2)) if self.temblor > 0 else 0
        s.fill(TINTA)
        s.blit(self.lienzo, (dx, 0))
        self.dibujar_etiquetas(s)
        self.part.dibujar(s, self.f)
        self.dibujar_visor(s)
        if self.flash > 0:
            blanco = pygame.Surface((config.ANCHO, config.ALTO_CALLE))
            blanco.fill(BLANCO)
            blanco.set_alpha(int(255 * self.flash / 0.25))
            s.blit(blanco, (0, 0))
        self.dibujar_hud(s)
        self.dibujar_avisos(s)
        if self.app.partida.dia == 1:
            self.dibujar_pistas(s)

    def dibujar_etiquetas(self, s):
        m = self.mundo
        for (x1, y1), (x2, y2) in m.enlaces:                  # la red del chisme (componentes conectados)
            pygame.draw.line(s, ROSA, (int(x1), int(y1) - 14), (int(x2), int(y2) - 14), 1)
        max_zoom = self.zoom == len(config.ZOOMS) - 1
        puestos = []                                     # rectángulos ya usados: los nombres no se enciman
        etiquetas = []
        for f in m.famosos.values():
            if f.visible:
                nombre = "???" if f.disfrazado and not max_zoom else f.datos["famoso"].nombre
                etiquetas.append((f, nombre, AMARILLO))
        for e in m.especiales.values():
            if e.visible and e.id != "yiyi":
                nombre = "Peluchón y Yiyí" if e.id == "peluchon" else e.datos["famoso"].nombre
                etiquetas.append((e, nombre, (255, 170, 210)))
        cucha = m.extras[0]
        if cucha.visible and cucha.datos.get("vip"):
            etiquetas.append((cucha, "Yanet la Rulitos", (255, 170, 210)))
        elif cucha.visible and self.app.partida.dia == 1:
            etiquetas.append((cucha, "Doña Cucha", (220, 200, 255)))
        for p, nombre, color in sorted(etiquetas, key=lambda e: -e[0].y):
            img = self.f.chica().render(nombre, True, color)
            w = img.get_width()
            x = int(p.x + (5 if p.id == "peluchon" else 0))
            r = pygame.Rect(int(x - w / 2 - 2), int(p.y - 37), w + 4, 10)
            r.x = max(0, min(config.ANCHO - r.w, r.x))
            while r.collidelist(puestos) >= 0:
                r.y -= 11
            puestos.append(r)
            fondo = pygame.Surface(r.size, pygame.SRCALPHA)
            fondo.fill((20, 16, 28, 170))
            s.blit(fondo, r.topleft)
            s.blit(img, (r.x + 2, r.y - 1))
        if m.beba.visible:
            texto(s, self.f.chica(), "La Beba Sideral", (int(m.beba.x), int(m.beba.y) - 40), (255, 150, 255),
                  borde=TINTA, centro=True)
        for e in m.entidades:
            if e.burbuja and e.visible:
                col = ROJO if e.tipo == "guardia" else (MORADO if e.tipo == "beba" else TINTA)
                alto = 40 if e.tipo in ("famoso", "beba", "especial") else (36 if e.tipo == "carrito" else 28)
                burbuja(s, self.f, int(e.x), int(e.y) - alto, e.burbuja[0], col)
        if m.combi:
            c = m.combi
            burbuja(s, self.f, int(c["x"]) + 33, int(c["y"]) - 2, c["frase"], TINTA, AMARILLO)
        if m.prediccion:
            lugar = LUGARES[m.prediccion[0]]
            x, y = lugar.puerta
            r = 4 + int(2 * math.sin(self.t * 6))
            for ang in range(0, 360, 45):
                a = math.radians(ang + self.t * 90)
                s.fill(AMARILLO, (int(x + math.cos(a) * (14 + r)), int(y - 30 + math.sin(a) * (8 + r)), 2, 2))
            texto(s, self.f.chica(), "¡AQUÍ!", (x, y - 50), (255, 150, 255), borde=TINTA, centro=True)

    def dibujar_visor(self, s):
        x, y, w, h = self.visor
        p = self.previa
        jug = p.jugosidad if p else 0
        col = BLANCO if jug < 20 else (AMARILLO if jug < 50 else ROSA)
        if p and p.tipo == "arruinada":
            col = ROJO
        largo = 10
        for cx, cy, sx, sy in ((x, y, 1, 1), (x + w - 1, y, -1, 1), (x, y + h - 1, 1, -1), (x + w - 1, y + h - 1, -1, -1)):
            pygame.draw.line(s, col, (cx, cy), (cx + largo * sx, cy), 2)
            pygame.draw.line(s, col, (cx, cy), (cx, cy + largo * sy), 2)
        mx, my = x + w // 2, y + h // 2
        pygame.draw.line(s, col, (mx - 3, my), (mx + 3, my))
        pygame.draw.line(s, col, (mx, my - 3), (mx, my + 3))
        if int(self.t * 2) % 2 == 0:
            pygame.draw.circle(s, ROJO, (x + 7, y + h - 8), 2)
        texto(s, self.f.chica(), "REC", (x + 11, y + h - 13), BLANCO)
        texto(s, self.f.chica(), f"x{self.zoom + 1}", (x + w - 18, y + h - 13), BLANCO)
        # panel del Ampayómetro
        pw, ph = 124, 58
        px = x + w + 6 if x + w + 6 + pw < config.ANCHO else x - pw - 6
        py = max(2, min(config.ALTO_CALLE - ph - 2, y))
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        panel.fill((20, 16, 28, 215))
        s.blit(panel, (px, py))
        texto(s, self.f.chica(), "AMPAYÓMETRO", (px + 4, py + 2), AMARILLO)
        pygame.draw.rect(s, BLANCO, (px + 4, py + 14, pw - 8, 8), 1)
        relleno = int((pw - 10) * jug / 100)
        if relleno:
            s.fill(col, (px + 5, py + 15, relleno, 6))
        etiqueta = f"{jug}" + ("  ¡AMPAY!" if jug >= 75 and int(self.t * 6) % 2 else "")
        texto(s, self.f.chica(), etiqueta, (px + 4, py + 23), col)
        if p:
            for i, mot in enumerate(p.motivos[:2]):
                texto(s, self.f.chica(), mot[:23], (px + 4, py + 34 + i * 10), VERDE if mot.startswith("+") else
                      (255, 120, 120))

    def dibujar_hud(self, s):
        p = self.app.partida
        m = self.mundo
        y0 = config.ALTO_CALLE
        s.fill(TINTA, (0, y0, config.ANCHO, config.ALTO - y0))
        pygame.draw.line(s, ROSA, (0, y0), (config.ANCHO, y0), 2)
        # día y hora
        minutos = int(16 * 60 + m.hora * 540) % (24 * 60)
        texto(s, self.f.media(), f"DÍA {p.dia}/{config.DIAS}", (8, y0 + 6), BLANCO)
        texto(s, self.f.media(), f"{minutos // 60:02d}:{minutos % 60:02d}", (8, y0 + 22), AMARILLO)
        pygame.draw.circle(s, (240, 240, 200) if self.noche > 0.5 else AMARILLO, (62, y0 + 29), 5)
        if self.noche > 0.5:
            pygame.draw.circle(s, TINTA, (64, y0 + 27), 4)
        resta = max(0, config.DURACION_DIA - m.tiempo)
        s.fill((60, 50, 70), (8, y0 + 42, 100, 6))
        s.fill(ROSA, (8, y0 + 42, int(100 * resta / config.DURACION_DIA), 6))
        # rating y riesgo
        x = 122
        texto(s, self.f.chica(), f"RATING {p.rating:.1f}/{config.META_RATING:.0f}", (x, y0 + 4), BLANCO)
        pygame.draw.rect(s, BLANCO, (x, y0 + 15, 150, 9), 1)
        s.fill(VERDE, (x + 1, y0 + 16, int(148 * min(1, p.rating / config.META_RATING)), 7))
        texto(s, self.f.chica(), "RIESGO", (x, y0 + 28), BLANCO)
        pygame.draw.rect(s, BLANCO, (x + 40, y0 + 29, 110, 7), 1)
        s.fill(NARANJA, (x + 41, y0 + 30, int(108 * p.riesgo / config.RIESGO_DENUNCIA), 5))
        texto(s, self.f.chica(), "DENUNCIAS", (x, y0 + 42), BLANCO)
        for i in range(config.MAX_DENUNCIAS):
            c = ROJO if i < p.denuncias else (70, 60, 80)
            s.fill(c, (x + 58 + i * 12, y0 + 42, 9, 12))
            s.fill(BLANCO, (x + 60 + i * 12, y0 + 45, 5, 1))
            s.fill(BLANCO, (x + 60 + i * 12, y0 + 48, 5, 1))
        # rollo
        x = 290
        texto(s, self.f.chica(), "ROLLO", (x, y0 + 4), BLANCO)
        for i in range(config.FOTOS_POR_DIA):
            libre = i >= len(self.fotos)
            s.fill(AMARILLO if libre else (70, 60, 80), (x + i * 14, y0 + 16, 11, 15))
            pygame.draw.rect(s, BLANCO, (x + i * 14, y0 + 16, 11, 15), 1)
        if self.fotos:
            texto(s, self.f.chica(), "ESPACIO:", (x, y0 + 36), (200, 200, 200))
            texto(s, self.f.chica(), "al canal", (x, y0 + 46), (200, 200, 200))
        # chisme en curso
        x = 352
        rumores = m.progreso_rumores()
        if rumores:
            r, n = max(rumores, key=lambda rn: rn[0].repeticiones * 10 + rn[1])
            a, b = (CORTOS[i] for i in r.pareja)
            texto(s, self.f.chica(), f"CHISME {a}+{b}", (x, y0 + 4), ROSA)
            marcas = [("TV", r.tv), ("DIARIO", r.diario),
                      (f"CALLE {min(n, config.CONTAGIADOS_PARA_CALLE)}/{config.CONTAGIADOS_PARA_CALLE}", r.calle)]
            xx = x
            for nombre, ok in marcas:
                w = self.f.chica().size(nombre)[0] + 6
                s.fill(VERDE if ok else (70, 60, 80), (xx, y0 + 16, w, 11))
                texto(s, self.f.chica(), nombre, (xx + 3, y0 + 16), TINTA if ok else BLANCO)
                xx += w + 3
            texto(s, self.f.chica(), "3 repeticiones = ¡verdad!", (x, y0 + 32), (200, 200, 200))
        elif self.verdades:
            a, b = (CORTOS[i] for i in self.verdades[-1])
            texto(s, self.f.chica(), f"CHISME {a}+{b}", (x, y0 + 4), ROSA)
            s.fill(VERDE, (x, y0 + 16, 150, 11))
            texto(s, self.f.chica(), "¡SE HIZO REALIDAD!", (x + 3, y0 + 16), TINTA)
            texto(s, self.f.chica(), "tres personas hacen un tigre", (x, y0 + 32), (200, 200, 200))
        else:
            texto(s, self.f.chica(), "CHISMES: ninguno aún", (x, y0 + 4), (200, 200, 200))
            texto(s, self.f.chica(), "TV + DIARIO + CALLE", (x, y0 + 16), (160, 160, 170))
            texto(s, self.f.chica(), "= el rumor se hace verdad", (x, y0 + 28), (160, 160, 170))
        logo(s, self.f, 548, y0 + 10, 20, self.t)

    def dibujar_avisos(self, s):
        y = 4
        fuente = self.f.media()
        for txt, col, seg in self.avisos[-3:]:
            lineas, linea = [], ""
            for palabra in txt.split(" "):
                prueba = (linea + " " + palabra).strip()
                if fuente.size(prueba)[0] > 560 and linea:
                    lineas.append(linea)
                    linea = palabra
                else:
                    linea = prueba
            lineas.append(linea)
            w = max(fuente.size(l)[0] for l in lineas) + 14
            h = 15 * len(lineas) + 4
            x = config.ANCHO // 2 - w // 2
            alfa = min(1.0, seg * 3)
            caja_s = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.rect(caja_s, col + (int(235 * alfa),), (0, 0, w, h), border_radius=5)
            s.blit(caja_s, (x, y))
            for i, l in enumerate(lineas):
                s.blit(fuente.render(l, True, TINTA), (x + 7, y + 1 + i * 15))
            y += h + 3

    def dibujar_pistas(self, s):
        t = self.mundo.tiempo
        pistas = [(0, 8, "Mueve el mouse: ¡es tu cámara! Rueda = zoom"),
                  (8, 18, "Busca 2 famosos cerca y mirándose. ¡Mira el Ampayómetro!"),
                  (18, 30, "Los corazoncitos = amor de verdad (foto sin riesgo)"),
                  (30, 46, "De noche el Hotel y la Disco pican más...")]
        for t0, t1, txt in pistas:
            if t0 <= t < t1:
                img = self.f.media().render(txt, True, BLANCO)
                x = config.ANCHO // 2 - img.get_width() // 2
                caja(s, (x - 6, 278, img.get_width() + 12, 18), (20, 16, 28), ROSA, 5, 1)
                s.blit(img, (x, 279))


def _dentro(e, rect):
    x, y, w, h = rect
    return x <= e.x <= x + w and y <= e.y - 10 <= y + h


# ======================================================================= sala de edición
class Edicion(Escena):
    def __init__(self, app, fotos):
        super().__init__(app)
        self.fotos = fotos
        self.sel = max(range(len(fotos)), key=lambda i: fotos[i][0].jugosidad) if fotos else None
        self.tono = "picante"
        self.botones_foto = [Boton((24 + i * 202, 40, 188, 132), "") for i in range(len(fotos))]
        self.botones_tono = {t: Boton((24 + i * 132, 268, 124, 26), t.upper(), c)
                             for i, (t, c) in enumerate((("suave", CIAN), ("picante", NARANJA), ("bomba", ROSA)))}
        self.boton_aire = Boton((440, 300, 176, 40), "¡AL AIRE!", ROJO, BLANCO)
        self.boton_retoque = Boton((440, 262, 176, 30), "RETOQUE: ECUALIZAR (R)", VERDE)
        self.miniaturas = [self._mini(img) for _, img in fotos]
        # Sem01: versión ecualizada de cada foto y su histograma de luminancia (antes / después)
        self.ecualizadas = [filtros.ecualizar(img) for _, img in fotos]
        self.miniaturas_eq = [self._mini(img) for img in self.ecualizadas]
        self.hist_antes = [filtros.histograma_luma(filtros.arreglo(img)) for _, img in fotos]
        self.hist_despues = [filtros.histograma_luma(filtros.arreglo(img)) for img in self.ecualizadas]
        # Sem03: ¿se parece demasiado (histograma de color) a la foto que salió ayer?
        if app.ultimo_hist is not None:
            for foto, img in fotos:
                foto.similitud = filtros.similitud_hist(app.ultimo_hist, filtros.histograma(img))
        self.app.son.musica_off()

    def _mini(self, img):
        w, h = img.get_size()
        k = min(180 / w, 92 / h)
        return pygame.transform.scale(filtros.tv(img, 3), (int(w * k), int(h * k)))

    def foto_sel(self):
        return self.fotos[self.sel][0] if self.sel is not None else None

    def evento(self, e):
        raton = self.app.raton
        for i, b in enumerate(self.botones_foto):
            if b.pulsado(e, raton):
                self.sel = i
                self.app.son.tocar("pop")
        for t, b in self.botones_tono.items():
            if b.pulsado(e, raton):
                self.tono = t
                self.app.son.tocar("pop")
        if self.boton_retoque.pulsado(e, raton) or (e.type == pygame.KEYDOWN and e.key == pygame.K_r):
            self.retocar()
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_1, pygame.K_2, pygame.K_3) and e.key - pygame.K_1 < len(self.fotos):
                self.sel = e.key - pygame.K_1
            elif e.key == pygame.K_q:
                self.tono = "suave"
            elif e.key == pygame.K_w:
                self.tono = "picante"
            elif e.key == pygame.K_e:
                self.tono = "bomba"
        if self.boton_aire.pulsado(e, raton) or (e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN):
            self.emitir()

    def retocar(self):
        foto = self.foto_sel()
        if foto is not None:
            foto.retocada = not foto.retocada
            self.app.son.tocar("pop")

    def emitir(self):
        p = self.app.partida
        antes = p.rating
        foto = self.foto_sel()
        img = None
        if self.sel is not None:
            crudo = self.fotos[self.sel][1]
            img = self.ecualizadas[self.sel] if foto.retocada else crudo
            self.app.ultimo_hist = filtros.histograma(crudo)
        em = p.emitir(foto, self.tono)
        self.app.ultima_foto = img
        self.app.cambiar(AlAire(self.app, em, img, antes))

    def dibujar(self, s):
        fondo_chicha(s, self.t, (40, 20, 60), (50, 28, 72))
        texto(s, self.f.titulo(22), "SALA DE EDICIÓN", (24, 6), AMARILLO, borde=TINTA, ancho_borde=2)
        texto(s, self.f.media(), "Elige la foto y cómo la vendes. ¡Magoly espera!", (230, 14), BLANCO)
        raton = self.app.raton
        if not self.fotos:
            caja(s, (24, 40, 592, 132), (60, 40, 80), GRIS)
            parrafo(s, self.f.get("arialbd.ttf", 16), "No tomaste ninguna foto... Toca pasar RELLENO: el video de "
                    "las palomas de la plaza. El público se va a aburrir.", 44, 70, 550, BLANCO, 22)
        for i, ((foto, _), b) in enumerate(zip(self.fotos, self.botones_foto)):
            activo = i == self.sel
            caja(s, b.rect, (255, 90, 160) if activo else (60, 40, 80), BLANCO if activo else GRIS, 6, 3 if activo else 1)
            mini = self.miniaturas_eq[i] if foto.retocada else self.miniaturas[i]
            s.blit(mini, (b.rect.centerx - mini.get_width() // 2, b.rect.y + 6))
            if foto.retocada:
                texto(s, self.f.chica(), "ecualizada", (b.rect.x + 10, b.rect.y + 8), VERDE, borde=TINTA)
            yy = b.rect.y + 102
            jug = foto.jugosidad
            pygame.draw.rect(s, BLANCO, (b.rect.x + 8, yy, 110, 8), 1)
            s.fill(ROSA if jug >= 50 else AMARILLO if jug >= 20 else GRIS, (b.rect.x + 9, yy + 1, int(108 * jug / 100), 6))
            texto(s, self.f.media(), f"{jug}", (b.rect.x + 124, yy - 3), BLANCO, borde=TINTA)
            if foto.evidencia:
                ev, col = ("SÓLIDA", VERDE) if foto.evidencia == "solida" else ("FLOJA", (255, 120, 120))
                texto(s, self.f.chica(), f"evidencia: {ev}", (b.rect.x + 8, yy + 12), col, borde=TINTA)
            elif foto.arruinada:
                texto(s, self.f.chica(), foto.arruinada, (b.rect.x + 8, yy + 12), (255, 120, 120), borde=TINTA)
            if self.app.ultimo_hist is not None:                # Sem03: parecido con la foto de ayer
                rep = foto.similitud >= config.SIMILITUD_REPETIDA
                txt = f"¡REPETIDA! {foto.similitud:.0%}" if rep else f"{foto.similitud:.0%} = ayer"
                w = self.f.chica().size(txt)[0]
                texto(s, self.f.chica(), txt, (b.rect.right - w - 10, b.rect.y + 8),
                      (255, 90, 90) if rep else (210, 200, 230), borde=TINTA)
        # detalle de la foto elegida
        foto = self.foto_sel()
        caja(s, (24, 180, 592, 68), TINTA, AMARILLO, 6, 1)
        if foto:
            quien = " + ".join(FAMOSOS[x].nombre for x in foto.famosos) or ("La Beba Sideral" if foto.tipo == "beba" else "nadie famoso")
            texto(s, self.f.media(), quien, (34, 186), AMARILLO)
            for i, mot in enumerate(foto.motivos[:6]):
                texto(s, self.f.chica(), mot[:24], (34 + (i // 3) * 152, 204 + (i % 3) * 11),
                      VERDE if mot.startswith("+") else (255, 120, 120))
            self.dibujar_histogramas(s, 344, 186)
            if foto.evidencia == "floja" and foto.tipo == "pareja":
                parrafo(s, self.f.chica(), "Coincidencia: no estaban en una cita. Si lo exageras, te pueden denunciar.",
                        420, 190, 190, (255, 180, 120))
            elif foto.evidencia == "solida" and foto.tipo == "pareja":
                parrafo(s, self.f.chica(), "¡Estaban en una cita de verdad! Puedes venderlo picante sin miedo.",
                        420, 190, 190, VERDE)
        # tonos
        texto(s, self.f.chica(), "¿CÓMO LO VENDES?  (Q / W / E)", (24, 254), BLANCO)
        for t, b in self.botones_tono.items():
            b.dibujar(s, self.f, raton, activo=(t == self.tono))
        ganancia, riesgo = self.app.partida.calcular(foto, self.tono)
        mult = config.TONOS[self.tono][0]
        rng = random.Random(hash((self.sel, self.tono)) & 0xFFFF)
        tit = noticias.titular(foto, self.tono, rng) if foto else "Las palomas de la plaza (relleno)"
        caja(s, (24, 300, 404, 52), AMARILLO, TINTA, 4, 2)
        texto(s, self.f.titulo(14), tit[:52], (32, 304), TINTA)
        texto(s, self.f.chica(), f"rating {ganancia:+.1f}  (x{mult})", (32, 326), (40, 120, 40) if ganancia > 0 else ROJO)
        col_r = ROJO if riesgo >= 40 else (NARANJA if riesgo > 0 else (40, 120, 40))
        texto(s, self.f.chica(), f"riesgo +{riesgo:.0f}  (barra {self.app.partida.riesgo:.0f}/{config.RIESGO_DENUNCIA})",
              (170, 326), col_r)
        if self.app.partida.riesgo + riesgo >= config.RIESGO_DENUNCIA:
            texto(s, self.f.chica(), "¡OJO: esto te trae una DENUNCIA!", (32, 338), ROJO)
        if foto is not None:
            self.boton_retoque.dibujar(s, self.f, raton, activo=foto.retocada)
        self.boton_aire.dibujar(s, self.f, raton)

    def dibujar_histogramas(self, s, x, y):
        """Histograma de luminancia de la foto elegida, antes y después de ecualizar."""
        i = self.sel
        foto = self.foto_sel()
        for k, (nombre, h) in enumerate((("antes", self.hist_antes[i]), ("ecualizada", self.hist_despues[i]))):
            yy = y + k * 30
            activo = (k == 1) == foto.retocada
            texto(s, self.f.chica(), nombre, (x, yy - 1), BLANCO if activo else GRIS)
            s.fill((40, 34, 52), (x, yy + 10, 66, 16))
            for j, v in enumerate(h):
                alto = int(math.sqrt(v) * 15)                     # raíz: que se vean también las barras chicas
                if alto:
                    s.fill(AMARILLO if activo else GRIS, (x + 1 + j * 2, yy + 25 - alto, 2, alto))


# ======================================================================= al aire
class AlAire(Escena):
    def __init__(self, app, emision, img, rating_antes):
        super().__init__(app)
        self.em = emision
        self.antes = rating_antes
        self.foto = None
        if img is not None:
            w, h = img.get_size()
            k = min(300 / w, 196 / h)
            self.foto = pygame.transform.scale(filtros.tv(img, 5), (int(w * k), int(h * k)))
        self.part = Particulas()
        self.reacciones_t = 0.0
        self.i_reaccion = 0
        self.sono_rating = False
        self.sono_denuncia = False
        app.son.tocar("jingle")
        g = emision.ganancia
        if g >= 6:
            self.frase = random.choice(["¡AMPAY, causita! ¡Te pescamos!", "¡Uyuyuy! ¡Esto es exclusiva!",
                                        "¡Qué tal roche! ¡Así me gusta, urraco!"])
        elif g >= 2:
            self.frase = random.choice(["Mmm... algo es algo.", "Está tibio, urraco. Quiero más.", "¡Chismecito!"])
        else:
            self.frase = random.choice(["¿Esto es todo? ¡Qué aburrido!", "El público se está durmiendo...",
                                        "¡Urraco, me vas a hacer cancelar!"])

    def evento(self, e):
        if self.t > 2.2 and self.continuar(e):
            p = self.app.partida
            if p.estado != "jugando":
                self.app.cambiar(Final(self.app))
            else:
                p.nuevo_dia()
                self.app.cambiar(InicioDia(self.app))

    def actualizar(self, dt):
        super().actualizar(dt)
        self.part.actualizar(dt)
        if self.t > 1.0 and not self.sono_rating:
            self.sono_rating = True
            if self.em.ganancia >= 6:
                self.app.son.tocar("caja")
                self.part.agregar(320, 80, "confeti", 70)
        self.reacciones_t -= dt
        if self.t > 1.2 and self.reacciones_t <= 0 and self.i_reaccion < len(self.em.reacciones):
            r = self.em.reacciones[self.i_reaccion]
            x = random.choice([random.uniform(40, 130), random.uniform(510, 610)])
            self.part.agregar(x, random.uniform(150 if x > 500 else 30, 190 if x > 500 else 90), "texto", texto=r,
                              color=random.choice([AMARILLO, BLANCO, CIAN, VERDE]))
            self.i_reaccion += 1
            self.reacciones_t = 0.35
        if self.em.denuncia and self.t > 2.6 and not self.sono_denuncia:
            self.sono_denuncia = True
            self.app.son.tocar("trombon")

    def dibujar(self, s):
        fondo_chicha(s, self.t)
        # tele
        caja(s, (150, 30, 340, 236), TINTA, (60, 60, 60), 10, 4)
        if self.foto:
            s.blit(self.foto, (320 - self.foto.get_width() // 2, 148 - self.foto.get_height() // 2))
        else:
            texto(s, self.f.titulo(18), "PALOMAS EN LA PLAZA", (320, 130), GRIS, centro=True)
        caja(s, (12, 12, 86, 22), ROJO, None, 3)
        texto(s, self.f.get("arialbd.ttf", 14), "EN VIVO", (20, 14), BLANCO)
        if int(self.t * 2) % 2 == 0:
            pygame.draw.circle(s, BLANCO, (90, 23), 3)
        logo(s, self.f, 520, 14, 22, self.t)
        conductora(s, 14, 150, self.t, hablando=self.t < 3, escala=2)
        if self.t > 0.5:
            caja(s, (14, 100, 130, 44), BLANCO, TINTA, 6, 2)
            parrafo(s, self.f.chica(), self.frase, 20, 104, 120, TINTA)
        # sello
        if self.t > 0.8 and self.em.ganancia >= 6:
            k = max(1.0, 2.5 - (self.t - 0.8) * 6)
            sello = pygame.Surface((180, 60), pygame.SRCALPHA)
            pygame.draw.rect(sello, ROJO, (2, 2, 176, 56), 5, border_radius=8)
            texto(sello, self.f.titulo(44), "¡AMPAY!", (90, 2), ROJO, centro=True)
            sello = pygame.transform.rotozoom(sello, 14, k)
            s.blit(sello, (400 - sello.get_width() // 2, 220 - sello.get_height() // 2))
        # zócalo
        s.fill(AMARILLO, (0, 286, config.ANCHO, 40))
        s.fill(ROJO, (0, 286, 112, 40))
        texto(s, self.f.titulo(18), "EXCLUSIVO", (56, 294), BLANCO, centro=True)
        tit = self.em.titular
        fuente = self.f.titulo(18 if len(tit) < 40 else 14)
        texto(s, fuente, tit, (122, 296), TINTA)
        # rating
        avance = min(1.0, max(0.0, (self.t - 0.9) / 1.2))
        valor = self.antes + (self.app.partida.rating - self.antes) * avance
        caja(s, (500, 200, 128, 60), TINTA, AMARILLO, 6, 2)
        texto(s, self.f.chica(), "RATING", (508, 204), BLANCO)
        texto(s, self.f.get("arialbd.ttf", 18), f"{valor:.1f}", (508, 216), VERDE if self.em.ganancia > 0 else ROJO)
        texto(s, self.f.media(), f"{self.em.ganancia:+.1f}", (566, 220), VERDE if self.em.ganancia > 0 else ROJO)
        texto(s, self.f.chica(), f"meta {config.META_RATING:.0f}", (508, 240), (200, 200, 200))
        self.part.dibujar(s, self.f)
        # denuncia
        if self.em.denuncia and self.t > 2.4:
            y = max(60, 400 - (self.t - 2.4) * 900)
            caja(s, (190, int(y), 260, 150), (245, 240, 225), TINTA, 2, 2)
            texto(s, self.f.titulo(20), "CARTA NOTARIAL", (320, int(y) + 10), TINTA, centro=True)
            parrafo(s, self.f.chica(), f"Por difundir información falsa sobre "
                    f"{' y '.join(FAMOSOS[x].nombre for x in (self.em.foto.famosos if self.em.foto else [])) or 'terceros'}"
                    f", se le notifica la denuncia N.º {self.app.partida.denuncias}.", 204, int(y) + 42, 232, TINTA)
            sello = pygame.Surface((150, 40), pygame.SRCALPHA)
            pygame.draw.rect(sello, ROJO, (1, 1, 148, 38), 4)
            texto(sello, self.f.titulo(26), "DENUNCIA", (75, 2), ROJO, centro=True)
            s.blit(pygame.transform.rotate(sello, -10), (290, int(y) + 90))
        if self.t > 2.2 and int(self.t * 2) % 2 == 0:
            texto(s, self.f.media(), "clic para seguir", (320, 340), TINTA, centro=True)


# ======================================================================= final
class Final(Escena):
    """Tres finales: contratado (rumbo al Congreso), sin chamba (imagen en 3 partes) y carceleta (carta del canal)."""

    def __init__(self, app):
        super().__init__(app)
        p = app.partida
        self.estado = p.estado
        self.tigres = sum(1 for r in p.rumores.values() if r.completo)
        self.part = Particulas()
        self.flash = 0.0
        self.fase = 0
        if self.estado == "victoria":
            app.son.tocar("caja")
        else:
            app.son.tocar("trombon")

    def evento(self, e):
        if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
            self.app.nueva_partida()
        elif self.t > 1.5 and self.continuar(e) and self.fase == 0:
            self.fase, self.flash, self.t = 1, 0.5, 0.0
            self.part.lista.clear()
            self.app.son.tocar("obturador" if self.estado == "victoria" else "pop")

    def actualizar(self, dt):
        super().actualizar(dt)
        self.part.actualizar(dt)
        self.flash = max(0.0, self.flash - dt)
        if self.estado == "victoria" and self.fase == 0 and random.random() < dt * 4:
            self.part.agregar(random.uniform(0, 640), -5, "confeti", 3)

    def dibujar(self, s):
        if self.fase == 0:
            self.dibujar_veredicto(s)
        elif self.estado == "victoria":
            final_contratado(s, self.f, self.t)
        elif self.estado == "derrota_denuncias":
            final_carceleta(s, self.f, self.t)
        else:
            final_sin_chamba(s, self.f, self.t)
        if self.fase == 1 and self.t > 2.0:
            p = self.app.partida
            texto(s, self.f.chica(), f"Rating {p.rating:.1f}/{config.META_RATING:.0f}  ·  denuncias {p.denuncias}  ·  "
                  f"chismes hechos verdad: {self.tigres}   ·   R: jugar de nuevo   ESC: salir", (320, 349), BLANCO,
                  borde=TINTA, centro=True)
        self.part.dibujar(s, self.f)
        if self.flash > 0:
            b = pygame.Surface((config.ANCHO, config.ALTO))
            b.fill(BLANCO)
            b.set_alpha(int(255 * self.flash / 0.5))
            s.blit(b, (0, 0))

    def dibujar_veredicto(self, s):
        """Magoly da el veredicto de los 3 días de prueba."""
        p = self.app.partida
        if self.estado == "victoria":
            fondo_chicha(s, self.t, (255, 200, 0), (255, 220, 60))
            titulo, col = "¡ESTÁS CONTRATADO!", ROSA
            txt = (f"Llenaste la barra de rating ({p.rating:.1f} de {config.META_RATING:.0f}). Desde hoy eres el urraco "
                   "oficial de AMPAY TV. Toma tu chaleco... ¡y a chambear!")
        elif self.estado == "derrota_denuncias":
            fondo_chicha(s, self.t, (60, 60, 70), (70, 70, 80))
            titulo, col = "¡A LA CARCELETA!", ROJO
            txt = ("Tercera denuncia por difamación. Los famosos te demandaron y la policía vino por ti al canal. "
                   "Yo no te conozco, ¿ah?")
        else:
            fondo_chicha(s, self.t, (60, 60, 70), (70, 70, 80))
            titulo, col = "NO TE QUEDAS", ROJO
            txt = (f"Te faltó rating: {p.rating:.1f} de {config.META_RATING:.0f}. Así no se puede, aspirante. "
                   "Devuelve la cámara, por favor.")
        texto(s, self.f.titulo(40), titulo, (320, 26), col, borde=TINTA, centro=True, ancho_borde=3)
        conductora(s, 60, 110, self.t, True, 3)
        caja(s, (220, 120, 380, 110), BLANCO, TINTA, 8, 2)
        parrafo(s, self.f.get("arialbd.ttf", 14), txt, 234, 134, 350, TINTA, 19)
        if int(self.t * 2) % 2 == 0 and self.t > 1.5:
            texto(s, self.f.titulo(18), "CLIC: CONTINUAR", (410, 300), AMARILLO, borde=TINTA, centro=True,
                  ancho_borde=2)


# ----------------------------------------------------------------------- ilustraciones de los finales
def urraco_espalda(s, x, y, escala=4, chaleco=True, paso=0.0):
    """El urraco visto de espaldas (x, y = pies). Con chaleco del canal y el logo de la urraca en la espalda."""
    c = pygame.Surface((30, 40), pygame.SRCALPHA)
    dibujar_persona(c, 15, 38, PIELES[1], (20, 20, 20), (60, 90, 60), (40, 40, 60), (0, -1), "gorra", paso, paso > 0)
    if chaleco:
        c.fill((25, 25, 40), (10, 24, 11, 8))                    # chaleco oscuro
        c.fill(AMARILLO, (10, 24, 11, 1))
    c = pygame.transform.scale(c, (30 * escala, 40 * escala))
    ox, oy = int(x - 15 * escala), int(y - 38 * escala)
    s.blit(c, (ox, oy))
    if chaleco:                                                  # logo grande: urraca blanca y negra
        cx, cy = ox + 15 * escala, oy + 28 * escala
        k = escala / 4
        pygame.draw.ellipse(s, BLANCO, (cx - 13 * k, cy - 9 * k, 26 * k, 17 * k))
        pygame.draw.ellipse(s, TINTA, (cx - 10 * k, cy - 6 * k, 14 * k, 9 * k))      # cuerpo
        pygame.draw.circle(s, TINTA, (int(cx + 5 * k), int(cy - 6 * k)), int(4 * k))  # cabeza
        pygame.draw.polygon(s, AMARILLO, [(cx + 8 * k, cy - 7 * k), (cx + 12 * k, cy - 6 * k), (cx + 8 * k, cy - 5 * k)])
        pygame.draw.polygon(s, TINTA, [(cx - 9 * k, cy - 2 * k), (cx - 13 * k, cy + 6 * k), (cx - 6 * k, cy)])  # cola
        pygame.draw.ellipse(s, BLANCO, (cx - 5 * k, cy - 4 * k, 6 * k, 4 * k))        # ala blanca
        texto(s, pygame.font.Font(None, max(10, int(11 * k))), "AMPAY TV", (cx, cy + 9 * k), AMARILLO, centro=True)


def _cielo(s, rect, arriba, abajo):
    x, y, w, h = rect
    for i in range(h):
        k = i / max(1, h - 1)
        s.fill(tuple(int(arriba[j] + (abajo[j] - arriba[j]) * k) for j in range(3)), (x, y + i, w, 1))


def final_contratado(s, f, t):
    """Final bueno: de espaldas, con el chaleco del canal, rumbo al Congreso. CONTINUARÁ..."""
    _cielo(s, (0, 0, config.ANCHO, 210), (255, 120, 80), (255, 210, 140))
    pygame.draw.circle(s, (255, 235, 160), (320, 150), 34)
    # el Congreso al fondo: edificio neoclásico con cúpula y bandera
    cx = 320
    s.fill((215, 200, 175), (cx - 120, 110, 240, 80))
    pygame.draw.polygon(s, (230, 215, 190), [(cx - 70, 110), (cx + 70, 110), (cx, 84)])
    pygame.draw.ellipse(s, (200, 185, 160), (cx - 26, 62, 52, 40))
    s.fill((200, 185, 160), (cx - 26, 82, 52, 30))
    for i in range(9):
        s.fill((245, 235, 215), (cx - 100 + i * 25, 116, 8, 70))
    s.fill((180, 165, 140), (cx - 120, 186, 240, 6))
    s.fill((90, 80, 70), (cx - 1, 40, 2, 26))
    ondea = int(2 * math.sin(t * 4))
    s.fill(ROJO, (cx + 1, 40 + ondea, 7, 10))
    s.fill(BLANCO, (cx + 8, 40 + ondea, 7, 10))
    s.fill(ROJO, (cx + 15, 40 + ondea, 7, 10))
    texto(s, f.titulo(14), "CONGRESO", (cx, 160), (120, 100, 80), centro=True)
    # la avenida en perspectiva
    s.fill((150, 175, 110), (0, 192, config.ANCHO, config.ALTO - 192))
    s.fill((190, 185, 170), (0, 192, config.ANCHO, 6))
    pygame.draw.polygon(s, (70, 70, 80), [(cx - 40, 192), (cx + 40, 192), (config.ANCHO + 140, config.ALTO),
                                          (-140, config.ALTO)])
    s.fill((120, 160, 90), (0, 192, cx - 40, 2))
    for i in range(6):
        k = ((t * 0.4 + i / 6) % 1)
        y = 194 + k * k * 170
        w = 2 + k * 10
        s.fill((240, 220, 120), (int(cx - w / 2), int(y), int(w), int(2 + k * 6)))
    # el urraco caminando hacia allá (se aleja de a pocos)
    escala = max(3.0, 5.0 - t * 0.12)
    urraco_espalda(s, cx - 70, 340 - min(40, t * 3), int(escala), True, t * 6)
    # CONTINUARÁ...
    if t > 1.0:
        txt = "CONTINUARÁ..."[:int((t - 1.0) * 10)]
        texto(s, f.titulo(34), txt, (418, 268), AMARILLO, borde=TINTA, ancho_borde=3)
    texto(s, f.titulo(22), "EL URRACO OFICIAL DE AMPAY TV", (320, 8), BLANCO, borde=TINTA, centro=True, ancho_borde=2)


def final_sin_chamba(s, f, t):
    """No llenó la barra: imagen partida en 3 (sale del canal / vende periódicos / mira a Magoly desde el Tambito)."""
    s.fill(TINTA)
    texto(s, f.titulo(24), "NO CONSEGUISTE LA CHAMBA", (320, 6), ROJO, borde=BLANCO, centro=True, ancho_borde=1)
    paneles = [pygame.Rect(10 + i * 210, 40, 200, 270) for i in range(3)]
    pies = ["Sales del canal con tu cajita...", "Ahora vendes el Ujú! en la esquina", "Y ves a Magoly desde el Tambito"]
    for i, r in enumerate(paneles):
        if t < i * 0.8:                                           # aparecen de a uno
            continue
        sub = s.subsurface(r)
        [_panel_canal, _panel_periodicos, _panel_tambito][i](sub, f, t)
        pygame.draw.rect(s, BLANCO, r, 3)
        texto(s, f.chica(), pies[i], (r.centerx, r.bottom + 6), BLANCO, centro=True)


def _panel_canal(s, f, t):
    _cielo(s, (0, 0, 200, 150), (120, 160, 210), (180, 210, 235))
    s.fill((60, 60, 75), (20, 30, 160, 150))                     # el canal
    s.fill(ROSA, (40, 44, 120, 26))
    texto(s, f.titulo(18), "AMPAY TV", (100, 46), AMARILLO, borde=TINTA, centro=True)
    for vx in range(32, 170, 26):
        s.fill((140, 170, 200), (vx, 84, 14, 12))
    s.fill((30, 30, 40), (80, 130, 40, 50))                      # puerta
    s.fill((150, 145, 140), (0, 180, 200, 90))
    urraco_espalda(s, 100, 262, 3, False)
    s.fill((180, 140, 90), (118, 222, 26, 18))                   # la cajita con sus cosas, bajo el brazo
    s.fill((150, 110, 70), (118, 222, 26, 3))


def _panel_periodicos(s, f, t):
    _cielo(s, (0, 0, 200, 120), (150, 190, 230), (200, 220, 240))
    s.fill((190, 185, 175), (0, 120, 200, 150))
    s.fill((30, 110, 60), (20, 120, 160, 90))                    # puesto de diarios
    s.fill(AMARILLO, (14, 112, 172, 14))
    for i, nombre in enumerate(("UJÚ!", "TROMBA", "POPU")):
        s.fill(BLANCO, (28 + i * 52, 140, 44, 54))
        s.fill(ROJO, (28 + i * 52, 140, 44, 12))
        texto(s, f.chica(), nombre, (50 + i * 52, 141), AMARILLO, centro=True)
        s.fill((120, 120, 120), (32 + i * 52, 158, 36, 26))
    c = pygame.Surface((30, 40), pygame.SRCALPHA)                # el ex aspirante, de frente, con un diario en alto
    dibujar_persona(c, 15, 38, PIELES[1], (20, 20, 20), (60, 90, 60), (40, 40, 60), (0, 1), "gorra")
    c.fill(BLANCO, (19, 12, 9, 10))
    c.fill(ROJO, (19, 12, 9, 3))
    s.blit(pygame.transform.scale(c, (90, 120)), (56, 140))
    if int(t * 2) % 2:
        burbuja(s, f, 140, 150, "¡Ujú! ¡Ujú! ¡A sol!")


def _panel_tambito(s, f, t):
    s.fill((235, 235, 225))                                      # tienda de barrio por dentro
    s.fill((200, 40, 40), (0, 0, 200, 22))
    texto(s, f.titulo(16), "EL TAMBITO", (100, 2), BLANCO, centro=True)
    for y in (40, 70, 100):                                      # anaqueles
        s.fill((150, 110, 70), (6, y + 18, 60, 3))
        for i in range(5):
            s.fill([ROSA, AMARILLO, VERDE, CIAN, NARANJA][(i + y) % 5], (8 + i * 11, y + 4, 9, 14))
    s.fill((40, 40, 40), (90, 34, 100, 66))                      # la tele en la pared
    s.fill((120, 170, 230), (95, 39, 90, 56))
    conductora(s, 120, 44, t, True, 1)
    s.fill(ROSA, (95, 84, 90, 11))
    texto(s, f.chica(), "AMPAY TV ¡EN VIVO!", (140, 84), AMARILLO, centro=True)
    s.fill((170, 120, 80), (0, 200, 200, 70))                    # mostrador
    s.fill((140, 95, 60), (0, 200, 200, 5))
    urraco_espalda(s, 120, 236, 3, False)                        # de espaldas, mirando la tele
    s.fill((170, 120, 80), (0, 206, 200, 64))
    s.fill((200, 40, 40), (100, 206, 44, 18))                    # polo del uniforme asomando
    texto(s, f.chica(), "suspiro...", (40, 180), (110, 110, 110))


def final_carceleta(s, f, t):
    """Final muy malo: en la carceleta llega una carta del canal: lo felicitan... pero no lo contratan."""
    s.fill((70, 70, 80))
    s.fill((95, 95, 105), (0, 0, 300, 360))                      # la celda
    s.fill((60, 60, 66), (0, 290, 300, 70))
    s.fill((150, 130, 100), (20, 250, 90, 14))                   # banca
    urraco_espalda(s, 150, 300, 4, False)
    for x in range(10, 300, 26):                                 # rejas
        s.fill((40, 40, 46), (x, 0, 6, 360))
        s.fill((120, 120, 130), (x + 1, 0, 1, 360))
    s.fill((40, 40, 46), (0, 120, 300, 6))
    texto(s, f.titulo(22), "CARCELETA", (150, 20), AMARILLO, borde=TINTA, centro=True, ancho_borde=2)
    # la carta del canal (sube despacio)
    y = max(20, 360 - int(t * 260))
    caja(s, (316, y, 312, 300), (250, 246, 230), TINTA, 3, 2)
    s.fill(ROSA, (318, y + 2, 308, 30))
    texto(s, f.titulo(18), "AMPAY TV", (472, y + 6), AMARILLO, borde=TINTA, centro=True)
    parrafo(s, f.get("arialbd.ttf", 12),
            "Estimado aspirante a urraco:\n\nEl canal le felicita por el trabajo realizado durante sus días de prueba. "
            "Sus fotos dieron mucho que hablar.\n\nSin embargo, lamentamos informarle que no podemos contratar a "
            "alguien que está en cana.\n\nÁnimo y suerte en su nueva etapa.", 330, y + 42, 286, TINTA, 15)
    texto(s, f.get("arialbd.ttf", 12), "Atentamente, Magoly", (330, y + 262), (120, 40, 80))
    texto(s, f.chica(), "P.D.: devuelva la cámara.", (330, y + 280), (110, 110, 110))


__all__ = ["Portada", "Tutorial", "InicioDia", "Calle", "Edicion", "AlAire", "Final", "Partida", "CIAN"]
