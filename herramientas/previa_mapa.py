"""Maqueta de Ampay TV dibujada por código (sin IA), solo para ver la composición.

Genera en ../previa/:
  mapa_dia.png, mapa_noche.png   la pantalla única (640x360 escalada x2) con el visor
  al_aire.png                    cómo sale la foto en el programa
  portada_uju.png                portada del diario chicha
  personajes.png                 hoja con los personajes a x4
Uso: python herramientas/previa_mapa.py   (desde AmpayTV/)
"""
from pathlib import Path
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "previa"
SALIDA.mkdir(exist_ok=True)
W, H = 640, 360
FUENTES = Path("C:/Windows/Fonts")


def fuente(nombre, tam):
    try:
        return ImageFont.truetype(str(FUENTES / nombre), tam)
    except OSError:
        return ImageFont.load_default()


F_CHICA = fuente("consolab.ttf", 9)
F_MEDIA = fuente("arialbd.ttf", 12)
F_IMPACT = fuente("impact.ttf", 22)

# Colores chicha (fluorescentes) + base de ciudad
ROSA, AMARILLO, VERDE, NARANJA = (255, 46, 136), (255, 230, 0), (0, 230, 118), (255, 122, 0)
CIAN, MORADO, ROJO = (0, 208, 255), (138, 43, 226), (230, 30, 40)
TINTA, BLANCO = (20, 16, 28), (250, 246, 236)
PIEL = [(240, 200, 160), (205, 150, 110), (160, 105, 70), (120, 80, 55)]

# ---------------------------------------------------------------- personajes
# (nombre, piel, pelo, polo, pantalón, mirando, x, y_pies, famoso, accesorio)
PERSONAJES = [
    ("Paulin Warrior", 2, (25, 20, 20), (240, 240, 240), (30, 30, 60), "R", 112, 128, True, "gorra"),
    ("Yamila Fuego", 0, (120, 40, 20), ROSA, (40, 20, 40), "L", 128, 128, True, "pelo_largo"),
    ("Cristian Domingo", 1, (20, 15, 15), (30, 30, 30), (30, 30, 30), "D", 300, 132, True, "lentes"),
    ("La Morsita", 3, (15, 10, 10), (200, 20, 30), (240, 240, 240), "L", 520, 136, True, "corte"),
    ("Gato Habana", 1, (80, 60, 40), (60, 120, 200), (200, 190, 160), "R", 545, 268, True, "corte"),
    ("Brenda Brillo", 0, (240, 210, 90), AMARILLO, (20, 20, 20), "L", 560, 268, True, "pelo_largo"),
]
EXTRAS = [  # gente común
    (0, (60, 40, 30), VERDE, (50, 50, 80), "D", 40, 186), (2, (20, 20, 20), NARANJA, (40, 40, 40), "R", 190, 176),
    (1, (30, 25, 20), (120, 120, 130), (30, 30, 60), "L", 380, 190), (3, (10, 10, 10), CIAN, (60, 40, 30), "R", 450, 168),
    (0, (90, 50, 20), (230, 230, 230), (40, 60, 120), "D", 250, 262), (2, (20, 20, 20), MORADO, (40, 40, 40), "D", 275, 268),
    (1, (40, 30, 20), (200, 80, 40), (30, 30, 30), "D", 300, 264), (3, (15, 10, 10), (90, 160, 90), (50, 50, 50), "D", 325, 270),
    (0, (150, 90, 40), ROSA, (30, 30, 50), "L", 610, 182), (2, (20, 20, 20), (240, 240, 240), (20, 20, 20), "R", 80, 210),
]


