"""Paso 3 del flujo: de la imagen de SD al asset del juego.

1. Python: quita el fondo liso (sprites y retrato), recorta, reduce al tamaño del juego y, en el estilo diario,
   corre un poco los colores (misregistro de imprenta).
2. Aseprite (por línea de comandos): paleta propia del estilo, tramado y contorno -> .aseprite editable + .png.

Uso: python postprocesar.py [--estilos ...] [--activos ...]
Salida: pruebas/assets/<estilo>/<activo>.png y .aseprite; pruebas/paletas/<estilo>.gpl
"""
import argparse
import json
import os
import subprocess
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
ASEPRITE = Path(os.environ.get("ASEPRITE", "/mnt/datos1TB/SteamLibrary/steamapps/common/Aseprite/aseprite"))
VERSION = os.environ.get("VERSION", "v2")   # cada tanda en su carpeta: pruebas/v1, pruebas/v2...
SD_DIR = AQUI / "pruebas" / VERSION / "sd"
OUT = AQUI / "pruebas" / VERSION / "assets"
PALETAS = AQUI / "pruebas" / VERSION / "paletas"


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def escribir_gpl(nombre, colores, ruta):
    lineas = ["GIMP Palette", f"Name: {nombre}", "#"]
    lineas += [f"{r:3d} {g:3d} {b:3d}\t{h}" for h in colores for r, g, b in [hex_rgb(h)]]
    ruta.write_text("\n".join(lineas) + "\n")


def quitar_fondo(img, tol=48):
    """Relleno desde los bordes: lo que se parece al color del borde pasa a transparente."""
    a = np.asarray(img.convert("RGB")).astype(int)
    h, w, _ = a.shape
    borde = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    ref = np.median(borde, axis=0)
    parecido = np.abs(a - ref).sum(axis=2) < tol
    fuera = np.zeros((h, w), bool)
    cola = deque([(y, x) for x in range(w) for y in (0, h - 1)] + [(y, x) for y in range(h) for x in (0, w - 1)])
    while cola:
        y, x = cola.popleft()
        if 0 <= y < h and 0 <= x < w and not fuera[y, x] and parecido[y, x]:
            fuera[y, x] = True
            cola.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
    rgba = np.dstack([a, np.where(fuera, 0, 255)]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def quitar_manchas(img, minimo=0.03):
    """Deja solo las piezas grandes (borra el confeti y las manchitas sueltas que inventa SD)."""
    al = np.asarray(img.getchannel("A")) > 128
    chico = al[::4, ::4]
    h, w = chico.shape
    etiqueta = np.zeros((h, w), int)
    areas = [0]
    for y0 in range(h):
        for x0 in range(w):
            if chico[y0, x0] and not etiqueta[y0, x0]:
                n = len(areas)
                areas.append(0)
                cola = deque([(y0, x0)])
                etiqueta[y0, x0] = n
                while cola:
                    y, x = cola.popleft()
                    areas[n] += 1
                    for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= yy < h and 0 <= xx < w and chico[yy, xx] and not etiqueta[yy, xx]:
                            etiqueta[yy, xx] = n
                            cola.append((yy, xx))
    if len(areas) <= 1:
        return img
    grande = max(areas)
    validas = np.array([a >= minimo * grande for a in areas])
    validas[0] = False
    mascara = np.repeat(np.repeat(validas[etiqueta], 4, 0), 4, 1)[:al.shape[0], :al.shape[1]]
    a = np.asarray(img).copy()
    a[..., 3] = np.where(mascara & al, 255, 0)
    return Image.fromarray(a, "RGBA")


def recortar(img):
    caja = img.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
    return img.crop(caja) if caja else img


def reducir(img, final):
    w, h = final
    if w == 0:
        w = max(1, round(img.width * h / img.height))
    if h == 0:
        h = max(1, round(img.height * w / img.width))
    if img.mode == "RGBA":                     # sin bordes semitransparentes: el pixel art quiere alfa duro
        r = img.resize((w, h), Image.LANCZOS)
        al = r.getchannel("A").point(lambda v: 255 if v > 110 else 0)
        r.putalpha(al)
        return r
    return img.resize((w, h), Image.LANCZOS)


def misregistro(img, d):
    """Corre el canal rojo y el azul en sentidos opuestos, como una imprenta mal calibrada."""
    a = np.asarray(img).copy()
    a[..., 0] = np.roll(a[..., 0], d, axis=1)
    a[..., 2] = np.roll(a[..., 2], -d, axis=0)
    return Image.fromarray(a, img.mode)


def procesar(estilo_id, estilo, activo_id, activo, semilla=11):
    fuente = SD_DIR / estilo_id / f"{activo_id}_s{semilla}.png"
    if not fuente.exists():
        return None
    img = Image.open(fuente).convert("RGB")
    if activo["tipo"] in ("sprite", "retrato"):
        img = recortar(quitar_manchas(quitar_fondo(img)))
    final = activo["final"]
    if activo["tipo"] == "retrato":            # el retrato va en su tarjeta: se rellena el ancho exacto
        img = reducir(img, (final[0], 0))
    else:
        img = reducir(img, final)
    post = estilo.get("post", {})
    grande = activo["tipo"] != "sprite"          # en sprites chiquitos el tramado y el misregistro solo ensucian
    if post.get("misregistro") and grande:
        img = misregistro(img, post["misregistro"])
    destino = OUT / estilo_id
    destino.mkdir(parents=True, exist_ok=True)
    previo = destino / f"{activo_id}_previo.png"
    img.save(previo)
    gpl = PALETAS / f"{estilo_id}.gpl"
    lleva_contorno = activo["tipo"] in ("sprite", "retrato")
    cmd = [str(ASEPRITE), "-b",
           "--script-param", f"entrada={previo}", "--script-param", f"paleta={gpl}",
           "--script-param", f"salida={destino / activo_id}",
           "--script-param", f"tramado={'ordered' if post.get('tramado') and grande else ''}",
           "--script-param", f"contorno={post.get('contorno', '') if lleva_contorno else ''}",
           "--script-param", f"grosor={post.get('grosor', 1)}",
           "--script", str(AQUI / "aseprite" / "paletizar.lua")]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not (destino / f"{activo_id}.png").exists():
        print(r.stdout[-800:], r.stderr[-800:])
        raise SystemExit(f"Aseprite falló en {estilo_id}/{activo_id}")
    return destino / f"{activo_id}.png"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--estilos", default="")
    ap.add_argument("--activos", default="")
    a = ap.parse_args()
    estilos = json.loads((AQUI / "estilos.json").read_text())["estilos"]
    activos = json.loads((AQUI / "activos.json").read_text())["activos"]
    PALETAS.mkdir(parents=True, exist_ok=True)
    for eid, e in estilos.items():
        escribir_gpl(e["nombre"], e["paleta"], PALETAS / f"{eid}.gpl")
    for eid in (a.estilos.split(",") if a.estilos else estilos):
        for aid in (a.activos.split(",") if a.activos else activos):
            r = procesar(eid, estilos[eid], aid, activos[aid])
            print(f"{eid}/{aid}: {'listo' if r else 'sin imagen de SD todavía'}")


if __name__ == "__main__":
    main()
