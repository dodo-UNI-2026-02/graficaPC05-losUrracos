"""Láminas de evidencia: por cada .aseprite, Aseprite exporta sus capas y su paleta, y se arman en una imagen
(capa base | capa retoque | resultado | paleta) en assets_fuente/aseprite/evidencias/lamina_<nombre>.png.

Uso (desde la raíz del repo):  python assets_fuente/aseprite/scripts/laminas.py
"""
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[3]
AS = RAIZ / "assets_fuente" / "aseprite"
ASEPRITE = os.environ.get("ASEPRITE", r"D:\SteamLibrary\steamapps\common\Aseprite\Aseprite.exe")
TMP = Path(tempfile.mkdtemp(prefix="laminas_"))
PALETA_LUA = TMP / "paleta.lua"
PALETA_LUA.write_text('app.sprite.palettes[1]:saveAs(app.params.out)\n', encoding="utf-8")
FONDO, TABLERO = (58, 58, 66), ((150, 150, 160), (120, 120, 130))


def exportar(archivo):
    n = archivo.stem
    subprocess.run([ASEPRITE, "-b", str(archivo), "--split-layers", "--save-as",
                    str(TMP / f"{n}__{{layer}}__{{frame}}.png")], check=True)
    subprocess.run([ASEPRITE, "-b", str(archivo), "--save-as", str(TMP / f"{n}__resultado__{{frame}}.png")], check=True)
    subprocess.run([ASEPRITE, "-b", str(archivo), "--script-param", f"out={TMP / (n + '__paleta.png')}",
                    "--script", str(PALETA_LUA)], check=True)


def tablero(w, h, celda=4):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(0, h, celda):
        for x in range(0, w, celda):
            d.rectangle((x, y, x + celda - 1, y + celda - 1), fill=TABLERO[(x // celda + y // celda) % 2])
    return im


def lamina(archivo):
    n = archivo.stem
    exportar(archivo)
    cuadros = sorted({p.stem.rsplit("__", 1)[1] for p in TMP.glob(f"{n}__resultado__*.png")}, key=int)
    capas = sorted({p.stem.split("__")[1] for p in TMP.glob(f"{n}__*__*.png")} - {"resultado"})
    columnas = capas + ["resultado"]
    muestra = Image.open(TMP / f"{n}__resultado__{cuadros[0]}.png")
    w, h = muestra.size
    esc = max(1, min(8, 900 // (w * len(columnas)), 420 // h))
    pal = Image.open(TMP / f"{n}__paleta.png").convert("RGBA")
    colores = [pal.getpixel((x, 0)) for x in range(pal.width)]
    colores = [c for c in colores if c[3] > 0]
    sep, cab = 12, 22
    ancho = len(columnas) * (w * esc + sep) + sep
    alto_pal = 20 * ((len(colores) + 31) // 32) + cab
    out = Image.new("RGBA", (max(ancho, 32 * 20 + 2 * sep), cab + len(cuadros) * (h * esc + sep + 14) + alto_pal), FONDO)
    d = ImageDraw.Draw(out)
    d.text((sep, 5), f"{archivo.relative_to(AS)}  ·  capas de Aseprite y paleta ({len(colores)} colores)",
           fill=(255, 255, 255))
    y = cab
    for fr in cuadros:
        for i, col in enumerate(columnas):
            ruta = TMP / f"{n}__{col}__{fr}.png"
            x = sep + i * (w * esc + sep)
            d.text((x, y), col + (f"  (cuadro {int(fr) + 1})" if len(cuadros) > 1 else ""), fill=(230, 230, 120))
            fondo = tablero(w * esc, h * esc)
            if ruta.exists():
                fondo.alpha_composite(Image.open(ruta).convert("RGBA").resize((w * esc, h * esc), Image.NEAREST))
            out.alpha_composite(fondo, (x, y + 14))
        y += h * esc + sep + 14
    d.text((sep, y), "paleta", fill=(230, 230, 120))
    for i, c in enumerate(colores):
        x0, y0 = sep + (i % 32) * 20, y + 14 + (i // 32) * 20
        d.rectangle((x0, y0, x0 + 17, y0 + 17), fill=c, outline=(20, 20, 20))
    destino = AS / "evidencias" / f"lamina_{n}.png"
    destino.parent.mkdir(parents=True, exist_ok=True)
    out.save(destino)
    print("ok", destino.relative_to(RAIZ))


def main():
    for archivo in sorted(AS.rglob("*.aseprite")):
        lamina(archivo)


if __name__ == "__main__":
    main()
