"""Láminas para comparar los assets entre tandas y estilos.

Uso:  python comparar.py            (se puede volver a correr cuando termine otra tanda)

Salida en comparacion/:
  <activo>.png        filas = tandas (código, v1, v2, v3...), columnas = estilos, ya al tamaño del juego (Aseprite)
  <activo>_crudo.png  lo mismo, pero con la imagen tal cual salió de Stable Diffusion
  00_resumen_<tanda>.png  todos los assets de una tanda en una sola hoja
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
PRUEBAS = AQUI / "pruebas"
SALIDA = AQUI / "comparacion"
ESTILOS = json.loads((AQUI / "estilos.json").read_text())["estilos"]
ACTIVOS = json.loads((AQUI / "activos.json").read_text())["activos"]
TANDAS = sorted(p.name for p in PRUEBAS.iterdir() if p.is_dir() and (p / "sd").exists())

FONDO = (52, 54, 62)
CELDA_FONDO = (78, 80, 90)
TEXTO = (245, 240, 220)
APAGADO = (140, 140, 150)
# tamaño de celda según el tipo de asset (ancho, alto)
CELDA = {"sprite": (300, 260), "retrato": (300, 330), "fondo": (520, 260), "ui": (520, 300)}
CARRITO = (420, 260)
MARGEN_IZQ, CABECERA = 190, 50


FUENTES = ["/usr/share/fonts/truetype/lato/Lato-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
           "C:/Windows/Fonts/arial.ttf"]


def fuente(t):
    for f in FUENTES:                       # la fuente por defecto de Pillow no tiene tildes
        if Path(f).exists():
            return ImageFont.truetype(f, t)
    return ImageFont.load_default(t)


def celda_de(activo_id):
    if activo_id.startswith("carrito"):
        return CARRITO
    return CELDA[ACTIVOS[activo_id]["tipo"]]


def encajar(im, w, h, pixel):
    """Escala para que entre en w×h; los assets del juego se agrandan con vecino más cercano (múltiplo entero)."""
    im = im.convert("RGBA")
    f = min(w / im.width, h / im.height)
    if pixel and f >= 1:
        f = int(f)
        return im.resize((im.width * f, im.height * f), Image.NEAREST)
    return im.resize((max(1, int(im.width * f)), max(1, int(im.height * f))), Image.LANCZOS)


def boceto_codigo(activo_id):
    for n in (f"{activo_id}_blanco", activo_id):
        p = AQUI / "bocetos" / f"{n}.png"
        if p.exists():
            return p
    return None


def imagen(tanda, estilo, activo_id, crudo):
    if crudo:
        hits = sorted((PRUEBAS / tanda / "sd" / estilo).glob(f"{activo_id}_s*.png"))
        return hits[0] if hits else None
    p = PRUEBAS / tanda / "assets" / estilo / f"{activo_id}.png"
    return p if p.exists() else None


def lamina(activo_id, crudo):
    cw, ch = celda_de(activo_id)
    estilos = list(ESTILOS)
    filas = ["código"] + TANDAS
    W = MARGEN_IZQ + cw * len(estilos)
    H = CABECERA + 40 + ch * len(filas)
    lam = Image.new("RGB", (W, H), FONDO)
    d = ImageDraw.Draw(lam)
    titulo = f"{activo_id}  ·  {'imagen cruda de Stable Diffusion' if crudo else 'al tamaño del juego (después de Aseprite), agrandado sin suavizar'}"
    d.text((12, 12), titulo, fill=TEXTO, font=fuente(22))
    for j, e in enumerate(estilos):
        d.text((MARGEN_IZQ + j * cw + 8, CABECERA + 10), ESTILOS[e]["nombre"], fill=TEXTO, font=fuente(18))
    for i, fila in enumerate(filas):
        y = CABECERA + 40 + i * ch
        d.text((12, y + ch // 2 - 10), fila, fill=TEXTO, font=fuente(22))
        for j, e in enumerate(estilos):
            x = MARGEN_IZQ + j * cw
            d.rectangle([x + 4, y + 4, x + cw - 4, y + ch - 4], fill=CELDA_FONDO)
            if fila == "código":
                ruta = boceto_codigo(activo_id) if j == 0 else None
                if j == 1:
                    d.text((x + 12, y + ch // 2 - 10), "← así está hoy en el juego", fill=APAGADO, font=fuente(16))
            else:
                ruta = imagen(fila, e, activo_id, crudo)
                if ruta is None:
                    d.text((x + 12, y + ch // 2 - 10), "(no generado)", fill=APAGADO, font=fuente(16))
            if ruta is None:
                continue
            im = encajar(Image.open(ruta), cw - 16, ch - 16, pixel=(not crudo and fila != "código"))
            lam.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2), im)
    return lam


def resumen(tanda):
    """Todos los assets de una tanda: filas = estilos, columnas = assets (al tamaño del juego)."""
    estilos = [e for e in ESTILOS if (PRUEBAS / tanda / "assets" / e).exists()]
    activos = list(ACTIVOS)
    anchos = [celda_de(a)[0] * 0.7 for a in activos]
    ch = 220
    W = int(MARGEN_IZQ + sum(anchos))
    H = CABECERA + 30 + ch * len(estilos)
    lam = Image.new("RGB", (W, H), FONDO)
    d = ImageDraw.Draw(lam)
    d.text((12, 12), f"Tanda {tanda} · todos los assets al tamaño del juego", fill=TEXTO, font=fuente(22))
    x = MARGEN_IZQ
    for a, cw in zip(activos, anchos):
        d.text((x + 6, CABECERA + 6), a, fill=TEXTO, font=fuente(15))
        x += cw
    for i, e in enumerate(estilos):
        y = CABECERA + 30 + i * ch
        d.text((12, y + ch // 2 - 10), ESTILOS[e]["nombre"], fill=TEXTO, font=fuente(16))
        x = MARGEN_IZQ
        for a, cw in zip(activos, anchos):
            cw = int(cw)
            d.rectangle([x + 3, y + 3, x + cw - 3, y + ch - 3], fill=CELDA_FONDO)
            ruta = imagen(tanda, e, a, crudo=False)
            if ruta:
                im = encajar(Image.open(ruta), cw - 12, ch - 12, pixel=True)
                lam.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2), im)
            x += cw
    return lam


def main():
    SALIDA.mkdir(exist_ok=True)
    for a in ACTIVOS:
        lamina(a, crudo=False).save(SALIDA / f"{a}.png")
        lamina(a, crudo=True).save(SALIDA / f"{a}_crudo.png")
    for t in TANDAS:
        resumen(t).save(SALIDA / f"00_resumen_{t}.png")
    print(f"Láminas en {SALIDA} ({len(list(SALIDA.glob('*.png')))} imágenes)")


if __name__ == "__main__":
    main()
