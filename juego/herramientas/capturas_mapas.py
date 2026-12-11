"""Captura cada mapa de tarde y de noche (para revisar que se vean distintos y que no estén saturados).

Uso: python herramientas/capturas_mapas.py   ->  juego/capturas/mapas/ (fuera de git)
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame  # noqa: E402

from ampay import config  # noqa: E402
from ampay.app import App  # noqa: E402
from ampay.escenas import Calle, InicioDia  # noqa: E402

DT = 1 / 30
SALIDA = Path(__file__).resolve().parents[1] / "capturas" / ("mapas_codigo" if config.ARTE == "codigo" else "mapas")


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    app = App(semilla=8, sonido=False)
    app.nueva_partida()
    for dia in range(1, config.DIAS + 1):
        app.partida.dia = dia
        app.cambiar(InicioDia(app))
        for _ in range(20):
            app.paso([], DT)
        pygame.image.save(pygame.transform.scale(app.pantalla, (1280, 720)), str(SALIDA / f"d{dia}_0_inicio.png"))
        calle = Calle(app)
        app.cambiar(calle)
        for nombre, hasta in (("tarde", 0.3), ("noche", 0.8)):
            while calle.mundo.hora < hasta:
                app.paso([pygame.event.Event(pygame.MOUSEMOTION, pos=(1240, 40), rel=(0, 0), buttons=(0, 0, 0))], DT)
            pygame.image.save(pygame.transform.scale(app.pantalla, (1280, 720)),
                              str(SALIDA / f"d{dia}_{calle.mundo.mapa.id}_{nombre}.png"))
    print("Capturas en", SALIDA)


if __name__ == "__main__":
    main()
