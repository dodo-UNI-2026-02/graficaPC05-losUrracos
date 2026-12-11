"""Interfaz de Ampay TV hecha en GIMP 3 (Python-Fu). Cada pieza se guarda como .xcf con sus capas y como PNG.

Se corre con GIMP por consola (ver hacer_interfaz.py, que también copia los PNG al juego):
  gimp-console-3 -i --quit --batch-interpreter python-fu-eval -b "RAIZ=r'<repo>'; exec(open(r'<este archivo>').read())"
"""
import os

import gi

gi.require_version("Gimp", "3.0")
gi.require_version("Gegl", "0.4")
from gi.repository import Gegl, Gimp, Gio  # noqa: E402

SALIDA = os.path.join(RAIZ, "assets_fuente", "gimp", "interfaz")  # noqa: F821  (RAIZ la define quien llama)
os.makedirs(SALIDA, exist_ok=True)
REP, SUMA, RESTA = Gimp.ChannelOps.REPLACE, Gimp.ChannelOps.ADD, Gimp.ChannelOps.SUBTRACT
TINTA = "#14101c"


# ------------------------------------------------------------------ ayudas
def nueva(w, h):
    return Gimp.Image.new(w, h, Gimp.ImageBaseType.RGB)


def capa(img, nombre, opacidad=100.0, modo=Gimp.LayerMode.NORMAL):
    lay = Gimp.Layer.new(img, nombre, img.get_width(), img.get_height(), Gimp.ImageType.RGBA_IMAGE, opacidad, modo)
    img.insert_layer(lay, None, 0)
    return lay


def color(hexa):
    Gimp.context_set_foreground(Gegl.Color.new(hexa))


def rellenar(lay, hexa):
    color(hexa)
    lay.edit_fill(Gimp.FillType.FOREGROUND)


def nada(img):
    Gimp.Selection.none(img)


def degradado(lay, arriba, abajo, x0, y0, x1, y1):
    Gimp.context_set_foreground(Gegl.Color.new(arriba))
    Gimp.context_set_background(Gegl.Color.new(abajo))
    Gimp.context_set_gradient_fg_bg_rgb()
    lay.edit_gradient_fill(Gimp.GradientType.LINEAR, 0, False, 1, 0, True, x0, y0, x1, y1)


def filtro(lay, operacion, **props):
    f = Gimp.DrawableFilter.new(lay, operacion, "")
    cfg = f.get_config()
    for k, v in props.items():
        cfg.set_property(k.replace("_", "-"), v)
    f.update()
    lay.merge_filter(f)


def texto(img, txt, fuente, tam, hexa, x, y, nombre=None):
    t = Gimp.TextLayer.new(img, txt, Gimp.Font.get_by_name(fuente) or Gimp.context_get_font(), tam, Gimp.Unit.pixel())
    img.insert_layer(t, None, 0)
    t.set_color(Gegl.Color.new(hexa))
    t.set_antialias(True)
    t.set_offsets(x, y)
    if nombre:
        t.set_name(nombre)
    return t


def contorno(img, item, grosor, hexa, nombre):
    """Capa debajo de `item` con su silueta engordada `grosor` px (borde de cómic)."""
    lay = Gimp.Layer.new(img, nombre, img.get_width(), img.get_height(), Gimp.ImageType.RGBA_IMAGE, 100,
                         Gimp.LayerMode.NORMAL)
    img.insert_layer(lay, None, img.get_item_position(item) + 1)
    img.select_item(REP, item)
    Gimp.Selection.grow(img, grosor)
    rellenar(lay, hexa)
    nada(img)
    return lay


def guardar(img, nombre):
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(os.path.join(SALIDA, nombre + ".xcf")),
                   None)
    plana = img.duplicate()
    plana.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, plana,
                   Gio.File.new_for_path(os.path.join(SALIDA, nombre + ".png")), None)
    plana.delete()
    img.delete()
    print("ok", nombre)


# ------------------------------------------------------------------ 1. fondo rayado chicha (baldosa de 80×80)
def fondo(nombre, base, franja, puntos="#ffffff"):
    w = h = 80
    img = nueva(w, h)
    lay = capa(img, "1 base")
    degradado(lay, base, franja, 0, 0, 0, h * 3)                # leve degradado hacia el color de las franjas
    lay = capa(img, "2 franjas diagonales")
    for k in range(0, 6):                                       # x + y entre 40k y 40k+20 (se repite cada 40 px)
        img.select_polygon(SUMA, [40 * k, 0, 40 * k + 20, 0, 40 * k + 20 - h, h, 40 * k - h, h])
    rellenar(lay, franja)
    nada(img)
    guardar(img, nombre)


