"""Bucle principal: ventana escalada, eventos y cambio de escenas."""
from pathlib import Path

import pygame

from . import config
from .partida import Partida
from .sonido import Sonidos
from .sprites import Fuentes, crear_fondo


class App:
    def __init__(self, semilla=None, sonido=True, pantalla_completa=False, *, volumen=1.0):
        pygame.init()
        pygame.display.set_caption("Ampay TV · El urraco")
        icono = Path(__file__).resolve().parents[1] / "assets" / "icono.png"   # «A» de Ampay TV
        if icono.is_file():
            pygame.display.set_icon(pygame.image.load(str(icono)))
        banderas = pygame.SCALED | pygame.FULLSCREEN if pantalla_completa else 0
        if pantalla_completa:
            self.ventana = pygame.display.set_mode((config.ANCHO, config.ALTO), banderas)
            self.escala_directa = True
        else:
            # RESIZABLE: se puede maximizar y estirar desde los bordes; la imagen se ajusta sin deformarse
            self.ventana = pygame.display.set_mode((config.ANCHO * config.ESCALA, config.ALTO * config.ESCALA), pygame.RESIZABLE)
            self.escala_directa = False
        self.pantalla = pygame.Surface((config.ANCHO, config.ALTO))
        self.reloj = pygame.time.Clock()
        self.f = Fuentes()
        self.son = Sonidos(sonido)
        self.son.fijar_volumen(volumen)
        self.fondos = {}                    # un fondo por mapa (se dibuja la primera vez que se usa)
        self.boton_sonido = pygame.Rect(config.ANCHO - 22, 3, 19, 15)
        self.panel_volumen = pygame.Rect(config.ANCHO - 151, self.boton_sonido.bottom + 3, 148, 32)
        self.barra_volumen = self.panel_volumen.inflate(-20, 0)
        self.barra_volumen.y += 21
        self.barra_volumen.height = 4
        self.volumen_abierto = False
        self.arrastrando_volumen = False
        self.semilla = semilla
        self.partida = None
        self.ultima_foto = None
        self.ultimo_hist = None
        self.raton = (config.ANCHO // 2, config.ALTO_CALLE // 2)
        self.corriendo = True
        from .escenas import Portada
        self.escena = Portada(self)

    def fondo(self, mapa_id):
        if mapa_id not in self.fondos:
            self.fondos[mapa_id] = crear_fondo(mapa_id).convert()
        return self.fondos[mapa_id]

    def dibujar_boton_sonido(self, s):
        """Dibuja el parlante y, cuando se abre, el control de volumen."""
        r = self.boton_sonido
        sobre = self.volumen_abierto or r.collidepoint(self.raton)
        acento = (255, 230, 0)
        pygame.draw.rect(s, (20, 16, 28), r, border_radius=4)
        pygame.draw.rect(s, acento if sobre else (150, 140, 160), r, 1, border_radius=4)
        x, y = r.x + 4, r.y + 4
        col = (250, 246, 236)
        s.fill(col, (x, y + 2, 3, 4))
        pygame.draw.polygon(s, col, [(x + 3, y + 2), (x + 7, y - 1), (x + 7, y + 9), (x + 3, y + 6)])
        if self.son.mudo:
            pygame.draw.line(s, (230, 30, 40), (x + 9, y + 1), (x + 13, y + 6), 2)
            pygame.draw.line(s, (230, 30, 40), (x + 13, y + 1), (x + 9, y + 6), 2)
        else:
            pygame.draw.arc(s, col, (x + 6, y, 5, 8), -1.2, 1.2, 1)
            pygame.draw.arc(s, col, (x + 7, y - 2, 7, 12), -1.2, 1.2, 1)

        if self.volumen_abierto:
            panel, barra = self.panel_volumen, self.barra_volumen
            pygame.draw.rect(s, (20, 16, 28), panel, border_radius=4)
            pygame.draw.rect(s, (150, 140, 160), panel, 1, border_radius=4)
            fuente = self.f.chica()
            etiqueta = fuente.render("VOLUMEN", True, col)
            porcentaje = fuente.render(f"{self.son.volumen:.0%}", True, acento)
            s.blit(etiqueta, (barra.left, panel.top + 5))
            s.blit(porcentaje, (barra.right - porcentaje.get_width(), panel.top + 5))
            x = barra.left + round((barra.width - 1) * self.son.volumen)
            pygame.draw.rect(s, (94, 82, 106), barra, border_radius=2)
            pygame.draw.rect(s, acento, (barra.left, barra.top, x - barra.left + 1, barra.height), border_radius=2)
            pygame.draw.circle(s, col, (x, barra.centery), 4)

    def _control_sonido(self, e):
        if e.type == pygame.WINDOWFOCUSLOST:
            self.arrastrando_volumen = False
        if e.type not in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION, pygame.MOUSEWHEEL):
            return False
        sobre_boton = self.boton_sonido.collidepoint(self.raton)
        sobre_panel = self.volumen_abierto and self.panel_volumen.collidepoint(self.raton)
        presiono = e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
        solto = e.type == pygame.MOUSEBUTTONUP and e.button == 1
        if presiono:
            if sobre_boton:
                self.volumen_abierto = not self.volumen_abierto
                self.arrastrando_volumen = False
                return True
            if self.volumen_abierto and not sobre_panel:
                self.volumen_abierto = self.arrastrando_volumen = False
                return True                       # Cerrar el panel no dispara la cámara ni avanza la escena.
            if sobre_panel and self.barra_volumen.inflate(16, 10).collidepoint(self.raton):
                self.arrastrando_volumen = True
        if self.arrastrando_volumen and (presiono or solto or e.type == pygame.MOUSEMOTION):
            barra = self.barra_volumen
            nivel = (self.raton[0] - barra.left) / (barra.width - 1)
            self.son.fijar_volumen(round(nivel, 2))
            if solto:
                self.arrastrando_volumen = False
            return True
        return sobre_boton or sobre_panel

    def cambiar(self, escena):
        self.escena = escena

    def nueva_partida(self):
        from .escenas import InicioDia
        semilla = None if self.semilla is None else self.semilla
        self.partida = Partida(semilla)
        self.ultima_foto = None
        self.ultimo_hist = None
        self.cambiar(InicioDia(self))

    def _area(self):
        """Rectángulo de la ventana donde se dibuja el juego: lo más grande posible sin deformar (franjas negras)."""
        ww, wh = self.ventana.get_size()
        k = min(ww / config.ANCHO, wh / config.ALTO)
        w, h = max(1, round(config.ANCHO * k)), max(1, round(config.ALTO * k))
        return pygame.Rect((ww - w) // 2, (wh - h) // 2, w, h)

    def _a_logico(self, pos):
        if self.escala_directa:
            return pos
        r = self._area()
        x = (pos[0] - r.x) * config.ANCHO // r.w
        y = (pos[1] - r.y) * config.ALTO // r.h
        return (min(max(x, 0), config.ANCHO - 1), min(max(y, 0), config.ALTO - 1))

    def paso(self, eventos, dt):
        """Un cuadro del juego: procesa eventos, actualiza y dibuja. Devuelve False para salir."""
        for e in eventos:
            if e.type == pygame.QUIT:
                self.corriendo = False
            if e.type in (pygame.VIDEORESIZE, pygame.WINDOWSIZECHANGED):
                self.ventana = pygame.display.get_surface()
            if e.type in (pygame.KEYDOWN, pygame.KEYUP, pygame.TEXTINPUT):
                continue                           # el juego es puro mouse: el teclado no hace nada
            if hasattr(e, "pos") and e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                self.raton = self._a_logico(e.pos)
            if self._control_sonido(e):
                continue
            self.escena.evento(e)
        self.escena.actualizar(dt)
        self.escena.dibujar(self.pantalla)
        self.dibujar_boton_sonido(self.pantalla)
        if self.escala_directa:
            self.ventana.blit(self.pantalla, (0, 0))
        else:
            r = self._area()
            if r.size != self.ventana.get_size():
                self.ventana.fill((0, 0, 0))
            pygame.transform.scale(self.pantalla, r.size, self.ventana.subsurface(r))
        pygame.display.flip()
        return self.corriendo

    def correr(self):
        while self.corriendo:
            dt = min(0.05, self.reloj.tick(config.FPS) / 1000)
            self.paso(pygame.event.get(), dt)
        pygame.quit()
