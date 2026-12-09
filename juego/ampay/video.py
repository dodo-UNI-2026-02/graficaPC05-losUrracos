"""Reproducción del clip que aparece en los finales dentro de PyGame."""
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pygame


ARCHIVO_CARCELETA = Path(__file__).resolve().parents[1] / "assets" / "carceleta.zip"
FPS_CARCELETA = 30


class VideoCarceleta:
    def __init__(self, fotogramas, audio):
        self.fotogramas = fotogramas
        self.audio = audio
        self.inicio = None
        self.indice = -1
        self.imagen = None

    @classmethod
    def cargar(cls, con_audio):
        try:
            with ZipFile(ARCHIVO_CARCELETA) as paquete:
                nombres = sorted(n for n in paquete.namelist() if n.startswith("frames/") and n.endswith(".jpg"))
                fotogramas = [paquete.read(n) for n in nombres]
                pista = paquete.read("audio.ogg") if con_audio and pygame.mixer.get_init() else None
        except (BadZipFile, OSError, KeyError):
            return None
        if not fotogramas:
            return None
        try:
            audio = pygame.mixer.Sound(file=BytesIO(pista)) if pista else None
        except pygame.error:
            audio = None
        return cls(fotogramas, audio)

    def actualizar(self, mudo, bucle=False):
        """Avanza con el reloj real para mantener el video a la par del audio."""
        ahora = pygame.time.get_ticks()
        if self.audio is not None:
            self.audio.set_volume(0.0 if mudo else 1.0)
        if self.inicio is None:
            self.inicio = ahora
            if self.audio is not None:
                self.audio.play()
        indice = (ahora - self.inicio) * FPS_CARCELETA // 1000
        if bucle:
            indice %= len(self.fotogramas)
        if indice < len(self.fotogramas):
            if indice == self.indice:
                return True
            try:
                self.imagen = pygame.image.load(BytesIO(self.fotogramas[indice]), "jpg")
                self.indice = indice
                return True
            except pygame.error:
                pass
        if self.audio is not None:
            self.audio.stop()
        return False