# ------------------------------------------------------------------ 2. logo AMPAY TV
def logo():
    w, h = 252, 112
    img = nueva(w, h)
    sombra = capa(img, "1 sombra", 70)
    img.select_round_rectangle(REP, 10, 12, w - 14, h - 16, 18, 18)
    rellenar(sombra, TINTA)
    nada(img)
    filtro(sombra, "gegl:gaussian-blur", std_dev_x=3.0, std_dev_y=3.0)
    placa = capa(img, "2 placa rosa")
    img.select_round_rectangle(REP, 4, 4, w - 14, h - 16, 16, 16)
    degradado(placa, "#ff5aa8", "#c8146a", 0, 4, 0, h - 12)
    borde = capa(img, "3 borde amarillo")
    img.select_round_rectangle(REP, 4, 4, w - 14, h - 16, 16, 16)
    img.select_round_rectangle(RESTA, 9, 9, w - 24, h - 26, 12, 12)
    rellenar(borde, "#ffe600")
    nada(img)
    brillo = capa(img, "4 brillo", 28, Gimp.LayerMode.SCREEN)
    img.select_round_rectangle(REP, 10, 10, w - 26, (h - 16) // 2 - 6, 10, 10)
    degradado(brillo, "#ffffff", "#ff2e88", 0, 10, 0, h // 2)
    nada(img)
    letras = texto(img, "AMPAY", "Impact Regular", 70, "#ffe600", 30, 2, "5 letras AMPAY")
    contorno(img, letras, 3, TINTA, "5b contorno de las letras")
    tv = texto(img, "TV", "Impact Regular", 24, "#ffffff", 196, 70, "6 TV")
    contorno(img, tv, 2, TINTA, "6b contorno del TV")
    destello = capa(img, "7 destello")
    img.select_polygon(REP, [30, 14, 32, 20, 38, 22, 32, 24, 30, 30, 28, 24, 22, 22, 28, 20])
    rellenar(destello, "#ffffff")
    nada(img)
    guardar(img, "logo")


# ------------------------------------------------------------------ 3. botón base (claro: el juego lo tiñe)
def boton():
    w, h = 48, 26
    img = nueva(w, h)
    cuerpo = capa(img, "1 cuerpo")
    img.select_round_rectangle(REP, 0, 0, w, h, 7, 7)
    degradado(cuerpo, "#ffffff", "#bdbdbd", 0, 0, 0, h)
    luz = capa(img, "2 luz de arriba", 70)
    img.select_round_rectangle(REP, 3, 2, w - 6, h // 2 - 2, 4, 4)
    rellenar(luz, "#ffffff")
    sombra = capa(img, "3 sombra de abajo", 60)
    img.select_round_rectangle(REP, 0, 0, w, h, 7, 7)
    img.select_round_rectangle(RESTA, 0, 0, w, h - 3, 7, 7)
    rellenar(sombra, "#5a5a5a")
    borde = capa(img, "4 borde")
    img.select_round_rectangle(REP, 0, 0, w, h, 7, 7)
    img.select_round_rectangle(RESTA, 1, 1, w - 2, h - 2, 6, 6)
    rellenar(borde, TINTA)
    nada(img)
    guardar(img, "boton")


# ------------------------------------------------------------------ 4. franja del HUD (640×60)
def hud_franja():
    w, h = 640, 60
    img = nueva(w, h)
    base = capa(img, "1 base")
    degradado(base, "#241a33", "#0e0a14", 0, 0, 0, h)
    for i, x in enumerate((114, 282, 424, 518)):                 # separadores entre secciones
        sep = capa(img, f"2 separador {i + 1}", 55)
        img.select_rectangle(REP, x, 8, 1, h - 16)
        rellenar(sep, "#ff2e88")
        nada(img)
    linea = capa(img, "3 línea rosa")
    img.select_rectangle(REP, 0, 0, w, 2)
    rellenar(linea, "#ff2e88")
    img.select_rectangle(REP, 0, 0, w, 1)
    rellenar(linea, "#ff8cc4")
    nada(img)
    guardar(img, "hud_franja")


# ------------------------------------------------------------------ 5. íconos del HUD
def rollo(nombre, cuerpo_hex, luz_hex):
    w, h = 16, 24
    img = nueva(w, h)
    marco = capa(img, "1 película")
    rellenar(marco, TINTA)
    foto = capa(img, "2 cuadro")
    img.select_rectangle(REP, 3, 4, 10, 16)
    rellenar(foto, cuerpo_hex)
    img.select_rectangle(REP, 3, 4, 10, 5)
    rellenar(foto, luz_hex)                                      # brillo arriba
    nada(img)
    agujeros = capa(img, "3 perforaciones")
    for y in range(2, h - 1, 4):
        img.select_rectangle(SUMA, 1, y, 1, 2)
        img.select_rectangle(SUMA, w - 2, y, 1, 2)
    rellenar(agujeros, "#e8e8e8")
    nada(img)
    guardar(img, nombre)


def carta(nombre, papel, sello):
    w, h = 22, 28
    img = nueva(w, h)
    hoja = capa(img, "1 hoja")
    img.select_polygon(REP, [0, 0, w - 6, 0, w, 6, w, h, 0, h])
    rellenar(hoja, TINTA)
    img.select_polygon(REP, [1, 1, w - 7, 1, w - 1, 7, w - 1, h - 1, 1, h - 1])
    degradado(hoja, papel, "#9a9a9a" if papel != "#4a4058" else "#2e2838", 0, 0, w, h)
    doblez = capa(img, "2 doblez")
    img.select_polygon(REP, [w - 7, 1, w - 1, 7, w - 7, 7])
    rellenar(doblez, "#ffffff" if papel != "#4a4058" else "#5e536e")
    lineas = capa(img, "3 renglones", 70)
    for k in range(4):
        img.select_rectangle(SUMA, 4, 10 + k * 4, 12 if k < 3 else 7, 1)
    rellenar(lineas, "#7a7a86")
    nada(img)
    s = capa(img, "4 sello notarial")
    img.select_ellipse(REP, 11, 18, 8, 8)
    rellenar(s, sello)
    img.select_ellipse(REP, 13, 20, 4, 4)
    rellenar(s, "#ffffff" if sello != "#3a3346" else "#4a4058")
    nada(img)
    guardar(img, nombre)


# ------------------------------------------------------------------ 6. letreros de los negocios del mapa
def _texto_medido(img, txt, fuente, tam, hexa, nombre):
    t = texto(img, txt, fuente, tam, hexa, 0, 0, nombre)
    return t, t.get_width(), t.get_height()


def letrero_neon(nombre, txt, neon, fondo_hex, tam=13):
    """Placa oscura con marco metálico y letras de neón; aparte, <nombre>_luz.png con el resplandor (de noche)."""
    img = nueva(400, 60)
    t, tw, th = _texto_medido(img, txt, "Arial Negrita", tam, neon, "5 letras de neón")
    w, h = tw + 14, th + 8
    img.resize(w, h, 0, 0)
    t.set_offsets(7, 4)
    placa = capa(img, "1 placa")
    img.select_round_rectangle(REP, 0, 0, w, h, 4, 4)
    rellenar(placa, "#8a8a96")
    img.select_round_rectangle(REP, 1, 1, w - 2, h - 2, 3, 3)
    rellenar(placa, "#2a2a32")
    img.select_round_rectangle(REP, 2, 2, w - 4, h - 4, 2, 2)
    degradado(placa, fondo_hex, "#000000", 0, 0, 0, h * 3)
    nada(img)
    pernos = capa(img, "2 pernos")
    for x, y in ((3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)):
        img.select_rectangle(SUMA, x, y, 1, 1)
    rellenar(pernos, "#d0d0d8")
    nada(img)
    img.reorder_item(t, None, 0)                                 # las letras, arriba de la placa
    halo = capa(img, "3 halo del tubo", 30)
    img.select_item(REP, t)
    Gimp.Selection.grow(img, 1)
    rellenar(halo, neon)
    nada(img)
    filtro(halo, "gegl:gaussian-blur", std_dev_x=1.0, std_dev_y=1.0)
    img.reorder_item(halo, None, img.get_item_position(t) + 1)
    contorno(img, t, 1, "#08080c", "4 contorno oscuro (para que se lea)")
    guardar(img, nombre)
    # el resplandor de noche, del mismo tamaño
    luz = nueva(w, h)
    t2 = texto(luz, txt, "Arial Negrita", tam, neon, 7, 4, "letras")
    brillo = capa(luz, "resplandor")
    luz.select_item(REP, t2)
    Gimp.Selection.grow(luz, 1)
    rellenar(brillo, neon)
    nada(luz)
    filtro(brillo, "gegl:gaussian-blur", std_dev_x=2.0, std_dev_y=2.0)
    t2.set_visible(False)
    guardar(luz, nombre + "_luz")


def letrero_placa(nombre, txt, fondo_hex, txt_hex, borde_hex, tam=10, fuente="Arial Black", adorno=None):
    """Cartel pintado: placa de color con borde, letras con sombra y un adorno opcional."""
    img = nueva(400, 60)
    t, tw, th = _texto_medido(img, txt, fuente, tam, txt_hex, "4 letras")
    w, h = tw + 12, th + 6
    img.resize(w, h, 0, 0)
    t.set_offsets(6, 3)
    placa = capa(img, "1 placa")
    img.select_round_rectangle(REP, 0, 0, w, h, 3, 3)
    rellenar(placa, borde_hex)
    img.select_round_rectangle(REP, 1, 1, w - 2, h - 2, 2, 2)
    degradado(placa, fondo_hex, borde_hex, 0, 0, 0, h * 4)
    nada(img)
    if adorno:
        orn = capa(img, "2 adorno")
        if adorno == "olas":
            for x in range(2, w - 2, 6):
                img.select_ellipse(SUMA, x, h - 4, 4, 3)
            rellenar(orn, "#2a8ad8")
        elif adorno == "nieve":
            for k, x in enumerate(range(3, w - 3, 7)):
                img.select_rectangle(SUMA, x, 2 if k % 2 else h - 3, 1, 1)
            rellenar(orn, "#ffffff")
        nada(img)
    img.reorder_item(t, None, 0)                                 # las letras, arriba de la placa
    sombra = capa(img, "3 sombra de las letras", 60)
    img.select_item(REP, t)
    rellenar(sombra, "#000000")
    nada(img)
    sombra.set_offsets(1, 1)
    img.reorder_item(sombra, None, img.get_item_position(t) + 1)
    brillo = capa(img, "5 brillo de la placa", 15, Gimp.LayerMode.SCREEN)
    img.select_rectangle(REP, 2, 1, w - 4, 2)
    rellenar(brillo, "#ffffff")
    nada(img)
    guardar(img, nombre)


LETREROS_NEON = [("letrero_hotel", "HOTEL PASIÓN", "#ff2e88", "#3c1420"),
                 ("letrero_disco", "DISCO LA CUMBIA", "#00d0ff", "#0a0510"),
                 ("letrero_club", "CLUB LOS PITUCOS", "#3aa8ff", "#14284a"),
                 ("letrero_sunset", "SUNSET", "#ff8a1a", "#1e0a28"),
                 ("letrero_hostal", "HOSTAL NOCHE BUENA", "#ffe600", "#501e14"),
                 ("letrero_chifa", "CHIFA DRAGÓN FELIZ", "#ffe600", "#780a0a")]
LETREROS_PLACA = [("letrero_estadio", "ESTADIO NACIONAL", "#1e6a3a", "#ffe600", "#0e3a1e", None),
                  ("letrero_diarios", "DIARIO CERO · TROMBA · EL POPULACHO", "#ffe600", "#14101c", "#b89a00", None),
                  ("letrero_pulpo", "EL PULPO LOCO", "#fafafa", "#e61e28", "#8a8a96", "olas"),
                  ("letrero_brisas", "LAS BRISAS", "#d8c8a8", "#5a3c1e", "#8a6a40", None),
                  ("letrero_canillita", "CANILLITA", "#ffe600", "#14101c", "#b89a00", None),
                  ("letrero_gamarrita", "GAMARRITA", "#ff2e88", "#ffffff", "#8a1450", None),
                  ("letrero_navidad", "¡FELIZ NAVIDAD!", "#c81e28", "#ffe600", "#6a0e14", "nieve"),
                  ("letrero_panetones", "PANETONES", "#fafafa", "#c81e28", "#c8a050", None)]

for args in LETREROS_NEON:
    letrero_neon(*args)
for n, txt, fondo_hex, txt_hex, borde_hex, adorno in LETREROS_PLACA:
    letrero_placa(n, txt, fondo_hex, txt_hex, borde_hex, adorno=adorno)

fondo("fondo_rosa", "#ff2e88", "#ff5aa0")
fondo("fondo_morado", "#28143c", "#371e50", "#ff2e88")
fondo("fondo_amarillo", "#ffc800", "#ffdc3c", "#ff7a00")
fondo("fondo_gris", "#3c3c46", "#464650", "#9a9aa8")
logo()
boton()
hud_franja()
rollo("rollo_libre", "#ffd400", "#fff3a0")
rollo("rollo_usado", "#3a3346", "#5a5068")
carta("carta_on", "#ffffff", "#e61e28")
carta("carta_off", "#4a4058", "#3a3346")
print("INTERFAZ LISTA")
