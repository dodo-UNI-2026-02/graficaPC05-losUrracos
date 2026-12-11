"""Arma probador.html: una página para escuchar los candidatos de cada sonido y elegir.

    python assets_fuente/sonido/armar_probador.py      (después, abrir assets_fuente/sonido/probador.html)

Necesita los packs descomprimidos en assets_fuente/terceros/*/extraido/ (están fuera de git).
"""
import html
from pathlib import Path

AQUI = Path(__file__).resolve().parent
T = AQUI.parent / "terceros"
from armar_sonidos import ELEGIDOS                                      # noqa: E402

I = T / "kenney_interface_sounds/extraido/Audio"
J = T / "kenney_music_jingles/extraido/Audio"
R = next((T / "oga_retro_synth_sfx/extraido").rglob("*.ogg"), T).parent

def g(carpeta, *patrones):
    return [f for p in patrones for f in sorted(carpeta.glob(p)) if f.suffix in (".ogg", ".wav", ".mp3")]

SECCIONES = [
    ("musica_calle", "Música de la portada y la calle (bucle)", g(T / "oga_musica", "*")),
    ("musica_edicion", "Música de la sala de edición (bucle)", g(T / "oga_musica", "*")),
    ("obturador", "Obturador: al tomar la foto", g(T / "oga_camara", "*")),
    ("pop", "Botones y elegir foto o titular", g(I, "pluck_*", "click_001*", "toggle_*", "drop_*", "select_00[3-5]*", "confirmation_*")),
    ("zumbido", "Rollo lleno (error)", g(I, "error_*", "glitch_*")),
    ("caja", "Sube el rating", g(T / "oga_compra", "*") + g(R, "retro_coin_*", "power_up_*") + g(I, "confirmation_00[24]*")),
    ("trombon", "Sale mal o Peluchón te gana la foto", g(J / "Sax jingles", "*") + g(J / "Pizzicato jingles", "*") + g(R, "retro_die_*")),
    ("bocina", "Pasa la combi", g(T / "bigsoundbank_bocina", "*")),
    ("jingle", "Empieza el día / al aire", g(J / "Steel jingles", "*") + g(J / "Hit jingles", "*") + g(J / "8-Bit jingles", "*")),
]

# de dónde sale cada archivo (carpeta de terceros/ o nombre del archivo): página, autor y licencia
FUENTES = {
    "kenney_interface_sounds": ("https://kenney.nl/assets/interface-sounds", "Kenney · Interface Sounds"),
    "kenney_music_jingles": ("https://kenney.nl/assets/music-jingles", "Kenney · Music Jingles"),
    "oga_retro_synth_sfx": ("https://opengameart.org/content/50-cc0-retro-synth-sfx", "rubberduck · 50 CC0 retro / synth SFX"),
    "photo.ogg": ("https://opengameart.org/node/73696", "themightyglider · Camera"),
    "camera_0.ogg": ("https://opengameart.org/content/camerashudder", "FacadeGaikan · CameraShudder"),
    "oga_compra": ("https://opengameart.org/content/purchasing-sound-effect", "Spring Spring · Purchasing Sound Effect"),
    "tropical.ogg": ("https://opengameart.org/content/tropical-loop", "wipics · Tropical Loop"),
    "funky_house.mp3": ("https://opengameart.org/content/funky-house", "Of Far Different Nature · Funky House"),
    "028full.ogg": ("https://opengameart.org/content/028", "Some Weirdo · 028"),
    "bigsoundbank_bocina": ("https://bigsoundbank.com/horn-3-s3506.html", "BigSoundBank · Horn #3"),
}


def fuente(f):
    rel = f.resolve().relative_to(T).parts
    return FUENTES.get(f.name) or FUENTES[rel[0]]


filas = []
for clave, titulo, archivos in SECCIONES:
    elegido = (T / ELEGIDOS[clave]).resolve()
    filas.append(f"<h2>{html.escape(titulo)} <code>{clave}</code></h2><div class='grilla'>")
    for f in archivos:
        rel = f.resolve().relative_to(AQUI.parent).as_posix()
        marca = " elegido" if f.resolve() == elegido else ""
        filas.append(f"<div class='s{marca}'><span>{html.escape(f.name)}</span>"
                     f"<audio controls preload='none' src='../{html.escape(rel)}'></audio>"
                     f"<code>{html.escape(f.resolve().relative_to(T).as_posix())}</code>"
                     f"<a href='{fuente(f)[0]}' target='_blank'>{html.escape(fuente(f)[1])} · CC0</a></div>")
    filas.append("</div>")

(AQUI / "probador.html").write_text(f"""<!DOCTYPE html><html lang="es"><meta charset="utf-8">
<title>Probador de sonidos · Ampay TV</title>
<style>body{{font-family:system-ui;background:#1d1528;color:#eee;margin:24px}}h1{{color:#ff2e88}}
h2{{color:#ffd400;margin-top:28px}}.grilla{{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:8px}}
.s{{background:#2a2038;border-radius:8px;padding:8px;display:flex;flex-direction:column;gap:4px}}
.s.elegido{{outline:3px solid #2ee59d}}a{{color:#7ac8ff;font-size:12px}}.s code{{font-size:11px;color:#aaa;word-break:break-all}}audio{{width:100%}}
p{{max-width:900px}}</style>
<h1>Probador de sonidos</h1>
<p>Todos son CC0. El borde verde marca el que usa el juego hoy. Para cambiar uno, copia la ruta gris en
<code>ELEGIDOS</code> de <code>assets_fuente/sonido/armar_sonidos.py</code> y corre
<code>python assets_fuente/sonido/armar_sonidos.py</code>. Debajo de cada uno está el enlace a la
página de donde se bajó (autor y licencia); el detalle está en <code>assets_fuente/terceros/&lt;pack&gt;/FUENTE.md</code>.</p>
{''.join(filas)}
</html>""", encoding="utf-8")
print("probador.html listo")
