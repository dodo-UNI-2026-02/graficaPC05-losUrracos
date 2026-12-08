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
        self.fondo = crear_fondo().convert()
        self.semilla = semilla
        self.partida = None
        self.ultima_foto = None
        self.ultimo_hist = None
        self.raton = (config.ANCHO // 2, config.ALTO_CALLE // 2)
        self.corriendo = True
        from .escenas import Portada
        self.escena = Portada(self)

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
            self.escena.evento(e)
        self.escena.actualizar(dt)
        self.escena.dibujar(self.pantalla)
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
