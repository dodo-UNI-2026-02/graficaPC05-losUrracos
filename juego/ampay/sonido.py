"""Audio de Ampay TV. Las fuentes y licencias figuran en assets/packs/CREDITOS.md."""
from pathlib import Path

import numpy as np

SR = 22050


def _t(seg):
    return np.arange(int(SR * seg)) / SR


def _env(n, ataque=0.005, caida=8.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / ataque) * np.exp(-t * caida)


def _cuadrada(f, seg, duty=0.5):
    t = _t(seg)
    return np.where((t * f) % 1 < duty, 1.0, -1.0)


def obturador():
    n = int(SR * 0.12)
    rng = np.random.default_rng(1)
    ruido = rng.uniform(-1, 1, n) * _env(n, 0.001, 40)
    clic = np.zeros(n)
    clic[int(SR * 0.06):int(SR * 0.065)] = 0.8
    return 0.6 * ruido + clic


def pop():
    t = _t(0.09)
    return np.sin(2 * np.pi * (500 + 2500 * t) * t) * _env(len(t), 0.002, 30) * 0.5


def caja_registradora():
    partes = [np.sin(2 * np.pi * f * _t(0.08)) * _env(int(SR * .08), .002, 20) for f in (880, 1175, 1568)]
    return np.concatenate(partes) * 0.4


def trombon_triste():
    partes = []
    for i, f in enumerate((392, 370, 349, 311)):
        dur = 0.3 if i < 3 else 0.8
        t = _t(dur)
        vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * t) if i == 3 else 0)
        onda = 2 * ((f * vib * t) % 1) - 1
        partes.append(onda * _env(len(t), 0.02, 2.5 if i == 3 else 4))
    return np.concatenate(partes) * 0.25


def bocina():
    a = _cuadrada(392, 0.16) * 0.3
    b = _cuadrada(330, 0.22) * 0.3
    return np.concatenate([a, np.zeros(int(SR * .04)), b]) * _env(int(SR * 0.42), 0.01, 1.5)


def estrellitas():
    partes = [np.sin(2 * np.pi * f * _t(0.07)) * _env(int(SR * .07), .002, 25) for f in (1319, 1760, 2093, 2637, 3136)]
    return np.concatenate(partes) * 0.3


def zumbido():
    t = _t(0.35)
    return _cuadrada(110, 0.35, 0.3) * 0.3 * _env(len(t), 0.01, 4)


def jingle():
    """Cortina del programa: arpegio chicha."""
    notas = [440, 523, 659, 880, 784, 659, 784, 1047]
    partes = []
    for i, f in enumerate(notas):
        dur = 0.11 if i < 7 else 0.5
        partes.append((_cuadrada(f, dur, 0.25) * 0.5 + np.sin(2 * np.pi * f / 2 * _t(dur)) * 0.5)
                      * _env(int(SR * dur), 0.004, 6 if i < 7 else 2.5))
    return np.concatenate(partes) * 0.35