def persona(d, x, y, piel, pelo, polo, pant, mira="D", acc=None):
    """Personaje chibi de ~22 px con los pies en (x, y), visto en 3/4."""
    d.ellipse([x - 6, y - 2, x + 6, y + 2], fill=(0, 0, 0, 90))            # sombra
    d.rectangle([x - 3, y - 6, x - 1, y - 1], fill=pant)                  # piernas
    d.rectangle([x + 1, y - 6, x + 3, y - 1], fill=pant)
    d.rectangle([x - 4, y - 13, x + 4, y - 6], fill=polo)                 # torso
    d.rectangle([x - 6, y - 12, x - 5, y - 7], fill=piel)                 # brazos
    d.rectangle([x + 5, y - 12, x + 6, y - 7], fill=piel)
    d.rectangle([x - 4, y - 21, x + 4, y - 14], fill=piel)                # cabeza
    if acc == "pelo_largo":
        d.rectangle([x - 5, y - 23, x + 5, y - 19], fill=pelo)
        lado = -5 if mira != "L" else 4
        d.rectangle([x + lado, y - 19, x + lado + 1, y - 11], fill=pelo)
        if mira == "D":
            d.rectangle([x + 4, y - 19, x + 5, y - 11], fill=pelo)
    else:
        d.rectangle([x - 4, y - 23, x + 4, y - 20], fill=pelo)
    if acc == "gorra":
        d.rectangle([x - 5, y - 24, x + 5, y - 21], fill=(230, 30, 40))
        dx = 4 if mira == "R" else (-8 if mira == "L" else -2)
        d.rectangle([x + dx, y - 21, x + dx + 4, y - 20], fill=(230, 30, 40))
    ojos = {"D": [x - 2, x + 2], "R": [x + 2, x + 4], "L": [x - 4, x - 2]}[mira]
    for ox in ojos:
        d.point((ox, y - 17), fill=TINTA)
    if acc == "lentes":
        d.rectangle([x - 4, y - 18, x + 4, y - 17], fill=TINTA)


# ---------------------------------------------------------------- escenario
def edificio(d, x0, x1, y0, y1, pared, techo, puerta, ventanas_luz):
    d.rectangle([x0, y0 - 8, x1, y0], fill=techo)                         # techo (visto desde arriba)
    d.rectangle([x0, y0, x1, y1], fill=pared)                              # fachada
    d.line([x0, y0, x1, y0], fill=tuple(max(0, c - 50) for c in pared), width=2)
    ventanas = []
    for vx in range(x0 + 10, x1 - 14, 22):
        for vy in range(y0 + 8, y1 - 34, 18):
            d.rectangle([vx, vy, vx + 10, vy + 10], fill=(60, 70, 90))
            ventanas.append((vx, vy))
    cx = (x0 + x1) // 2
    d.rectangle([cx - 10, y1 - 24, cx + 10, y1], fill=puerta)
    return ventanas


