"""Escenas del juego: portada, tutorial, inicio del día, calle, sala de edición, al aire y final."""
import math
import random

import pygame

from . import config, filtros, noticias, packs
from .datos import (CORTOS, DIARIO_CERO, FAMOSOS, PERSONAJES, LUGARES, ROSA, AMARILLO, VERDE, NARANJA, CIAN,
                    MORADO, ROJO, TINTA, BLANCO, PIELES)
from .foto import evaluar
from .mundo import Mundo
from .partida import Partida
from .sprites import (Particulas, burbuja, conductora, dibujar_famoso, dibujar_mundo, dibujar_persona, logo, texto,
                      urraco)
from .video import VideoCarceleta

GRIS = (110, 104, 120)
ALTO_BARRA_RATING = 28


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
        return self.clic(e)


FONDOS_GIMP = {ROSA: "fondo_rosa", (40, 20, 60): "fondo_morado", (255, 200, 0): "fondo_amarillo",
               (60, 60, 70): "fondo_gris"}                     # color de base → baldosa hecha en GIMP


def fondo_chicha(s, t, c1=ROSA, c2=(255, 90, 160), paso=40):
    baldosa = packs.gimp(FONDOS_GIMP.get(tuple(c1), ""))
    if baldosa is not None:                                    # baldosa de GIMP que se desliza igual que las franjas
        bw, bh = baldosa.get_size()
        off = int(t * 30) % bw
        for y in range(0, config.ALTO, bh):
            for x in range(-bw, config.ANCHO, bw):
                s.blit(baldosa, (x + off, y))
        return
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


def barra_rating(s, f, x, y, ancho, rating, valor_barra):
    meta = config.META_RATING
    progreso = max(0.0, min(1.0, valor_barra / meta))
    caja(s, (x, y, ancho, ALTO_BARRA_RATING), TINTA, ROSA, 6, 2)
    fuente = f.media()
    texto(s, fuente, "RATING ACUMULADO", (x + 8, y + 3), CIAN)
    cuenta = f"{rating:.1f} / {meta:.0f} pts"
    texto(s, fuente, cuenta, (x + ancho - 8 - fuente.size(cuenta)[0], y + 3), BLANCO)
    ancho_barra = ancho - 16
    s.fill(BLANCO, (x + 8, y + 18, ancho_barra, 7))
    s.fill(VERDE, (x + 8, y + 18, round(ancho_barra * progreso), 7))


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
        base = packs.gimp("boton")
        if base is not None:                                   # botón de GIMP teñido del color del botón
            pygame.draw.rect(s, TINTA, self.rect.move(2, 2), border_radius=6)
            img = packs.nueve(base, r.w, r.h, 8)
            color = self.color if (sobre or activo) else tuple(int(c * 0.7) for c in self.color)
            img.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MULT)
            s.blit(img, r)
            if activo:
                pygame.draw.rect(s, BLANCO, r, 2, border_radius=6)
            texto(s, f.media(), self.txt, (r.centerx, r.centery - 7), self.color_txt, centro=True)
            return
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
        # desfile: pasan todos los personajes
        s.fill((70, 70, 78), (0, 300, config.ANCHO, 30))
        for x in range(0, config.ANCHO, 28):
            s.fill((240, 220, 120), (x - int(self.t * 40) % 28, 328, 14, 2))
        sep = 76
        n = len(self.desfile)
        for i in range(n):
            x = (i * sep + self.t * 36) % (n * sep) - 30
            if x < -40 or x > config.ANCHO + 40:
                continue
            alto = 333 if i % 2 == 0 else 345                  # nombres bajo la pista, a dos alturas
            fam = self.desfile[i]
            dibujar_famoso(s, fam, x, 322, (1, 0), self.t * 8 + i, True, alerta=True)
            texto(s, self.f.chica(), fam.nombre, (x, alto), AMARILLO, borde=TINTA, centro=True)
        if int(self.t * 2) % 2 == 0:
            texto(s, self.f.titulo(20), "CLIC PARA EMPEZAR", (320, 252), AMARILLO, borde=TINTA, centro=True,
                  ancho_borde=2)


# ======================================================================= tutorial
PAGINAS = [
    "¡Así que quieres ser mi URRACO! Soy Magoly. Te pongo a prueba 3 días: hoy el barrio, mañana la playa y el "
    "último día, ¡Nochebuena! Si llenas la barra de RATING, la chamba es tuya.",
    "Mueve el MOUSE: es tu cámara. CLIC para tomar la foto y RUEDA para el zoom. Tienes solo 3 fotos por día.",
    "Todo es chisme: pesca a un famoso con ALGO al lado. Otro famoso, un carrito, un perrito, un grupito de chicas "
    "o de musculosos... ¡Mira el AMPAYÓMETRO antes de disparar!",
    "En el canal eliges el titular: LA VERDAD, EXAGERADO o INVENTADO. Más exagerado = más rating... y más riesgo. "
    "Dos denuncias y terminas en la CARCELETA.",
    "Y ojo: tres personas hacen un tigre. Si la tele, el diario y la calle repiten tu chisme exagerado, se vuelve "
    "un TIGRE que se come al famoso. ¡A chambear, aspirante!",
]