def cumbia(compases=4, bpm=100):
    """Base de cumbia en bucle: bajo, güiro, cencerro y una guitarrita chicha."""
    negra = 60 / bpm
    total = int(SR * negra * 4 * compases)
    mezcla = np.zeros(total)
    rng = np.random.default_rng(7)

    def poner(onda, seg):
        i = int(seg * SR)
        j = min(total, i + len(onda))
        mezcla[i:j] += onda[: j - i]

    raices = [110, 110, 82.4, 98] * (compases // 4 + 1)       # La, La, Mi, Sol
    for c in range(compases):
        base = c * 4 * negra
        f = raices[c]
        for golpe, mult in ((0, 1), (1.5, 1.5), (2, 1.5), (3, 1)):  # patrón de bajo de cumbia
            t = _t(negra * 0.45)
            poner(np.sin(2 * np.pi * f * mult * t) * _env(len(t), 0.005, 6) * 0.5, base + golpe * negra)
        for k in range(8):                                     # güiro: largo-corto-corto
            largo = k % 2 == 0
            n = int(SR * (0.12 if largo else 0.05))
            raspado = rng.uniform(-1, 1, n) * (0.5 + 0.5 * np.sign(np.sin(np.arange(n) / SR * 2 * np.pi * 60)))
            poner(raspado * _env(n, 0.01 if largo else 0.002, 10 if largo else 40) * 0.12, base + k * negra / 2)
        for k in (1, 3):                                       # cencerro en contratiempo
            t = _t(0.08)
            onda = (np.sign(np.sin(2 * np.pi * 800 * t)) + np.sign(np.sin(2 * np.pi * 540 * t))) * 0.5
            poner(onda * _env(len(t), 0.001, 30) * 0.12, base + k * negra + negra / 2)
    escala = [440, 523, 587, 659, 784, 880]                   # guitarra chicha (pentatónica)
    frase = [0, 2, 3, 2, 0, 1, 2, -1, 3, 4, 5, 4, 3, 2, 1, -1]
    for i, nota in enumerate(frase * (compases // 4 + 1)):
        seg = i * negra / 2 * 2
        if nota < 0 or seg >= total / SR:
            continue
        dur = negra * 0.9
        t = _t(dur)
        f = escala[nota]
        vib = 1 + 0.01 * np.sin(2 * np.pi * 5 * t)
        onda = np.where((f * vib * t) % 1 < 0.3, 1.0, -1.0) * _env(len(t), 0.01, 3)
        poner(onda * 0.08, seg)
    return mezcla


ARCHIVOS = Path(__file__).resolve().parents[1] / "assets" / "sonidos"


def _archivo(nombre):
    # Una pista elegida en MP3 o WAV tiene prioridad sobre el OGG de la versión anterior.
    for carpeta in (ARCHIVOS / "jhorly", ARCHIVOS):
        for ext in (".ogg", ".wav", ".mp3"):
            f = carpeta / (nombre + ext)
            if f.is_file():
                return f
    return None


class Sonidos:
    """Carga la selección local, los archivos base y, en último caso, el sonido sintetizado."""

    def __init__(self, activo=True):
        self.sonidos = {}
        self.volumen = 1.0
        self.volumenes_efectos = {}
        self.musica = None             # canal de la cumbia sintetizada (respaldo)
        self.pista = None              # Única pista musical activa, incluso si el video la pausa.
        self.volumen_musica = 0.35
        if not activo:
            return
        try:
            import pygame
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 2, 512)
            canales = pygame.mixer.get_init()[2]
            for nombre, f in [("obturador", obturador), ("pop", pop), ("caja", caja_registradora),
                              ("trombon", trombon_triste), ("bocina", bocina), ("estrellas", estrellitas),
                              ("zumbido", zumbido), ("jingle", jingle), ("cumbia", cumbia)]:
                archivo = _archivo(nombre)
                self.sonidos[nombre] = pygame.mixer.Sound(str(archivo)) if archivo else self._a_sonido(f(), canales)
        except Exception:                                  # sin tarjeta de sonido: seguimos en silencio
            self.sonidos = {}

    @staticmethod
    def _a_sonido(onda, canales):
        import pygame
        datos = (np.clip(onda, -1, 1) * 32000).astype(np.int16)
        frec = pygame.mixer.get_init()[0]
        if frec != SR:                                     # la onda se generó a 22050 Hz
            idx = np.minimum((np.arange(int(len(datos) * frec / SR)) * SR / frec).astype(int), len(datos) - 1)
            datos = datos[idx]
        if canales == 2:
            datos = np.column_stack([datos, datos])
        return pygame.sndarray.make_sound(np.ascontiguousarray(datos))

    def tocar(self, nombre, volumen=1.0):
        s = self.sonidos.get(nombre)
        if s and not self.mudo:
            self.volumenes_efectos[nombre] = volumen
            s.set_volume(volumen * self.volumen)
            s.play()

    @property
    def mudo(self):
        return self.volumen == 0

    def fijar_volumen(self, nivel):
        """Ajusta la mezcla sin reiniciar música ni efectos en curso."""
        nivel = max(0.0, min(1.0, nivel))
        if nivel == self.volumen:
            return
        self.volumen = nivel
        self._aplicar_volumen_musica()
        for nombre, volumen in self.volumenes_efectos.items():
            self.sonidos[nombre].set_volume(volumen * nivel)

    def _aplicar_volumen_musica(self):
        volumen = self.volumen_musica * self.volumen
        if self.musica is not None:
            self.sonidos["cumbia"].set_volume(volumen)
        if self.pista is not None:
            import pygame
            pygame.mixer.music.set_volume(volumen)

    def musica_on(self, volumen=0.35, pista="calle"):
        """Música en bucle. Cambia de pista si ya sonaba otra (calle -> edición)."""
        if not self.sonidos:
            return
        self.volumen_musica = volumen
        archivo = _archivo("musica_" + pista)
        if archivo is None and pista == "inicio_dia":
            self.musica_off()  # Si falta el lo-fi, la previa queda sin música de fondo.
            return
        if archivo is None:
            s = self.sonidos.get("cumbia")
            if s and self.musica is None:
                self.musica_off()
                s.set_volume(volumen * self.volumen)
                self.musica = s.play(loops=-1)
            else:
                self._aplicar_volumen_musica()
            return
        if self.pista != pista:
            self.musica_off()
            self._reproducir(archivo, pista, volumen, bucle=True, entrada_ms=400)
        else:
            self._aplicar_volumen_musica()

    def musica_final(self, nombre, volumen, *, bucle):
        """Cada veredicto o desenlace ocupa en exclusiva el canal musical."""
        self.musica_off()
        if not self.sonidos:
            return
        # Al avanzar rápido pueden seguir sonando el jingle o la denuncia de AlAire.
        for efecto in self.sonidos.values():
            efecto.stop()
        archivo = _archivo(nombre)
        if archivo is not None:
            self._reproducir(archivo, nombre, volumen, bucle, 250 if bucle else 0)

    def _reproducir(self, archivo, pista, volumen, bucle, entrada_ms):
        import pygame
        self.volumen_musica = volumen
        try:
            pygame.mixer.music.load(str(archivo))
            pygame.mixer.music.set_volume(volumen * self.volumen)
            pygame.mixer.music.play(loops=-1 if bucle else 0, fade_ms=entrada_ms)
            self.pista = pista
        except (pygame.error, OSError):
            self.pista = None

    def pausar_musica(self):
        if self.pista is not None:
            import pygame
            pygame.mixer.music.pause()

    def reanudar_musica(self):
        if self.pista is not None:
            import pygame
            self._aplicar_volumen_musica()
            pygame.mixer.music.unpause()

    def musica_off(self):
        if self.musica is not None:
            self.musica.stop()
            self.musica = None
        if self.pista is not None:
            import pygame
            pygame.mixer.music.stop()
            self.pista = None
