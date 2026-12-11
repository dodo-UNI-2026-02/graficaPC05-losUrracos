"""Copia al juego los sonidos elegidos (todos CC0) desde los packs de assets_fuente/terceros/.

Para cambiar uno: escúchalos en probador.html, cambia la ruta en ELEGIDOS y vuelve a correr
    python assets_fuente/sonido/armar_sonidos.py
El juego carga juego/assets/sonidos/<nombre>.<ext>; si falta alguno, usa el sonido sintetizado de antes.
"""
import shutil
from pathlib import Path

TERCEROS = Path(__file__).resolve().parents[1] / "terceros"
DESTINO = Path(__file__).resolve().parents[2] / "juego" / "assets" / "sonidos"
INTERFAZ = "kenney_interface_sounds/extraido/Audio"
JINGLES = "kenney_music_jingles/extraido/Audio"

ELEGIDOS = {
    # efectos
    "obturador": "oga_camara/photo.ogg",                       # al tomar una foto
    "pop": f"{INTERFAZ}/pluck_001.ogg",                        # botones y elegir foto o titular
    "zumbido": f"{INTERFAZ}/error_006.ogg",                    # rollo lleno
    "caja": "oga_compra/snd_purchase_0.wav",                   # sube el rating
    "trombon": f"{JINGLES}/Sax jingles/jingles_SAX01.ogg",     # sale mal / Peluchón te gana la foto
    "bocina": "bigsoundbank_bocina/horn_3506.ogg",             # pasa la combi
    "jingle": f"{JINGLES}/Steel jingles/jingles_STEEL01.ogg",  # empieza el día / al aire
    # música en bucle
    "musica_calle": "oga_musica/tropical.ogg",                 # portada y calle
    "musica_edicion": "oga_musica/funky_house.mp3",            # sala de edición
}

if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    for viejo in DESTINO.iterdir():
        if viejo.suffix in (".ogg", ".wav", ".mp3"):
            viejo.unlink()
    for nombre, ruta in ELEGIDOS.items():
        origen = TERCEROS / ruta
        shutil.copy2(origen, DESTINO / (nombre + origen.suffix))
        print(f"{nombre:15s} <- {ruta}")
