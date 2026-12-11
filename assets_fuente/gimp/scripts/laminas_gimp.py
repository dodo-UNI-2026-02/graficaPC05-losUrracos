"""Láminas de evidencia de la interfaz: GIMP abre cada .xcf y exporta cada capa sola; aquí se arman en una imagen
(una casilla por capa, de abajo hacia arriba, y el resultado) en assets_fuente/gimp/evidencias/lamina_<pieza>.png.

Uso (desde la raíz del repo):  python assets_fuente/gimp/scripts/laminas_gimp.py
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[3]
INTERFAZ = RAIZ / "assets_fuente" / "gimp" / "interfaz"
EVID = RAIZ / "assets_fuente" / "gimp" / "evidencias"
GIMP = os.environ.get("GIMP_CONSOLE", r"D:\GIMP\bin\gimp-console-3.exe")
TMP = Path(tempfile.mkdtemp(prefix="capas_gimp_"))

EXPORTAR = r'''
import gi, json, os
gi.require_version("Gimp", "3.0")
from gi.repository import Gimp, Gio
indice = {}
for xcf in sorted(os.listdir(ENTRADA)):
    if not xcf.endswith(".xcf"):
        continue
    img = Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, Gio.File.new_for_path(os.path.join(ENTRADA, xcf)))
    capas = list(reversed(img.get_layers()))            # de abajo hacia arriba
    nombres = []
    for i, lay in enumerate(capas):
        sola = img.duplicate()
        for j, otra in enumerate(reversed(sola.get_layers())):
            otra.set_visible(j == i)
        sola.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE)
        ruta = os.path.join(SALIDA, f"{xcf[:-4]}__{i:02d}.png")
        Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, sola, Gio.File.new_for_path(ruta), None)
        sola.delete()
        nombres.append(lay.get_name())
    indice[xcf[:-4]] = nombres
    img.delete()
open(os.path.join(SALIDA, "indice.json"), "w", encoding="utf-8").write(json.dumps(indice, ensure_ascii=False))
print("CAPAS LISTAS")
'''


def tablero(w, h, c=6):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(0, h, c):
        for x in range(0, w, c):
            d.rectangle((x, y, x + c - 1, y + c - 1), fill=((150, 150, 160), (120, 120, 130))[(x // c + y // c) % 2])
    return im


def main():
    orden = (f"ENTRADA=r'{INTERFAZ.as_posix()}'; SALIDA=r'{TMP.as_posix()}'; " + "exec(" + repr(EXPORTAR) + ")")
    r = subprocess.run([GIMP, "-i", "--quit", "--batch-interpreter", "python-fu-eval", "-b", orden],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if "CAPAS LISTAS" not in r.stdout + r.stderr:
        raise SystemExit((r.stdout + r.stderr)[-2000:])
    indice = json.loads((TMP / "indice.json").read_text(encoding="utf-8"))
    EVID.mkdir(parents=True, exist_ok=True)
    for pieza, capas in indice.items():
        final = Image.open(INTERFAZ / f"{pieza}.png").convert("RGBA")
        w, h = final.size
        esc = max(1, min(10, 150 // h, 900 // w))
        cw, ch = w * esc, h * esc
        por_fila = max(1, 1000 // (cw + 12))
        casillas = capas + ["RESULTADO"]
        filas = (len(casillas) + por_fila - 1) // por_fila
        out = Image.new("RGBA", (min(len(casillas), por_fila) * (cw + 12) + 12, 26 + filas * (ch + 30)), (58, 58, 66))
        d = ImageDraw.Draw(out)
        d.text((12, 6), f"{pieza}.xcf  ·  {len(capas)} capas de GIMP (de abajo hacia arriba)", fill=(255, 255, 255))
        for k, nombre in enumerate(casillas):
            x, y = 12 + (k % por_fila) * (cw + 12), 26 + (k // por_fila) * (ch + 30)
            d.text((x, y), nombre[:28], fill=(230, 230, 120) if nombre != "RESULTADO" else (120, 255, 150))
            fondo = tablero(cw, ch)
            img = final if nombre == "RESULTADO" else Image.open(TMP / f"{pieza}__{k:02d}.png").convert("RGBA")
            fondo.alpha_composite(img.resize((cw, ch), Image.NEAREST))
            out.alpha_composite(fondo, (x, y + 14))
        out.save(EVID / f"lamina_{pieza}.png")
        print("ok", f"lamina_{pieza}.png")


if __name__ == "__main__":
    main()
