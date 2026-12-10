"""Arma los .aseprite de evidencia (capa base + capa retoque) con Aseprite por línea de comandos.

Uso (desde la raíz del repo):  python assets_fuente/aseprite/scripts/armar_aseprite.py
Necesita haber corrido antes famosos.py, magoly.py y objetos.py.
"""
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]
AS = RAIZ / "assets_fuente" / "aseprite"
LUA = AS / "scripts" / "capas.lua"
ASEPRITE = os.environ.get("ASEPRITE", r"D:\SteamLibrary\steamapps\common\Aseprite\Aseprite.exe")
TMP = Path(tempfile.mkdtemp(prefix="capas_"))


def diferencia(base, final, nombre):
    """PNG con solo los píxeles de `final` que no están igual en `base`."""
    b = np.array(Image.open(base).convert("RGBA")) if base else None
    f = np.array(Image.open(final).convert("RGBA"))
    d = f.copy()
    if b is not None:
        igual = (b == f).all(axis=-1)
        d[igual] = 0
        borrado = (b[..., 3] > 0) & (f[..., 3] == 0)          # lo que el retoque quitó (p. ej. la pluma)
        d[borrado] = 0
    ruta = TMP / f"{nombre}.png"
    Image.fromarray(d).save(ruta)
    return ruta


def base_sin_borrados(base, finales, nombre):
    """La base sin los píxeles que el retoque borró (si no, se verían debajo de la capa de retoque)."""
    if not base:
        return None
    b = np.array(Image.open(base).convert("RGBA"))
    for f in finales:
        b[np.array(Image.open(f).convert("RGBA"))[..., 3] == 0] = 0
    ruta = TMP / f"{nombre}_base.png"
    Image.fromarray(b).save(ruta)
    return ruta


def armar(salida, base, finales, nombres=None, grid=None):
    retoques = [diferencia(base, f, f"{salida.stem}_{i}") for i, f in enumerate(finales)]
    base = base_sin_borrados(base, finales, salida.stem)
    args = [ASEPRITE, "-b",
            "--script-param", f"base={base or ''}",
            "--script-param", f"out={salida}",
            "--script-param", "retoques=" + ";".join(str(r) for r in retoques),
            "--script-param", "nombres=" + ";".join(nombres or []),
            "--script-param", f"grid={grid or ''}",
            "--script", str(LUA)]
    subprocess.run(args, check=True)
    print("ok", salida.relative_to(RAIZ))


def main():
    fam = AS / "famosos"
    for png in sorted(fam.glob("*_base.png")):
        fid = png.stem[:-5]
        armar(fam / f"{fid}.aseprite", png, [fam / f"{fid}.png"], grid="32x48")
    mag = AS / "magoly"
    caras = ["normal", "entreabierta", "hablando", "o"]
    armar(mag / "magoly.aseprite", mag / "magoly_base.png", [mag / f"{c}.png" for c in caras], caras)
    veh = AS / "vehiculos"
    for n in ("combi", "combi_navidad"):
        armar(veh / f"{n}.aseprite", None, [veh / f"{n}.png"])
    car = AS / "carritos"
    tipos = ["anticuchos", "salchipapas", "emoliente", "helados"]
    armar(car / "carritos.aseprite", None, [car / f"{t}.png" for t in tipos], tipos)


if __name__ == "__main__":
    main()
