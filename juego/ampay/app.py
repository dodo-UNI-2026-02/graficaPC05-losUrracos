"""Bucle principal: ventana escalada, eventos y cambio de escenas."""
import pygame

from . import config
from .partida import Partida
from .sonido import Sonidos
from .sprites import Fuentes, crear_fondo


class App:
    def __init__(self, semilla=None, sonido=True, pantalla_completa=False):
        pygame.init()
        pygame.display.set_caption("Ampay TV · El urraco")
        banderas = pygame.SCALED | pygame.FULLSCREEN if pantalla_completa else 0
        if pantalla_completa:
            self.ventana = pygame.display.set_mode((config.ANCHO, config.ALTO), banderas)
            self.escala_directa = True
        else:
            self.ventana = pygame.display.set_mode((config.ANCHO * config.ESCALA, config.ALTO * config.ESCALA))
            self.escala_directa = False
        self.pantalla = pygame.Surface((config.ANCHO, config.ALTO))
        self.reloj = pygame.time.Clock()
        self.f = Fuentes()
        self.son = Sonidos(sonido)
        self.fondos = {}                    # un fondo por mapa (se dibuja la primera vez que se usa)
        self.boton_sonido = pygame.Rect(config.ANCHO - 22, 3, 19, 15)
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
        """Parlante en la esquina: clic (o M) para activar/desactivar el sonido."""
        r = self.boton_sonido
        sobre = r.collidepoint(self.raton)
        pygame.draw.rect(s, (20, 16, 28), r, border_radius=4)
        pygame.draw.rect(s, (255, 230, 0) if sobre else (150, 140, 160), r, 1, border_radius=4)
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

    def cambiar(self, escena):
        self.escena = escena

    def nueva_partida(self):
        from .escenas import InicioDia
        semilla = None if self.semilla is None else self.semilla
        self.partida = Partida(semilla)
        self.ultima_foto = None
        self.ultimo_hist = None
        self.cambiar(InicioDia(self))

    def _a_logico(self, pos):
        if self.escala_directa:
            return pos
        return (pos[0] // config.ESCALA, pos[1] // config.ESCALA)

    def paso(self, eventos, dt):
        """Un cuadro del juego: procesa eventos, actualiza y dibuja. Devuelve False para salir."""
        for e in eventos:
            if e.type == pygame.QUIT:
                self.corriendo = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.corriendo = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_m:
                self.son.alternar_mudo()
            if hasattr(e, "pos") and e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                self.raton = self._a_logico(e.pos)
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.boton_sonido.collidepoint(self.raton):
                self.son.alternar_mudo()           # el clic en el parlante no llega a la escena (no toma foto)
                continue
            self.escena.evento(e)
        self.escena.actualizar(dt)
        self.escena.dibujar(self.pantalla)
        self.dibujar_boton_sonido(self.pantalla)
        if self.escala_directa:
            self.ventana.blit(self.pantalla, (0, 0))
        else:
            pygame.transform.scale(self.pantalla, self.ventana.get_size(), self.ventana)
        pygame.display.flip()
        return self.corriendo

    def correr(self):
        while self.corriendo:
            dt = min(0.05, self.reloj.tick(config.FPS) / 1000)
            self.paso(pygame.event.get(), dt)
        pygame.quit()
