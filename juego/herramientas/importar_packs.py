"""Copia al juego las piezas de los packs que usa (desde assets_fuente/terceros/*/extraido/), sin editarlas.

Lo único que cambia es el formato de los GIF animados del perro: cada animación se guarda como una tira PNG
(cuadros de izquierda a derecha) porque pygame no lee GIF animados, y su fondo lila pasa a transparente. El dibujo
queda igual. En las tiras el perro mira a la izquierda.

Uso (desde juego/):  python herramientas/importar_packs.py
Antes hay que descomprimir los packs en su carpeta extraido/ (ver assets_fuente/README.md).
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageSequence

JUEGO = Path(__file__).resolve().parents[1]
TERCEROS = JUEGO.parent / "assets_fuente" / "terceros"
DESTINO = JUEGO / "assets" / "packs"

COPIAS = {   # carpeta en terceros -> (carpeta en juego/assets/packs, [(origen dentro de extraido, nombre final)])
    "kenney_pixel_vehicle": ("kenney_pixel_vehicle", [
        ("License.txt", "License.txt"),
        *[(f"PNG/Cars/{n}.png", f"{n}.png") for n in ("van_large", "van", "buggy", "vendor", "hotdog", "police")],
    ]),
    "kenney_roguelike_indoors": ("kenney_roguelike_indoors", [
        ("License.txt", "License.txt"),
        ("Tilesheets/roguelikeIndoor_transparent.png", "roguelikeIndoor_transparent.png"),
    ]),
    "adarshs_prision": ("adarshs_prision", [
        *[(f"Free 2D Prison Game Assets By Adarsh S/{n}", n)
          for n in ("README.txt", "bed.png", "celldoor2.png", "wallgrey.png", "ground.png")],
    ]),
}
PERRO = {   # GIF de Shepardskin -> tira PNG
    "dog_walkx1.gif": "perro_camina.png",
    "dog_stand_lookx1.gif": "perro_mira.png",
    "dog_sitx1.gif": "perro_sentado.png",
}


FONDO_PERRO = (164, 117, 160)   # color lila de fondo de los GIF: pasa a transparente


def gif_a_tira(origen, destino):
    cuadros = []
    for c in ImageSequence.Iterator(Image.open(origen)):
        a = np.array(c.convert("RGBA"))
        a[(a[..., :3] == FONDO_PERRO).all(axis=-1)] = 0
        cuadros.append(Image.fromarray(a))
    w = max(c.width for c in cuadros)
    h = max(c.height for c in cuadros)
    tira = Image.new("RGBA", (w * len(cuadros), h), (0, 0, 0, 0))
    for i, c in enumerate(cuadros):
        tira.paste(c, (i * w, h - c.height))
    tira.save(destino)
    return len(cuadros), (w, h)


def main():
    faltan = []
    for pack, (carpeta, archivos) in COPIAS.items():
        (DESTINO / carpeta).mkdir(parents=True, exist_ok=True)
        for origen, nombre in archivos:
            ruta = TERCEROS / pack / "extraido" / origen
            if not ruta.exists():
                faltan.append(ruta)
                continue
            shutil.copyfile(ruta, DESTINO / carpeta / nombre)
    perro = DESTINO / "shepardskin_perro"
    perro.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TERCEROS / "shepardskin_perro" / "LICENCIA.txt", perro / "LICENCIA.txt")
    for gif, png in PERRO.items():
        ruta = TERCEROS / "shepardskin_perro" / "extraido" / "dog" / gif
        if not ruta.exists():
            faltan.append(ruta)
            continue
        n, tam = gif_a_tira(ruta, perro / png)
        print(f"{png}: {n} cuadros de {tam[0]}x{tam[1]}")
    if faltan:
        print("No se encontraron (¿falta descomprimir el pack en extraido/?):", *faltan, sep="\n  ")
        sys.exit(1)
    print("Listo:", DESTINO)


if __name__ == "__main__":
    main()