def dibujar_escenario(noche):
    base = Image.new("RGBA", (W, H), (135, 190, 230, 255))
    luces = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, dl = ImageDraw.Draw(base), ImageDraw.Draw(luces)

    # cielo y cerros de fondo
    d.polygon([(0, 22), (90, 8), (200, 18), (330, 4), (470, 16), (640, 6), (640, 30), (0, 30)], fill=(150, 140, 125))

    # suelo: veredas y pista
    d.rectangle([0, 112, W, 140], fill=(190, 185, 175))
    d.rectangle([0, 140, W, 202], fill=(70, 70, 78))
    for x in range(0, W, 28):
        d.rectangle([x, 170, x + 14, 172], fill=(240, 220, 120))
    d.rectangle([0, 202, W, 222], fill=(190, 185, 175))
    d.rectangle([0, 222, W, 300], fill=(170, 160, 140))
    for x in range(0, W, 16):                                              # bordes de vereda
        d.line([x, 140, x + 8, 140], fill=(230, 230, 225))
        d.line([x, 202, x + 8, 202], fill=(230, 230, 225))

    # fila de arriba: hotel, discoteca, estadio
    v1 = edificio(d, 15, 205, 30, 112, (200, 170, 140), (120, 60, 50), (90, 50, 30), noche)
    v2 = edificio(d, 225, 415, 30, 112, (40, 30, 55), (25, 20, 35), (15, 10, 20), noche)
    d.rectangle([440, 22, 628, 112], fill=(150, 150, 160))                 # estadio
    for ax in range(452, 620, 24):
        d.rectangle([ax, 60, ax + 14, 112], fill=(90, 90, 105))
        d.pieslice([ax, 52, ax + 14, 68], 180, 360, fill=(90, 90, 105))
    for tx in (446, 612):                                                  # torres de luz
        d.rectangle([tx, 0, tx + 4, 30], fill=(80, 80, 90))
        d.rectangle([tx - 4, 0, tx + 8, 6], fill=(240, 240, 200))

    # fila de abajo: quiosco, plaza con tele, restaurante
    d.rectangle([25, 228, 150, 292], fill=(30, 110, 60))                   # quiosco
    d.rectangle([20, 222, 155, 234], fill=AMARILLO)
    for i, col in enumerate([BLANCO, (255, 220, 220), BLANCO, (230, 240, 255), BLANCO]):
        px = 34 + i * 23
        d.rectangle([px, 244, px + 18, 268], fill=col)
        d.rectangle([px + 2, 247, px + 16, 252], fill=ROJO if i % 2 == 0 else (30, 60, 200))
        d.rectangle([px + 3, 255, px + 15, 265], fill=(120, 120, 120))
    d.rectangle([180, 226, 450, 298], fill=(90, 160, 80))                  # plaza
    d.ellipse([290, 236, 340, 256], fill=(120, 170, 220), outline=(200, 200, 200))  # pileta
    d.rectangle([346, 224, 350, 262], fill=(60, 60, 60))                    # tele en poste
    d.rectangle([330, 206, 400, 240], fill=(30, 30, 30))
    d.rectangle([334, 210, 396, 236], fill=(80, 140, 220))
    for bx in (200, 410):
        d.rectangle([bx, 280, bx + 26, 284], fill=(120, 80, 40))
    d.rectangle([470, 236, 628, 296], fill=(230, 220, 200))                # restaurante
    for i in range(8):
        d.rectangle([470 + i * 20, 226, 480 + i * 20, 238], fill=ROJO)
        d.rectangle([480 + i * 20, 226, 490 + i * 20, 238], fill=BLANCO)
    for mx in (500, 600):
        d.ellipse([mx - 9, 272, mx + 9, 282], fill=(200, 160, 110))

    # personajes (ordenados por y para que los de abajo tapen a los de arriba)
    figuras = [(p[7], "f", p) for p in PERSONAJES] + [(e[6], "e", e) for e in EXTRAS]
    for _, tipo, p in sorted(figuras, key=lambda t: t[0]):
        if tipo == "f":
            _, pi, pelo, polo, pant, mira, x, y, _, acc = p
        else:
            pi, pelo, polo, pant, mira, x, y = p
            acc = None
        persona(d, x, y, PIEL[pi], pelo, polo, pant, mira, acc)

    # luces: letreros de neón siempre; ventanas encendidas solo de noche
    def neon(texto, x, y, col, f=F_MEDIA):
        if noche:
            for r in (2, 1):
                dl.text((x, y), texto, font=f, fill=col + (90,), stroke_width=r, stroke_fill=col + (70,))
        dl.text((x, y), texto, font=f, fill=col + (255,))
    if noche:
        rnd = random.Random(3)
        for vx, vy in v1 + v2:
            if rnd.random() < 0.6:
                dl.rectangle([vx, vy, vx + 10, vy + 10], fill=(255, 220, 120, 255))
    dl.rectangle([60, 34, 160, 50], fill=(60, 20, 30, 255))
    neon("HOTEL PASIÓN", 64, 35, ROSA)
    dl.rectangle([262, 34, 380, 50], fill=(10, 5, 15, 255))
    neon("DISCO LA CUMBIA", 266, 35, CIAN)
    neon("ESTADIO NACIONAL", 474, 30, AMARILLO, F_CHICA)
    neon("UJÚ · TROMBA", 38, 223, TINTA if not noche else ROSA, F_CHICA)
    neon("CEVICHERÍA", 516, 286, ROJO, F_CHICA)
    if noche:
        for tx in (446, 612):
            dl.polygon([(tx + 2, 4), (tx - 22, 110), (tx + 26, 110)], fill=(255, 250, 200, 22))
        dl.rectangle([334, 210, 396, 236], fill=(140, 200, 255, 255))      # la tele brilla
        dl.text((338, 216), "AMPAY TV", font=F_CHICA, fill=ROSA + (255,))
    else:
        d.text((338, 216), "AMPAY TV", font=F_CHICA, fill=ROSA)

    if noche:
        base = ImageChops.multiply(base, Image.new("RGBA", (W, H), (85, 90, 150, 255)))
    return Image.alpha_composite(base, luces)


