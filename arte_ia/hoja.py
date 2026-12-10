"""Paso 4 del flujo: hojas para elegir el estilo.

- pruebas/hojas/<estilo>_escena.png: maqueta de la calle del juego a 640x360 (fondo + carritos + personajes + HUD)
  ampliada x2, para ver el estilo como se vería jugando.
- pruebas/hojas/comparar_estilos.png: una fila por estilo con todos sus assets.
"""
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
VERSION = os.environ.get("VERSION", "v2")
ASSETS = AQUI / "pruebas" / VERSION / "assets"
HOJAS = AQUI / "pruebas" / VERSION / "hojas"


def abrir(eid, aid):
    ruta = ASSETS / eid / f"{aid}.png"
    return Image.open(ruta).convert("RGBA") if ruta.exists() else None


def escena(eid, nombre):
    lienzo = Image.new("RGBA", (640, 360), (20, 16, 28, 255))
    fondo = abrir(eid, "fondo_barrio")
    if fondo:
        lienzo.paste(fondo.resize((640, 300)), (0, 0))
    for aid, (x, y) in (("carrito_emoliente", (150, 214)), ("carrito_anticuchos", (470, 214)),
                        ("cuerwen", (300, 236)), ("yamila", (330, 238))):
        im = abrir(eid, aid)
        if im:                                              # (x, y) = los pies, como en el juego
            lienzo.alpha_composite(im, (x - im.width // 2, y - im.height))
    ui = abrir(eid, "interfaz")
    if ui:                                                  # la franja del HUD sale de la parte baja del kit de interfaz
        lienzo.paste(ui.resize((640, 360)).crop((0, 300, 640, 360)), (0, 300))
    mag = abrir(eid, "magoly")
    if mag:
        m = mag.resize((mag.width * 52 // mag.height, 52), Image.NEAREST)
        lienzo.alpha_composite(m, (640 - m.width - 6, 304))
    d = ImageDraw.Draw(lienzo)
    d.rectangle((0, 0, 8 + 6 * len(nombre), 12), fill=(0, 0, 0, 200))
    d.text((4, 1), nombre, fill=(255, 230, 0, 255))
    return lienzo.resize((1280, 720), Image.NEAREST)


def fila(eid, nombre, activos, alto=200):
    piezas = []
    for aid in activos:
        im = abrir(eid, aid)
        if im is None:
            continue
        k = max(1, alto // im.height)
        piezas.append(im.resize((im.width * k, im.height * k), Image.NEAREST))
    ancho = sum(p.width + 12 for p in piezas) + 220
    f = Image.new("RGBA", (max(ancho, 400), alto + 20), (70, 70, 78, 255))
    ImageDraw.Draw(f).text((10, 10), nombre, fill=(255, 255, 255, 255))
    x = 210
    for p in piezas:
        f.alpha_composite(p, (x, 10 + (alto - p.height) // 2))
        x += p.width + 12
    return f


def main():
    HOJAS.mkdir(parents=True, exist_ok=True)
    estilos = json.loads((AQUI / "estilos.json").read_text())["estilos"]
    activos = list(json.loads((AQUI / "activos.json").read_text())["activos"])
    filas = []
    for eid, e in estilos.items():
        escena(eid, e["nombre"]).save(HOJAS / f"{eid}_escena.png")
        filas.append(fila(eid, e["nombre"], [a for a in activos if a not in ("fondo_barrio", "fondo_playa", "interfaz")]))
    W = max(f.width for f in filas)
    hoja = Image.new("RGBA", (W, sum(f.height for f in filas)), (40, 40, 46, 255))
    y = 0
    for f in filas:
        hoja.alpha_composite(f, (0, y))
        y += f.height
    hoja.save(HOJAS / "comparar_personajes.png")
    print("Hojas en", HOJAS)


if __name__ == "__main__":
    main()