class Tutorial(Escena):
    def __init__(self, app):
        super().__init__(app)
        self.pagina = 0

    SALTAR = pygame.Rect(540, 296, 80, 22)

    def evento(self, e):
        if self.clic(e) and self.SALTAR.collidepoint(self.app.raton):
            self.app.nueva_partida()
        elif self.continuar(e):
            self.app.son.tocar("pop")
            self.pagina += 1
            if self.pagina >= len(PAGINAS):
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
        texto(s, self.f.media(), "clic: seguir", (380, 300), BLANCO, centro=True)
        encima = self.SALTAR.collidepoint(self.app.raton)
        caja(s, self.SALTAR, AMARILLO if encima else GRIS, BLANCO, 5, 1)
        fuente = self.f.media()
        texto(s, fuente, "SALTAR »", (self.SALTAR.centerx, self.SALTAR.centery - fuente.get_height() // 2), TINTA,
              centro=True)


# ======================================================================= inicio de cada día
class InicioDia(Escena):
    def __init__(self, app, rating_antes=0.0):
        super().__init__(app)
        p = app.partida
        self.rating_antes = rating_antes
        em = p.historial[-1] if p.historial else None
        self.portada = em.portada if em else None
        self.foto = app.ultima_foto if em else None
        self.tigre = em.tigre if em else None              # lo que el chisme de ayer le hizo al famoso
        # Sem05: la foto de ayer circula por WhatsApp; cada reenvío la vuelve a comprimir en JPEG
        self.wsp, self.reenvios = None, 0
        if em is not None and self.foto is not None and em.foto is not None and em.foto.tipo == "chisme":
            self.reenvios = {"suave": 2, "picante": 6, "bomba": 10}[em.tono]     # lo exagerado se reenvía más
            img = filtros.reenviar(self.foto, self.reenvios, config.CALIDAD_WHATSAPP)
            k = config.ZOOMS[0][0] / img.get_width()           # a tamaño real (124 px), como la tomó el urraco
            self.wsp = pygame.transform.scale(img, (config.ZOOMS[0][0], round(img.get_height() * k)))
        self.elenco = list(p.elenco)
        self.perseguidos = p.perseguidos
        app.son.tocar("jingle", 0.6)

    def evento(self, e):
        if self.t > 0.6 and self.continuar(e):
            self.app.cambiar(Calle(self.app))

    def dibujar_whatsapp(self, s, x, y):
        """Celular con el grupo de las tías: la foto reenviada N veces (cada reenvío la vuelve a comprimir en JPEG)."""
        w, h = self.wsp.get_width() + 10, self.wsp.get_height() + 128
        caja(s, (x, y, w, h), (30, 30, 34), (90, 90, 96), 10, 2)
        s.fill((230, 222, 210), (x + 5, y + 12, w - 10, h - 24))
        s.fill((30, 110, 90), (x + 5, y + 12, w - 10, 22))
        texto(s, self.f.chica(), "Tías del barrio", (x + 9, y + 13), BLANCO)
        texto(s, self.f.chica(), "37 participantes", (x + 9, y + 23), (190, 230, 210))
        texto(s, self.f.chica(), "Reenviado muchas veces", (x + 9, y + 40), (110, 110, 110))
        s.fill(BLANCO, (x + 5, y + 52, w - 10, self.wsp.get_height() + 30))
        s.blit(self.wsp, (x + 5, y + 54))
        yy = y + 58 + self.wsp.get_height()
        texto(s, self.f.chica(), "¡¡pásalo!!", (x + 9, yy), TINTA)
        texto(s, self.f.chica(), f"x{self.reenvios} reenvíos", (x + 9, yy + 10), ROJO)
        calidad = max(5, config.CALIDAD_WHATSAPP - 4 * (self.reenvios - 1))       # igual que filtros.reenviar_arr
        texto(s, self.f.chica(), f"JPEG calidad {calidad}", (x + 9, y + h - 24), (90, 90, 90))

    def dibujar(self, s):
        fondo_chicha(s, self.t, (255, 200, 0), (255, 220, 60))
        p = self.app.partida
        cx = 124 if self.wsp is not None else 180                    # centro de la columna izquierda
        dy = 0 if self.tigre else 24                                 # sin tigre hay menos texto: baja un poco
        texto(s, self.f.titulo(46), f"DÍA {p.dia}", (cx, 14 + dy), ROSA, borde=TINTA, centro=True, ancho_borde=3)
        texto(s, self.f.titulo(20), p.mapa.nombre.upper(), (cx, 66 + dy), TINTA, centro=True)
        # el elenco de hoy, en muñequitos
        ancho = 224 if self.wsp is not None else 320
        sep = ancho / max(1, len(self.elenco))
        x0 = cx - ancho / 2 + sep / 2
        recuadro_elenco = pygame.Rect(int(cx - ancho / 2 - 6), 112 + dy, ancho + 12, 104)
        caja(s, recuadro_elenco, (255, 240, 200), TINTA, 6, 2)
        texto(s, self.f.chica(), "HOY SALEN", (cx, 115 + dy), TINTA, centro=True)
        if packs.activo():
            packs.fijar_dia(list(self.elenco) + ["peluchon", "yiyi"])   # mismos sprites que tendrán en la calle
        for k, fid in enumerate(self.elenco):
            x = int(x0 + k * sep)
            if packs.activo():                                        # sprite de 32×48 a 1,6x
                mini = pygame.Surface((32, 48), pygame.SRCALPHA)
                dibujar_famoso(mini, FAMOSOS[fid], 16, 43, (0, 1), 0, False)
                s.blit(pygame.transform.scale(mini, (51, 77)), (x - 25, 124 + dy))
            else:
                mini = pygame.Surface((36, 44), pygame.SRCALPHA)      # muñequito al doble de tamaño
                dibujar_famoso(mini, FAMOSOS[fid], 15, 41, (0, 1), 0, False)
                s.blit(pygame.transform.scale(mini, (72, 88)), (x - 32, 112 + dy))
            texto(s, self.f.chica(), CORTOS[fid], (x, 202 + dy), ROJO if fid in self.perseguidos else TINTA,
                  centro=True)
        y_clic = 322
        borde_clic = 2
        y_rating = (recuadro_elenco.bottom + y_clic - borde_clic - ALTO_BARRA_RATING) // 2
        # el tigre de ayer: lo que tu chisme exagerado le hizo al famoso
        if self.tigre:
            y = 224
            recuadro_tigre = pygame.Rect(recuadro_elenco.x, y, recuadro_elenco.width, 62)
            caja(s, recuadro_tigre, TINTA, ROJO, 6, 2)
            y_rating = recuadro_tigre.bottom + 5
            quien = " y ".join(FAMOSOS[f].corto for f in self.tigre.famosos)
            texto(s, self.f.titulo(14), f"EL TIGRE: {quien.upper()}", (int(cx - ancho / 2 + 2), y + 4), ROJO)
            parrafo(s, self.f.chica(), self.tigre.consecuencia + " Hoy la calle le grita en la cara.",
                    int(cx - ancho / 2 + 2), y + 24, ancho - 4, BLANCO)
        if self.portada:
            dibujar_portada(s, self.f, 372, 14, self.portada, self.foto, escala=1)
        else:
            caja(s, (372, 30, 240, 280), BLANCO, TINTA, 4, 2)
            texto(s, self.f.titulo(30), DIARIO_CERO.upper(), (492, 50), ROJO, borde=TINTA, centro=True)
            parrafo(s, self.f.media(), "Hoy no hay portada... ¡porque todavía no tomaste ninguna foto! Sal a la calle "
                    "y consigue el primer chisme.", 388, 110, 210, TINTA)
        if self.wsp is not None:                                     # el celular encima del borde del diario
            self.dibujar_whatsapp(s, 244, (config.ALTO - self.wsp.get_height() - 128) // 2)
        avance = min(1.0, self.t / 0.55)
        valor = self.rating_antes + (p.rating - self.rating_antes) * avance
        barra_rating(s, self.f, recuadro_elenco.x, y_rating, recuadro_elenco.width, p.rating, valor)
        if self.t > 0.6 and int(self.t * 2) % 2 == 0:
            texto(s, self.f.titulo(18), "CLIC: ¡A LA CALLE!", (cx, y_clic), ROSA, borde=TINTA, centro=True,
                  ancho_borde=borde_clic)


def dibujar_portada(s, f, x, y, portada, foto_surf, escala=1):
    diario, grande, bajada = portada
    w, h = 248, 332
    caja(s, (x, y, w, h), BLANCO, TINTA, 2, 2)
    s.fill(ROJO, (x + 2, y + 2, w - 4, 52))
    tam = 40
    while tam > 18 and f.titulo(tam).size(diario)[0] > w - 100:      # el lema ocupa los últimos ~80 px
        tam -= 2
    alto = f.titulo(tam).get_height()
    texto(s, f.titulo(tam), diario, (x + 10, y + 2 + max(0, (48 - alto) // 2)), AMARILLO, borde=TINTA,
          ancho_borde=2)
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
        self.part = Particulas()
        self.fin = False
        self.noche = 0.0
        app.son.musica_on(0.3)

    @property
    def visor(self):
        w, h = config.ZOOMS[self.zoom]
        mx, my = self.app.raton
        x = max(0, min(config.ANCHO - w, mx - w // 2))
        y = max(0, min(config.ALTO_CALLE - h, my - h // 2))
        return (x, y, w, h)

    def evento(self, e):
        if e.type == pygame.MOUSEWHEEL:
            self.zoom = max(0, min(len(config.ZOOMS) - 1, self.zoom + (1 if e.y > 0 else -1)))
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button in (4, 5):
            self.zoom = max(0, min(len(config.ZOOMS) - 1, self.zoom + (1 if e.button == 4 else -1)))
        elif self.clic(e):
            if self.boton_canal().collidepoint(self.app.raton):
                if self.fotos:
                    self.fin = True
            elif self.app.raton[1] < config.ALTO_CALLE:
                self.disparar()
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 3:
            self.zoom = (self.zoom + 1) % len(config.ZOOMS)

    def boton_canal(self):
        if packs.gimp("hud_franja") is not None:              # HUD de GIMP: a la derecha de los rollos, centrado
            return pygame.Rect(356, config.ALTO_CALLE + 22, 62, 24)
        return pygame.Rect(286, config.ALTO_CALLE + 34, 60, 24)

    def disparar(self):
        if len(self.fotos) >= config.FOTOS_POR_DIA:
            mx, my = self.app.raton
            self.part.agregar(mx, my - 20, "texto", texto="¡Rollo lleno! Ve al canal", color=NARANJA)
            self.app.son.tocar("zumbido", 0.5)
            return
        m = self.mundo
        rect = self.visor
        foto = evaluar(rect, m.entidades, m.hora, m.obstaculos(), m.mapa.lugares)
        img = self.lienzo.subsurface(rect).copy()
        if m.grabando and m.grabando in foto.famosos:
            foto.robada = True                             # el programa rival ya lo estaba grabando
            foto.motivos.append("- ¡ya lo grabó Peluchón!")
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

    def actualizar(self, dt):
        super().actualizar(dt)
        m = self.mundo
        if self.fin or m.terminado:
            self.app.cambiar(Edicion(self.app, self.fotos))
            return
        m.actualizar(dt, self.visor)
        self.previa = evaluar(self.visor, m.entidades, m.hora, m.obstaculos(), m.mapa.lugares)
        if m.grabando and m.grabando in self.previa.famosos:
            self.previa.robada = True
        for ev in m.eventos:
            tipo = ev[0]
            if tipo == "combi":
                self.app.son.tocar("bocina", 0.5)
            elif tipo == "rival":
                self.app.son.tocar("trombon", 0.4)
                pe = m.especiales["peluchon"]
                self.part.agregar(pe.x, pe.y - 26 - config.CUERPO_H, "texto", texto="¡PELUCHÓN LO ESTÁ GRABANDO!", color=CIAN)
        m.eventos.clear()
        self.part.actualizar(dt)
        self.flash = max(0.0, self.flash - dt)
        self.temblor = max(0.0, self.temblor - dt)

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
        if self.app.partida.dia == 1:
            self.dibujar_pistas(s)

    def dibujar_etiquetas(self, s):
        m = self.mundo
        puestos = []                                     # rectángulos ya usados: los nombres no se enciman
        etiquetas = []
        for f in m.famosos.values():
            if f.visible:
                etiquetas.append((f, f.datos["famoso"].nombre, ROJO if f.datos["tigre"] else AMARILLO))
        for e in m.especiales.values():
            if e.visible and e.id != "yiyi":
                nombre = "Peluchón y Yiyí" if e.id == "peluchon" else e.datos["famoso"].nombre
                etiquetas.append((e, nombre, (255, 170, 210)))
        for p, nombre, color in sorted(etiquetas, key=lambda e: -e[0].y):
            img = self.f.chica().render(nombre, True, color)
            w = img.get_width()
            x = int(p.x + (5 if p.id == "peluchon" else 0))
            r = pygame.Rect(int(x - w / 2 - 2), int(p.y - (44 if p.datos.get("tigre") else 37) - (config.CUERPO_H - 24)), w + 4, 10)
            r.x = max(0, min(config.ANCHO - r.w, r.x))
            while r.collidelist(puestos) >= 0:
                r.y -= 11
            puestos.append(r)
            fondo = pygame.Surface(r.size, pygame.SRCALPHA)
            fondo.fill((20, 16, 28, 170))
            s.blit(fondo, r.topleft)
            s.blit(img, (r.x + 2, r.y - 1))
        for e in m.entidades:
            if e.burbuja and e.visible:
                col = ROJO if e.tipo == "extra" else TINTA            # la calle gritándole al famoso del tigre
                extra_alto = config.CUERPO_H - 24                    # 0 con el arte por código, 10 con los packs
                alto = (40 if e.tipo in ("famoso", "especial") else (36 if e.tipo == "carrito" else 28)) + extra_alto
                burbuja(s, self.f, int(e.x), int(e.y) - alto, e.burbuja[0], col)
        if m.combi:
            c = m.combi
            burbuja(s, self.f, int(c["x"]) + 33, int(c["y"]) - 2, c["frase"], TINTA, AMARILLO)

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
        etiqueta = f"{jug} %"
        if p and p.situacion:
            etiqueta += "  " + SITUACION_CORTA[p.situacion]
        texto(s, self.f.chica(), etiqueta, (px + 4, py + 23), col)
        if p:
            motivos = p.motivos + (["- ¡ya lo graba Peluchón!"] if p.robada else [])
            for i, mot in enumerate(motivos[:2]):
                texto(s, self.f.chica(), mot[:23], (px + 4, py + 34 + i * 10), VERDE if mot.startswith("+") else
                      (255, 120, 120))

    def dibujar_hud(self, s):
        p = self.app.partida
        m = self.mundo
        y0 = config.ALTO_CALLE
        franja = packs.gimp("hud_franja")
        if franja is not None:                                 # franja del HUD hecha en GIMP
            s.blit(franja, (0, y0))
        else:
            s.fill(TINTA, (0, y0, config.ANCHO, config.ALTO - y0))
            pygame.draw.line(s, ROSA, (0, y0), (config.ANCHO, y0), 2)
        # día y hora
        minutos = int(16 * 60 + m.hora * 540) % (24 * 60)
        texto(s, self.f.media(), f"DÍA {p.dia}/{config.DIAS}", (8, y0 + 6), BLANCO)
        texto(s, self.f.media(), f"{minutos // 60:02d}:{minutos % 60:02d}", (8, y0 + 22), AMARILLO)
        pygame.draw.circle(s, (240, 240, 200) if self.noche > 0.5 else AMARILLO, (62, y0 + 29), 5)
        if self.noche > 0.5:
            pygame.draw.circle(s, TINTA, (64, y0 + 27), 4)
        avance = min(1.0, m.tiempo / config.DURACION_DIA)            # se llena de izquierda a derecha
        s.fill((60, 50, 70), (8, y0 + 42, 100, 6))
        s.fill(ROSA, (8, y0 + 42, int(100 * avance), 6))
        # rating y riesgo
        x = 122
        texto(s, self.f.chica(), f"RATING {p.rating:.1f}/{config.META_RATING:.0f}", (x, y0 + 4), BLANCO)
        pygame.draw.rect(s, BLANCO, (x, y0 + 15, 150, 9), 1)
        s.fill(VERDE, (x + 1, y0 + 16, int(148 * min(1, p.rating / config.META_RATING)), 7))
        texto(s, self.f.chica(), f"RIESGO {p.riesgo:.0f}/{config.RIESGO_DENUNCIA}", (x, y0 + 32), BLANCO)
        pygame.draw.rect(s, BLANCO, (x, y0 + 43, 150, 9), 1)
        s.fill(NARANJA, (x + 1, y0 + 44, int(148 * min(1, p.riesgo / config.RIESGO_DENUNCIA)), 7))
        # rollo y botón para ir al canal
        x = 290
        texto(s, self.f.chica(), "ROLLO", (x, y0 + 4), BLANCO)
        for i in range(config.FOTOS_POR_DIA):
            libre = i >= len(self.fotos)
            icono = packs.gimp("rollo_libre" if libre else "rollo_usado")
            if icono is not None:                              # rollos de GIMP, centrados en la franja
                s.blit(icono, (x + i * 21, y0 + (config.ALTO - y0 - icono.get_height()) // 2 + 4))
                continue
            s.fill(AMARILLO if libre else (70, 60, 80), (x + i * 14, y0 + 16, 11, 15))
            pygame.draw.rect(s, BLANCO, (x + i * 14, y0 + 16, 11, 15), 1)
        if self.fotos:
            r = self.boton_canal()
            encima = r.collidepoint(self.app.raton)
            if len(self.fotos) >= config.FOTOS_POR_DIA:          # rollo lleno: que se note, parpadeando
                col = ROSA if int(self.t * 4) % 2 == 0 else AMARILLO
            else:
                col = AMARILLO if encima else (120, 110, 130)
            caja(s, r, col, BLANCO, 4, 2)
            texto(s, self.f.chica(), "¡AL CANAL!", (r.centerx, r.y + 6), TINTA, centro=True)
        # denuncias
        x = 432 if packs.gimp("hud_franja") is not None else 372
        texto(s, self.f.chica(), "DENUNCIAS", (x, y0 + 4), BLANCO)
        for i in range(config.MAX_DENUNCIAS):
            c = ROJO if i < p.denuncias else (70, 60, 80)
            xx = x + i * 30
            icono = packs.gimp("carta_on" if i < p.denuncias else "carta_off")
            if icono is not None:                              # carta notarial hecha en GIMP
                s.blit(icono, (xx, y0 + 16))
                continue
            s.fill(c, (xx, y0 + 16, 22, 28))                      # cartas notariales
            pygame.draw.rect(s, BLANCO, (xx, y0 + 16, 22, 28), 1)
            for k in range(4):
                s.fill(BLANCO, (xx + 4, y0 + 22 + k * 5, 14, 1))
        texto(s, self.f.chica(), f"{config.MAX_DENUNCIAS} = carceleta", (x, y0 + 47), (200, 200, 200))
        logo(s, self.f, 548, y0 + 10, 20, self.t)

    def dibujar_pistas(self, s):
        t = self.mundo.tiempo
        pistas = [(0, 8, "Mueve el mouse: ¡es tu cámara! Rueda = zoom"),
                  (8, 20, "Pesca a un famoso con algo al lado: otro famoso, un carrito, el perro..."),
                  (20, 32, "...o junto a las chicas (ellos) o los musculosos (ellas). ¡Mira el Ampayómetro!"),
                  (32, 46, "Si Peluchón ya lo está grabando, tu foto vale la mitad")]
        for t0, t1, txt in pistas:
            if t0 <= t < t1:
                img = self.f.media().render(txt, True, BLANCO)
                x = config.ANCHO // 2 - img.get_width() // 2
                caja(s, (x - 6, 278, img.get_width() + 12, 18), (20, 16, 28), ROSA, 5, 1)
                s.blit(img, (x, 279))


SITUACION_CORTA = {"pareja": "PAREJA", "carrito": "CARRITO", "perro": "PERRITO", "chicas": "CHICAS",
                   "musculosos": "MÚSCULOS", "solo": "solito"}


def _dentro(e, rect):
    x, y, w, h = rect
    return x <= e.x <= x + w and y <= e.y - config.CUERPO_H * 0.4 <= y + h


# ======================================================================= sala de edición
class Edicion(Escena):
    COLORES_TONO = {"suave": CIAN, "picante": NARANJA, "bomba": ROSA}

    def __init__(self, app, fotos):
        super().__init__(app)
        self.fotos = fotos
        self.sel = max(range(len(fotos)), key=lambda i: fotos[i][0].jugosidad) if fotos else None
        self.tono = "picante"
        self.botones_foto = [Boton((24 + i * 202, 40, 188, 132), "") for i in range(len(fotos))]
        self.botones_tono = {t: pygame.Rect(24, 258 + i * 32, 404, 28) for i, t in enumerate(config.TONOS)}
        self.boton_aire = Boton((440, 300, 176, 40), "¡AL AIRE!", ROJO, BLANCO)
        self.miniaturas = [self._mini(img) for _, img in fotos]
        self.app.son.musica_on(0.3, "edicion")                  # música propia de la sala de edición

    def _mini(self, img):
        w, h = img.get_size()
        k = min(180 / w, 92 / h)
        return pygame.transform.scale(filtros.tv(img, 3), (int(w * k), int(h * k)))

    def foto_sel(self):
        return self.fotos[self.sel][0] if self.sel is not None else None

    def titular(self, tono):
        """El titular de cada tono para la foto elegida (el mismo que sale al aire)."""
        foto = self.foto_sel()
        if foto is None:
            return "Las palomas de la plaza (relleno)"
        return noticias.titular(foto, tono, random.Random(hash((self.sel, tono, self.app.partida.dia)) & 0xFFFF))

    def evento(self, e):
        raton = self.app.raton
        for i, b in enumerate(self.botones_foto):
            if b.pulsado(e, raton):
                self.sel = i
                self.app.son.tocar("pop")
        for t, r in self.botones_tono.items():
            if self.clic(e) and r.collidepoint(raton):
                self.tono = t
                self.app.son.tocar("pop")
        if self.boton_aire.pulsado(e, raton):
            self.emitir()

    def emitir(self):
        p = self.app.partida
        antes = p.rating
        foto = self.foto_sel()
        img = self.fotos[self.sel][1] if self.sel is not None else None
        em = p.emitir(foto, self.tono, self.titular(self.tono))
        self.app.ultima_foto = img
        self.app.cambiar(AlAire(self.app, em, img, antes))

    def dibujar(self, s):
        fondo_chicha(s, self.t, (40, 20, 60), (50, 28, 72))
        texto(s, self.f.titulo(22), "SALA DE EDICIÓN", (24, 6), AMARILLO, borde=TINTA, ancho_borde=2)
        texto(s, self.f.media(), "Elige una foto y un titular", (218, 14), BLANCO)
        rating = self.app.partida.rating
        barra_rating(s, self.f, 380, 5, 236, rating, rating)
        raton = self.app.raton
        if not self.fotos:
            caja(s, (24, 40, 592, 132), (60, 40, 80), GRIS)
            parrafo(s, self.f.get("arialbd.ttf", 16), "No tomaste ninguna foto... Toca pasar RELLENO: el video de "
                    "las palomas de la plaza. El público se va a aburrir.", 44, 70, 550, BLANCO, 22)
        for i, ((foto, _), b) in enumerate(zip(self.fotos, self.botones_foto)):
            activo = i == self.sel
            caja(s, b.rect, (255, 90, 160) if activo else (60, 40, 80), BLANCO if activo else GRIS, 6, 3 if activo else 1)
            mini = self.miniaturas[i]
            s.blit(mini, (b.rect.centerx - mini.get_width() // 2, b.rect.y + 6))
            yy = b.rect.y + 102
            jug = foto.jugosidad
            pygame.draw.rect(s, BLANCO, (b.rect.x + 8, yy, 110, 8), 1)
            s.fill(ROSA if jug >= 50 else AMARILLO if jug >= 20 else GRIS, (b.rect.x + 9, yy + 1, int(108 * jug / 100), 6))
            texto(s, self.f.media(), f"{jug}", (b.rect.x + 124, yy - 3), BLANCO, borde=TINTA)
            if foto.arruinada:
                texto(s, self.f.chica(), foto.arruinada, (b.rect.x + 8, yy + 12), (255, 120, 120), borde=TINTA)
            elif foto.situacion:
                texto(s, self.f.chica(), "chisme: " + SITUACION_CORTA[foto.situacion], (b.rect.x + 8, yy + 12),
                      AMARILLO, borde=TINTA)
            if foto.robada:
                texto(s, self.f.chica(), "¡lo grabó Peluchón! (x0.5)", (b.rect.x + 10, b.rect.y + 8), CIAN, borde=TINTA)
        # detalle de la foto elegida
        foto = self.foto_sel()
        caja(s, (24, 180, 592, 58), TINTA, AMARILLO, 6, 1)
        if foto:
            quien = " + ".join(FAMOSOS[x].nombre for x in foto.famosos) or "nadie famoso"
            texto(s, self.f.media(), quien, (34, 186), AMARILLO)
            for k, mot in enumerate(foto.motivos[:3]):
                texto(s, self.f.chica(), mot[:40], (34, 204 + k * 11), VERDE if mot.startswith("+") else (255, 120, 120))
            ganancia, riesgo = self.app.partida.calcular(foto, self.tono)
            tigre = noticias.tigre(foto, self.tono)
            if tigre:
                parrafo(s, self.f.chica(), "EL TIGRE: " + tigre, 330, 188, 276, (255, 140, 140))
            elif foto.tipo == "chisme":
                parrafo(s, self.f.chica(), "La verdad no le hace daño a nadie... pero rinde menos.", 330, 188, 276, VERDE)
        # los tres titulares
        texto(s, self.f.chica(), "ELIGE EL TITULAR:", (24, 245), BLANCO)
        for t, r in self.botones_tono.items():
            activo = t == self.tono
            encima = r.collidepoint(raton)
            col = self.COLORES_TONO[t]
            caja(s, r, AMARILLO if activo else ((80, 60, 100) if encima else (55, 38, 72)), BLANCO if activo else col, 5,
                 2 if activo else 1)
            etiqueta = pygame.Rect(r.x + 3, r.y + 3, 84, r.h - 6)
            caja(s, etiqueta, col, None, 4)
            texto(s, self.f.chica(), config.NOMBRE_TONO[t], (etiqueta.centerx, etiqueta.y + 5), TINTA, centro=True)
            tit = self.titular(t)
            fuente = self.f.chica()
            while fuente.size(tit)[0] > r.w - 100 and len(tit) > 10:
                tit = tit[:-4] + "..."
            texto(s, fuente, tit, (r.x + 94, r.y + 8), TINTA if activo else BLANCO)
        ganancia, riesgo = self.app.partida.calcular(foto, self.tono)
        caja(s, (440, 246, 176, 48), TINTA, AMARILLO, 5, 1)
        texto(s, self.f.chica(), f"rating {ganancia:+.1f}", (448, 252), (120, 230, 120) if ganancia > 0 else ROJO)
        col_r = ROJO if riesgo >= 50 else (NARANJA if riesgo > 0 else (120, 230, 120))
        texto(s, self.f.chica(), f"riesgo +{riesgo:.0f}  ({self.app.partida.riesgo:.0f}/{config.RIESGO_DENUNCIA})",
              (448, 264), col_r)
        if self.app.partida.riesgo + riesgo >= config.RIESGO_DENUNCIA:
            texto(s, self.f.chica(), "¡te trae una DENUNCIA!", (448, 278), ROJO)
        self.boton_aire.dibujar(s, self.f, raton)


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
        app.son.musica_off()                                     # al aire: se calla la música de la edición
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
                self.app.cambiar(InicioDia(self.app, rating_antes=self.antes))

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
            p = self.app.partida
            quienes = " y ".join(FAMOSOS[x].nombre for x in (self.em.foto.famosos if self.em.foto else [])) or "terceros"
            cola = ("Una más y va a la carceleta." if p.denuncias < config.MAX_DENUNCIAS else "Va a la carceleta.")
            parrafo(s, self.f.chica(), f"Por difundir información falsa sobre {quienes}, se le notifica la denuncia "
                    f"N.º {p.denuncias} de {config.MAX_DENUNCIAS}. {cola}", 204, int(y) + 42, 232, TINTA)
            sello = pygame.Surface((150, 40), pygame.SRCALPHA)
            pygame.draw.rect(sello, ROJO, (1, 1, 148, 38), 4)
            texto(sello, self.f.titulo(26), "DENUNCIA", (75, 2), ROJO, centro=True)
            s.blit(pygame.transform.rotate(sello, -10), (290, int(y) + 90))
        if self.t > 2.2 and int(self.t * 2) % 2 == 0:
            texto(s, self.f.media(), "clic para seguir", (320, 340), TINTA, centro=True)


# ======================================================================= final
CARTA_CARCELETA_Y = 20
CARTA_CARCELETA_VELOCIDAD = 260
INTERVALO_PANELES_FINAL = 0.8


class Final(Escena):
    """Tres finales: contratado (rumbo a la discoteca), sin chamba (imagen en 3 partes) y carceleta (carta del canal)."""

    def __init__(self, app):
        super().__init__(app)
        p = app.partida
        self.estado = p.estado
        self.tigres = len({f for t in p.tigres for f in t.famosos})     # famosos perjudicados por tus chismes
        self.part = Particulas()
        self.flash = 0.0
        self.fase = 0
        self.video = VideoCarceleta.cargar(bool(app.son.sonidos)) if self.estado == "derrota_denuncias" else None
        self.video_tv = VideoCarceleta.cargar(con_audio=False) if self.estado == "derrota_rating" else None
        if self.estado == "victoria":
            app.son.tocar("caja")
        else:
            app.son.tocar("trombon")

    OTRA = pygame.Rect(196, 326, 120, 22)
    SALIR = pygame.Rect(324, 326, 120, 22)
    INICIO_VIDEO = (config.ALTO - CARTA_CARCELETA_Y) / CARTA_CARCELETA_VELOCIDAD + 3.0

    def evento(self, e):
        if self.fase == 1 and self.video is None and self.t > 2.0 and self.clic(e):
            if self.OTRA.collidepoint(self.app.raton):
                self.app.nueva_partida()
            elif self.SALIR.collidepoint(self.app.raton):
                self.app.corriendo = False
        elif self.t > 1.5 and self.continuar(e) and self.fase == 0:
            self.fase, self.flash, self.t = 1, 0.5, 0.0
            self.part.lista.clear()
            self.app.son.tocar("obturador" if self.estado == "victoria" else "pop")

    def actualizar(self, dt):
        super().actualizar(dt)
        self.part.actualizar(dt)
        self.flash = max(0.0, self.flash - dt)
        if self.fase == 1 and self.video is not None and self.t >= self.INICIO_VIDEO:
            if not self.video.actualizar(self.app.son.mudo):
                self.video = None
        if self.fase == 1 and self.video_tv is not None and self.t >= 2 * INTERVALO_PANELES_FINAL:
            if not self.video_tv.actualizar(mudo=True, bucle=True):
                self.video_tv = None
        if self.estado == "victoria" and self.fase == 0 and random.random() < dt * 4:
            self.part.agregar(random.uniform(0, 640), -5, "confeti", 3)

    def dibujar(self, s):
        if self.video is not None and self.video.imagen is not None:
            s.blit(self.video.imagen, (0, 0))
            return
        if self.fase == 0:
            self.dibujar_veredicto(s)
        elif self.estado == "victoria":
            final_contratado(s, self.f, self.t)
        elif self.estado == "derrota_denuncias":
            final_carceleta(s, self.f, self.t)
        else:
            imagen_tv = self.video_tv.imagen if self.video_tv is not None else None
            final_sin_chamba(s, self.f, self.t, imagen_tv)
        if self.fase == 1 and self.video is None and self.t > 2.0:
            p = self.app.partida
            texto(s, self.f.chica(), f"Rating {p.rating:.1f}/{config.META_RATING:.0f}  ·  denuncias {p.denuncias}  ·  "
                  f"famosos perjudicados: {self.tigres}", (320, 314), BLANCO, borde=TINTA, centro=True)
            for r, txt in ((self.OTRA, "JUGAR DE NUEVO"), (self.SALIR, "SALIR")):
                caja(s, r, AMARILLO if r.collidepoint(self.app.raton) else BLANCO, TINTA, 5, 2)
                texto(s, self.f.chica(), txt, (r.centerx, r.y + 5), TINTA, centro=True)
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
            if self.tigres:
                txt += f" (Y de paso le arruinaste la vida a {self.tigres}, pero eso no sale en el rating.)"
        elif self.estado == "derrota_denuncias":
            fondo_chicha(s, self.t, (60, 60, 70), (70, 70, 80))
            titulo, col = "¡A LA CARCELETA!", ROJO
            orden = {1: "Primera", 2: "Segunda", 3: "Tercera"}.get(p.denuncias, f"Denuncia N.º {p.denuncias}")
            txt = (f"{orden} denuncia por difamación. Los famosos te demandaron y la policía vino por ti al canal. "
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
URRACO = ("Male4", 3)          # el urraco con los packs: el personaje de Szadi con chaleco


def urraco_szadi(s, x, y, escala, mira="U", paso=0.0, contratado=False):
    """El urraco de Szadi escalado, con los pies en (x, y). Devuelve la esquina de arriba a la izquierda.
    Usa su hoja retocada (con cámara) y, si está contratado, la del chaleco rosa del canal con el logo."""
    hoja, v = ((contratado and packs.hoja_propia("urraco_contratado")) or packs.hoja_propia("urraco") or URRACO)
    fila = v * 3 + {"D": 1, "U": 2}[mira]
    col = 4 + int(paso * 1.3) % 4 if paso > 0 else 0
    img = pygame.transform.scale_by(packs._cuadro(hoja, fila, col, False), escala)
    ox, oy = int(x - 16 * escala), int(y - 41 * escala)
    s.blit(img, (ox, oy))
    return ox, oy


def urraco_espalda(s, x, y, escala=4, chaleco=True, paso=0.0):
    """El urraco visto de espaldas (x, y = pies). Con chaleco del canal y el logo de la urraca en la espalda."""
    if packs.activo():
        ox, oy = urraco_szadi(s, x, y, escala, "U", paso, chaleco)
        if chaleco and not packs.hoja_propia("urraco_contratado"):   # sin su hoja, el logo va por código
            _logo_urraca(s, ox + 16 * escala, oy + 27 * escala, escala * 0.8)
        return
    c = pygame.Surface((30, 40), pygame.SRCALPHA)
    dibujar_persona(c, 15, 38, PIELES[1], (20, 20, 20), (60, 90, 60), (40, 40, 60), (0, -1), "gorra", paso, paso > 0)
    if chaleco:
        c.fill((25, 25, 40), (10, 24, 11, 8))                    # chaleco oscuro
        c.fill(AMARILLO, (10, 24, 11, 1))
    c = pygame.transform.scale(c, (30 * escala, 40 * escala))
    ox, oy = int(x - 15 * escala), int(y - 38 * escala)
    s.blit(c, (ox, oy))
    if chaleco:
        _logo_urraca(s, ox + 15 * escala, oy + 28 * escala, escala)


def _logo_urraca(s, cx, cy, escala):
    """Logo grande del chaleco: urraca blanca y negra con AMPAY TV."""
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


# ---- piezas de los packs para los finales (RPG Urban y Roguelike Indoors de Kenney, prisión de Adarsh S)
ARBOL, POSTE = (232, 259), (164, 191)        # piezas del RPG Urban de 1×2: arriba y abajo


def _kenney_1x2(s, piezas, x, y, esc):
    """Objeto de 1×2 piezas del RPG Urban escalado, con la base en (x, y)."""
    lado = 16 * esc
    s.blit(packs.pieza_grande(piezas[0], esc), (x - lado // 2, y - 2 * lado))
    s.blit(packs.pieza_grande(piezas[1], esc), (x - lado // 2, y - lado))


def _avenida_kenney(s):
    """Árboles y postes a los lados de la avenida, más chicos cuanto más lejos."""
    for y, esc, dx, cosa in ((212, 1, 92, ARBOL), (236, 1, 120, POSTE), (262, 2, 150, ARBOL), (300, 2, 205, POSTE),
                             (330, 3, 250, ARBOL)):
        for x in (320 - dx, 320 + dx):
            _kenney_1x2(s, cosa, x, y, esc)


def _reja(celda):
    """Una sola reja de barrotes finos a lo ancho de la celda: la puerta del pack angostada (sin redibujarla).

    Los tramos de la izquierda son la parte de la puerta sin cerradura; la puerta entera va a la derecha, así
    hay una sola cerradura y no tapa al urraco."""
    w, h = 120, celda.get_height() + 8
    puerta = packs.prision_estirada("celldoor2", w, h)
    sin_cerradura = puerta.subsurface((0, 0, w * 3 // 4, h))
    x = celda.get_width() - w
    celda.blit(puerta, (x, -4))
    while x > 0:
        x -= sin_cerradura.get_width()
        celda.blit(sin_cerradura, (x, -4))


def _escena_kenney(ancho, alto, dibujo, escala=2):
    """Arma una escena pequeña con piezas de 16 px y la agranda sin suavizar."""
    c = pygame.Surface((ancho // escala, alto // escala), pygame.SRCALPHA)
    dibujo(c)
    return pygame.transform.scale_by(c, escala)


def _fachada_canal(c):
    packs.muro(c, 0, 8, 100, 92, "naranja")
    for y in (22, 44):
        for x in range(10, 90, 22):
            c.blit(packs.pieza(390), (x, y))
    c.blit(packs.pieza(285), (42, 76))                           # puerta doble
    packs.caja(c, -16, 92, 116, 130, packs.PISO["gris"])          # vereda
    c.blit(packs.pieza(252), (84, 80))                           # tacho


def _esquina_diarios(c):
    packs.muro(c, 0, -4, 100, 60, "rojo")
    for x in range(8, 92, 24):
        c.blit(packs.pieza(363), (x, 14))
    packs.caja(c, -16, 58, 116, 130, packs.PISO["gris"])
    for y in range(100, 130, 16):                                # pista con cruce peatonal
        for x in range(0, 100, 16):
            c.blit(packs.pieza(460), (x, y))
    _kenney_1x2(c, POSTE, 10, 96, 1)
    _kenney_1x2(c, (167, 194), 92, 96, 1)                        # señal de calle


def _discoteca(s, f, t, cx):
    """La discoteca al fondo de la avenida: fachada oscura, letrero de neón que parpadea y una pareja saliendo."""
    for i, ang in enumerate((-0.5, 0.45)):                       # reflectores barriendo el cielo
        a = ang + 0.35 * math.sin(t * 0.9 + i * 2)
        haz = pygame.Surface((config.ANCHO, 200), pygame.SRCALPHA)
        bx, by = cx + (-80 if i == 0 else 80), 120
        pygame.draw.polygon(haz, (255, 240, 200, 50), [(bx, by), (bx + math.sin(a) * 260 - 22, by - 200),
                                                       (bx + math.sin(a) * 260 + 22, by - 200)])
        s.blit(haz, (0, 0))
    s.fill((38, 26, 58), (cx - 130, 96, 260, 96))                # fachada
    s.fill((26, 18, 42), (cx - 130, 96, 260, 6))
    for i, wx in enumerate(range(cx - 118, cx + 118, 30)):        # ventanas con luces de colores
        if abs(wx + 9 - cx) > 30:
            on = (int(t * 3) + i) % 3
            s.fill(((255, 46, 136), (0, 208, 255), (255, 230, 0))[on], (wx, 136, 18, 22))
            s.fill((20, 14, 32), (wx + 8, 136, 2, 22))
    prendido = int(t * 2.5) % 5 != 0                             # el neón titila cada tanto
    s.fill((20, 14, 30), (cx - 92, 104, 184, 26))
    pygame.draw.rect(s, (255, 46, 136) if prendido else (110, 40, 80), (cx - 92, 104, 184, 26), 2)
    texto(s, f.titulo(20), "DISCO LA CUMBIA", (cx, 105), (0, 230, 255) if prendido else (40, 90, 110),
          borde=TINTA, centro=True)
    s.fill((255, 200, 90), (cx - 20, 150, 40, 42))               # la puerta, con luz adentro
    s.fill((20, 14, 30), (cx - 22, 148, 44, 3))
    for i in range(7):                                           # alfombra roja
        s.fill((200, 30, 50), (cx - 18 - i, 192 - 0 + i // 2, 36 + 2 * i, 1))
    if packs.activo():                                           # la pareja que sale (el próximo ampay)
        packs.dibujar(s, ("Female2", 2), cx - 6, 192, (1, 0.3), t * 4, True, 0)
        packs.dibujar(s, ("Male1", 1), cx + 8, 192, (-1, 0.3), t * 4, True, 1)
        s.fill((30, 30, 30), (cx + 48, 160, 1, 1))
        packs.dibujar(s, ("Male3", 3), cx + 34, 192, (0, 1), 0, False, 2)      # el portero


def final_contratado(s, f, t):
    """Final bueno: de noche, con el chaleco del canal, rumbo a la discoteca a cazar el próximo ampay. CONTINUARÁ..."""
    _cielo(s, (0, 0, config.ANCHO, 200), (20, 14, 50), (120, 50, 110))
    for i in range(40):                                          # estrellas
        sx, sy = (i * 137) % config.ANCHO, (i * 71) % 90
        if (i + int(t * 2)) % 7:
            s.fill((240, 230, 255), (sx, sy, 1, 1))
    cx = 320
    _discoteca(s, f, t, cx)
    # la avenida en perspectiva
    s.fill((40, 60, 50), (0, 192, config.ANCHO, config.ALTO - 192))
    s.fill((110, 105, 120), (0, 192, config.ANCHO, 6))
    pygame.draw.polygon(s, (50, 48, 62), [(cx - 40, 192), (cx + 40, 192), (config.ANCHO + 140, config.ALTO),
                                          (-140, config.ALTO)])
    for i in range(6):
        k = ((t * 0.4 + i / 6) % 1)
        y = 194 + k * k * 170
        w = 2 + k * 10
        s.fill((240, 220, 120), (int(cx - w / 2), int(y), int(w), int(2 + k * 6)))
    if packs.activo():
        _avenida_kenney(s)
    # el urraco caminando hacia allá (se aleja de a pocos)
    escala = max(3.0, 5.0 - t * 0.12)
    urraco_espalda(s, cx - 70, 340 - min(40, t * 3), int(escala), True, t * 6)
    # CONTINUARÁ...
    if t > 1.0:
        txt = "CONTINUARÁ..."[:int((t - 1.0) * 10)]
        texto(s, f.titulo(34), txt, (400, 250), AMARILLO, borde=TINTA, ancho_borde=3)
    texto(s, f.titulo(22), "EL URRACO OFICIAL DE AMPAY TV", (320, 8), BLANCO, borde=TINTA, centro=True, ancho_borde=2)


def final_sin_chamba(s, f, t, imagen_tv=None):
    """No llenó la barra: imagen partida en 3 (sale del canal / vende periódicos / mira a Magoly desde el Tambito)."""
    s.fill(TINTA)
    texto(s, f.titulo(24), "NO CONSEGUISTE LA CHAMBA", (320, 6), ROJO, borde=BLANCO, centro=True, ancho_borde=1)
    # Reserva espacio para los pies de foto por encima del resumen del final.
    paneles = [pygame.Rect(10 + i * 210, 36, 200, 258) for i in range(3)]
    pies = ["Sales del canal con tu cajita...", f"Vendes el {DIARIO_CERO} en la esquina", "Y ves a Magoly desde el Tambito"]
    for i, r in enumerate(paneles):
        if t < i * INTERVALO_PANELES_FINAL:                        # aparecen de a uno
            continue
        sub = s.subsurface(r)
        if i == 2:
            _panel_tambito(sub, f, t, imagen_tv)
        else:
            (_panel_canal, _panel_periodicos)[i](sub, f, t)
        pygame.draw.rect(s, BLANCO, r, 3)
        texto(s, f.chica(), pies[i], (r.centerx, r.bottom + 4), BLANCO, centro=True)


def _panel_canal(s, f, t):
    _cielo(s, (0, 0, 200, 150), (120, 160, 210), (180, 210, 235))
    if packs.activo():                                           # fachada del canal con piezas del RPG Urban
        s.blit(_escena_kenney(200, 258, _fachada_canal), (0, 0))
        s.fill(ROSA, (40, 18, 120, 24))
        texto(s, f.titulo(18), "AMPAY TV", (100, 20), AMARILLO, borde=TINTA, centro=True)
    else:
        s.fill((60, 60, 75), (20, 30, 160, 150))                 # el canal
        s.fill(ROSA, (40, 44, 120, 26))
        texto(s, f.titulo(18), "AMPAY TV", (100, 46), AMARILLO, borde=TINTA, centro=True)
        for vx in range(32, 170, 26):
            s.fill((140, 170, 200), (vx, 84, 14, 12))
        s.fill((30, 30, 40), (80, 130, 40, 50))                  # puerta
        s.fill((150, 145, 140), (0, 180, 200, 90))
    y_pies = s.get_height() - 8
    urraco_espalda(s, 100, y_pies, 3, False)
    s.fill((180, 140, 90), (118, y_pies - 40, 26, 18))           # la cajita bajo el brazo
    s.fill((150, 110, 70), (118, y_pies - 40, 26, 3))


def _panel_periodicos(s, f, t):
    _cielo(s, (0, 0, 200, 120), (150, 190, 230), (200, 220, 240))
    if packs.activo():                                           # esquina con piezas del RPG Urban
        s.blit(_escena_kenney(200, 258, _esquina_diarios), (0, 0))
    else:
        s.fill((190, 185, 175), (0, 120, 200, 150))
    s.fill((30, 110, 60), (20, 120, 160, 90))                    # puesto de diarios
    s.fill(AMARILLO, (14, 112, 172, 14))
    for i, nombre in enumerate((DIARIO_CERO.upper().split(), ["TROMBA"], ["POPU"])):
        s.fill(BLANCO, (28 + i * 52, 140, 44, 54))
        s.fill(ROJO, (28 + i * 52, 140, 44, 18))
        for j, linea in enumerate(nombre):
            texto(s, f.chica(), linea, (50 + i * 52, 140 + (2 - len(nombre)) * 4 + j * 8), AMARILLO, centro=True)
        s.fill((120, 120, 120), (32 + i * 52, 162, 36, 26))
    if packs.activo():                                           # el ex aspirante de frente, con un diario en alto
        ox, oy = urraco_szadi(s, 101, 254, 3, "D")
        s.fill(BLANCO, (ox + 66, oy + 36, 24, 28))
        s.fill(ROJO, (ox + 66, oy + 36, 24, 8))
    else:
        c = pygame.Surface((30, 40), pygame.SRCALPHA)
        dibujar_persona(c, 15, 38, PIELES[1], (20, 20, 20), (60, 90, 60), (40, 40, 60), (0, 1), "gorra")
        c.fill(BLANCO, (19, 12, 9, 10))
        c.fill(ROJO, (19, 12, 9, 3))
        s.blit(pygame.transform.scale(c, (90, 120)), (56, 134))
    if int(t * 2) % 2:
        burbuja(s, f, 140, 150, f"¡{DIARIO_CERO} a un sol!")


def _tambito_abajo(s, t):
    """Piso de losetas, refrigeradora de bebidas a la izquierda y caja registradora a la derecha."""
    s.fill((150, 150, 140), (0, 160, 200, 4))                    # zócalo
    for fy, y in enumerate(range(164, 280, 14)):                 # losetas
        for fx, x in enumerate(range(0, 200, 20)):
            s.fill((228, 228, 220) if (fx + fy) % 2 else (200, 200, 192), (x, y, 20, 14))
    # refrigeradora de bebidas
    s.fill(TINTA, (2, 140, 44, 104))
    s.fill((60, 120, 200), (4, 142, 40, 100))
    s.fill((190, 225, 245), (8, 150, 32, 76))
    for fila, y in enumerate((154, 172, 190, 208)):
        s.fill((150, 160, 170), (8, y + 14, 32, 2))
        for i in range(5):
            s.fill([ROJO, VERDE, NARANJA, CIAN, AMARILLO][(i + fila) % 5], (10 + i * 6, y + 3, 4, 11))
    s.fill(BLANCO, (36, 180, 2, 14))                             # manija
    texto_chico = pygame.font.Font(None, 12)
    texto(s, texto_chico, "HELADAS", (24, 230), BLANCO, centro=True)
    # mostrador con la caja registradora
    s.fill(TINTA, (150, 170, 52, 80))
    s.fill((200, 40, 40), (152, 172, 50, 78))
    s.fill((150, 25, 30), (152, 172, 50, 6))
    s.fill(BLANCO, (156, 196, 42, 10))
    s.fill(TINTA, (158, 148, 34, 24))                            # caja registradora
    s.fill((150, 150, 158), (160, 150, 30, 20))
    s.fill((40, 90, 60), (163, 153, 14, 6))
    s.fill((120, 255, 150), (165, 155, 6 if int(t * 2) % 2 else 9, 2))
    for i in range(3):
        s.fill((90, 90, 98), (163 + i * 6, 162, 4, 3))


def _panel_tambito(s, f, t, imagen_tv=None):
    s.fill((235, 235, 225))                                      # tienda de barrio por dentro
    s.fill((200, 40, 40), (0, 0, 200, 22))
    texto(s, f.titulo(16), "EL TAMBITO", (100, 2), BLANCO, centro=True)
    if packs.activo() and packs.hay(packs.INTERIOR):           # anaqueles con piezas del Roguelike Indoors
        for fila, piezas in enumerate(((329, 330), (356, 357), (383, 384))):
            for col, i in enumerate(piezas):
                s.blit(packs.pieza_interior(i, 2), (4 + col * 32, 34 + fila * 34))
    else:
        for y in (40, 70, 100):                                  # anaqueles
            s.fill((150, 110, 70), (6, y + 18, 60, 3))
            for i in range(5):
                s.fill([ROSA, AMARILLO, VERDE, CIAN, NARANJA][(i + y) % 5], (8 + i * 11, y + 4, 9, 14))
    s.fill((40, 40, 40), (90, 34, 100, 66))                      # la tele en la pared
    pantalla_tv = pygame.Rect(95, 39, 90, 45)
    if imagen_tv is None:
        s.fill((120, 170, 230), pantalla_tv)
        conductora(s, 120, 44, t, True, 1)
    else:
        s.fill(TINTA, pantalla_tv)
        encuadre = imagen_tv.get_rect().fit(pantalla_tv)
        s.blit(pygame.transform.smoothscale(imagen_tv, encuadre.size), encuadre)
    s.fill(ROSA, (95, 84, 90, 11))
    texto(s, f.chica(), "AMPAY TV ¡EN VIVO!", (140, 84), AMARILLO, centro=True)
    _tambito_abajo(s, t)
    urraco_espalda(s, 96, 246, 3, False)                         # de pie en el pasillo, mirando la tele
    texto(s, f.chica(), "suspiro...", (122, 128), (110, 110, 110))


def final_carceleta(s, f, t):
    """Final muy malo: en la carceleta llega una carta del canal: lo felicitan... pero no lo contratan."""
    s.fill((70, 70, 80))
    if packs.activo() and packs.hay(packs.PRISION / "celldoor2.png"):   # celda con piezas del pack de prisión
        celda = s.subsurface((0, 0, 300, 360))
        ladrillo, piso = packs.prision("wallgrey", 50), packs.prision("ground", 50)
        for y in range(0, 290, ladrillo.get_height()):
            for x in range(0, 300, 50):
                celda.blit(ladrillo, (x, y))
        for x in range(0, 300, 50):
            celda.blit(piso, (x, 290))
        urraco_espalda(celda, 150, 300, 4, False)
        _reja(celda)
    else:
        s.fill((95, 95, 105), (0, 0, 300, 360))                  # la celda
        s.fill((60, 60, 66), (0, 290, 300, 70))
        s.fill((150, 130, 100), (20, 250, 90, 14))               # banca
        urraco_espalda(s, 150, 300, 4, False)
        for x in range(10, 300, 26):                             # rejas
            s.fill((40, 40, 46), (x, 0, 6, 360))
            s.fill((120, 120, 130), (x + 1, 0, 1, 360))
        s.fill((40, 40, 46), (0, 120, 300, 6))
    texto(s, f.titulo(22), "CARCELETA", (150, 20), AMARILLO, borde=TINTA, centro=True, ancho_borde=2)
    # la carta del canal (sube despacio)
    y = max(CARTA_CARCELETA_Y, config.ALTO - int(t * CARTA_CARCELETA_VELOCIDAD))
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