def interfaz(img, noche):
    d = ImageDraw.Draw(img)
    # nombres de los famosos
    subir = {"Yamila Fuego": 11, "Brenda Brillo": 11}  # nombres apilados para que no se tapen
    for nombre, *_, mira, x, y, famoso, _acc in PERSONAJES:
        tw = d.textlength(nombre, font=F_CHICA)
        ty = y - 36 - subir.get(nombre, 0)
        d.rectangle([x - tw / 2 - 2, ty, x + tw / 2 + 2, ty + 10], fill=(20, 16, 28, 200))
        d.text((x - tw / 2, ty), nombre, font=F_CHICA, fill=AMARILLO)
    # burbujas de chisme en la plaza
    for bx, by in ((236, 226), (292, 232), (318, 226)):
        d.rounded_rectangle([bx, by, bx + 16, by + 10], 3, fill=BLANCO, outline=TINTA)
        d.text((bx + 3, by - 1), "?!", font=F_CHICA, fill=ROSA)
    # visor de la cámara sobre la puerta del hotel
    x0, y0, x1, y1 = 82, 78, 160, 140
    for (cx, cy, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([cx, cy, cx + 10 * sx, cy], fill=BLANCO, width=2)
        d.line([cx, cy, cx, cy + 10 * sy], fill=BLANCO, width=2)
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    d.line([mx - 4, my, mx + 4, my], fill=BLANCO)
    d.line([mx, my - 4, mx, my + 4], fill=BLANCO)
    d.ellipse([x0 + 4, y1 - 11, x0 + 9, y1 - 6], fill=ROJO)
    d.text((x0 + 12, y1 - 13), "REC", font=F_CHICA, fill=BLANCO)
    d.rectangle([x1 + 6, y0, x1 + 84, y0 + 34], fill=(20, 16, 28, 220))
    d.text((x1 + 10, y0 + 2), "AMPAYÓMETRO", font=F_CHICA, fill=AMARILLO)
    d.rectangle([x1 + 10, y0 + 15, x1 + 80, y0 + 22], outline=BLANCO)
    d.rectangle([x1 + 11, y0 + 16, x1 + 11 + 60, y0 + 21], fill=ROSA)
    d.text((x1 + 10, y0 + 23), "♥ 87%  + hotel", font=F_CHICA, fill=BLANCO)

    # franja inferior (HUD)
    d.rectangle([0, 300, W, H], fill=TINTA)
    d.line([0, 300, W, 300], fill=ROSA, width=2)
    d.text((10, 306), f"DÍA 3 · {'NOCHE' if noche else 'TARDE'}", font=F_MEDIA, fill=BLANCO)
    d.text((10, 324), "quedan 0:27", font=F_MEDIA, fill=AMARILLO)
    d.text((170, 306), "RATING", font=F_CHICA, fill=BLANCO)
    d.rectangle([170, 318, 330, 330], outline=BLANCO)
    d.rectangle([171, 319, 171 + 95, 329], fill=VERDE)
    d.line([300, 316, 300, 332], fill=AMARILLO, width=2)
    d.text((170, 334), "12.4 pts   meta 20", font=F_CHICA, fill=(200, 200, 200))
    d.text((360, 306), "DENUNCIAS", font=F_CHICA, fill=BLANCO)
    for i in range(3):
        col = ROJO if i == 0 else (70, 60, 80)
        d.rectangle([360 + i * 18, 320, 372 + i * 18, 336], fill=col)
        d.line([362 + i * 18, 325, 370 + i * 18, 325], fill=BLANCO)
        d.line([362 + i * 18, 329, 370 + i * 18, 329], fill=BLANCO)
    d.text((440, 306), "ROLLO", font=F_CHICA, fill=BLANCO)
    for i in range(3):
        col = AMARILLO if i < 2 else (70, 60, 80)
        d.rectangle([440 + i * 16, 320, 452 + i * 16, 336], fill=col, outline=BLANCO)
    d.rounded_rectangle([524, 306, 632, 350], 6, fill=ROSA)
    d.text((534, 308), "AMPAY", font=F_IMPACT, fill=AMARILLO, stroke_width=2, stroke_fill=TINTA)
    d.text((588, 332), "TV", font=F_MEDIA, fill=BLANCO)
    return img


# ---------------------------------------------------------------- filtros de la foto (como en clase)
def filtro_tv(img):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    a += np.random.default_rng(1).normal(0, 14, a.shape)                   # grano
    a[::2] *= 0.78                                                         # líneas de barrido
    a[..., 0] = np.roll(a[..., 0], 2, axis=1)                              # corrimiento de color (VHS)
    yy, xx = np.mgrid[0:h, 0:w]
    vin = 1 - 0.55 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    a *= np.clip(vin, 0.2, 1)[..., None]                                   # viñeta
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def filtro_periodico(img):
    g = np.asarray(img.convert("L")).astype(np.float32)
    g = (g - g.mean()) * 2.2 + 128                                         # contraste alto
    rng = np.random.default_rng(2)
    g = np.where(g + rng.normal(0, 10, g.shape) > 128, 245, 25)            # tramado de imprenta
    return Image.fromarray(g.astype(np.uint8)).convert("RGB")


def al_aire(noche_img):
    foto = noche_img.crop((82, 78, 160, 140)).resize((312, 248), Image.NEAREST)
    foto = filtro_tv(foto)
    tv = Image.new("RGB", (W, H), ROSA)
    d = ImageDraw.Draw(tv)
    for i in range(-H, W, 40):                                             # fondo de rayas chicha
        d.polygon([(i, H), (i + 20, H), (i + 20 + H, 0), (i + H, 0)], fill=(255, 90, 160))
    d.rectangle([150, 34, 490, 300], fill=TINTA)
    tv.paste(foto, (164, 44))
    sello = Image.new("RGBA", (220, 70), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sello)
    ds.rounded_rectangle([2, 2, 218, 68], 8, outline=ROJO, width=5)
    ds.text((18, 4), "¡AMPAY!", font=fuente("impact.ttf", 54), fill=ROJO)
    sello = sello.rotate(14, expand=True, resample=Image.BICUBIC)
    tv.paste(sello, (330, 190), sello)
    d.rectangle([12, 12, 96, 34], fill=ROJO)
    d.text((20, 13), "EN VIVO", font=fuente("arialbd.ttf", 16), fill=BLANCO)
    d.ellipse([84, 18, 92, 26], fill=BLANCO)
    d.rounded_rectangle([510, 10, 630, 54], 6, fill=AMARILLO)
    d.text((520, 12), "AMPAY", font=F_IMPACT, fill=ROSA, stroke_width=2, stroke_fill=TINTA)
    d.text((594, 36), "TV", font=F_MEDIA, fill=TINTA)
    d.rectangle([0, 306, W, 350], fill=AMARILLO)
    d.rectangle([0, 306, 120, 350], fill=ROJO)
    d.text((12, 316), "EXCLUSIVO", font=fuente("impact.ttf", 20), fill=BLANCO)
    d.text((132, 310), "¡PAULIN WARRIOR EN ATRACA", font=fuente("impact.ttf", 18), fill=TINTA)
    d.text((132, 330), "A LA SALIDA DEL HOTEL PASIÓN!", font=fuente("impact.ttf", 14), fill=TINTA)
    d.rectangle([506, 260, 628, 296], fill=TINTA)
    d.text((514, 262), "RATING", font=F_CHICA, fill=BLANCO)
    d.text((514, 274), "14.2 ▲ +1.8", font=fuente("arialbd.ttf", 14), fill=VERDE)
    return tv


def portada(noche_img):
    p = Image.new("RGB", (320, 420), BLANCO)
    d = ImageDraw.Draw(p)
    d.rectangle([0, 0, 320, 70], fill=ROJO)
    d.text((14, 0), "UJÚ!", font=fuente("impact.ttf", 66), fill=AMARILLO, stroke_width=3, stroke_fill=TINTA)
    d.text((176, 12), "S/ 0.50", font=F_MEDIA, fill=BLANCO)
    d.text((176, 30), "el diario que", font=F_CHICA, fill=BLANCO)
    d.text((176, 42), "TODO lo sabe", font=F_CHICA, fill=BLANCO)
    foto = filtro_periodico(noche_img.crop((82, 78, 160, 140)).resize((292, 232), Image.NEAREST))
    p.paste(foto, (14, 80))
    d.rectangle([14, 80, 306, 312], outline=TINTA, width=2)
    d.text((14, 316), "¡LE SACÓ LA", font=fuente("impact.ttf", 40), fill=TINTA)
    d.text((14, 360), "VUELTA!", font=fuente("impact.ttf", 46), fill=ROJO)
    d.rectangle([200, 368, 306, 410], fill=AMARILLO)
    d.text((206, 372), "Paulin y Yamila", font=F_CHICA, fill=TINTA)
    d.text((206, 386), "pescados en el", font=F_CHICA, fill=TINTA)
    d.text((206, 398), "hotel  pág. 4", font=F_CHICA, fill=TINTA)
    return p


def hoja_personajes():
    n = len(PERSONAJES)
    hoja = Image.new("RGBA", (n * 40, 52), (40, 34, 52, 255))
    d = ImageDraw.Draw(hoja)
    for i, (nombre, pi, pelo, polo, pant, _m, *_r, acc) in enumerate(PERSONAJES):
        for j, mira in enumerate("DR"):
            persona(d, i * 40 + 12 + j * 16, 46, PIEL[pi], pelo, polo, pant, mira, acc)
    hoja = hoja.resize((hoja.width * 4, hoja.height * 4), Image.NEAREST)
    d = ImageDraw.Draw(hoja)
    for i, (nombre, *_r) in enumerate(PERSONAJES):
        d.text((i * 160 + 6, 4), nombre, font=fuente("arialbd.ttf", 14), fill=AMARILLO)
    return hoja


if __name__ == "__main__":
    for noche, nombre in ((False, "mapa_dia.png"), (True, "mapa_noche.png")):
        esc = dibujar_escenario(noche)
        if noche:
            esc_noche = esc.copy()
        interfaz(esc, noche).resize((W * 2, H * 2), Image.NEAREST).save(SALIDA / nombre)
    al_aire(esc_noche).resize((W * 2, H * 2), Image.NEAREST).save(SALIDA / "al_aire.png")
    portada(esc_noche).resize((640, 840), Image.NEAREST).save(SALIDA / "portada_uju.png")
    hoja_personajes().save(SALIDA / "personajes.png")
    print("Previas en", SALIDA)
