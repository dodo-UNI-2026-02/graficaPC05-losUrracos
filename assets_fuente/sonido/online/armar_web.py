"""Arma web/ para publicar el probador: audios livianos (músicas recortadas a 75 s) + index.html con el top.

    python assets_fuente/sonido/online/armar_web.py
"""
import json, shutil, subprocess
from pathlib import Path

from armar_probador_online import AQUI, MOMENTOS, leer

WEB = AQUI / "web"
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
DESCRIP = {"musica_calle": "Suena en la portada y mientras caminas por la calle tomando fotos (en bucle).",
           "musica_edicion": "Suena en la sala de edición, mientras eliges la foto y el titular (en bucle).",
           "obturador": "Al tomar una foto.", "pop": "Al hacer clic en un botón o elegir foto o titular.",
           "zumbido": "Cuando el rollo está lleno y quieres tomar otra foto.", "caja": "Cuando sube el rating.",
           "trombon": "Cuando algo sale mal o Peluchón te gana la foto.", "bocina": "Cuando pasa la combi.",
           "jingle": "Al empezar el día y al salir al aire.",
           "victoria": "Pantalla de veredicto ¡ESTÁS CONTRATADO!: efecto o bucle de triunfo.",
           "previa_no_quedas": "Pantalla de veredicto NO TE QUEDAS: efecto o bucle de derrota.",
           "previa_carceleta": "Pantalla de veredicto cuando te mandan a la carceleta: sirena, rejas o bucle tenso.",
           "final_contratado": "Final bueno: de noche, con el chaleco del canal, rumbo a la Disco La Cumbia a cazar el próximo ampay. Música de discoteca y fiesta.",
           "final_sin_chamba": "Pantalla final cuando no llegas a la meta: triste, de derrota.",
           "final_carceleta": "Pantalla final cuando terminas preso por las denuncias: dramática."}

if WEB.exists():
    shutil.rmtree(WEB)
(WEB / "a").mkdir(parents=True)
datos = []
for i in leer():
    nombre = i["clave"].replace("/", "_") + ".mp3"
    musica = i["k"].startswith(("musica", "final"))
    args = [FFMPEG, "-v", "error", "-y", "-i", str(AQUI / i["arch"])]
    args += (["-t", "75", "-af", "afade=t=out:st=72:d=3", "-b:a", "80k"] if musica else ["-b:a", "96k"])
    subprocess.run(args + ["-ac", "1", "-ar", "44100", str(WEB / "a" / nombre)], check=True)
    datos.append({"k": i["k"], "s": i["sitio"], "c": i["clave"], "t": i["t"], "u": i["u"], "d": round(i["d"]),
                  "p": i["pag"], "f": "a/" + nombre})
plantilla = (AQUI / "web_plantilla.html").read_text(encoding="utf-8")
momentos = [{"k": k, "t": t, "d": DESCRIP[k]} for k, t in MOMENTOS]
(WEB / "index.html").write_text(plantilla.replace("/*DATOS*/", "const SONIDOS=" + json.dumps(datos, ensure_ascii=False)
                                + ";\nconst MOMENTOS=" + json.dumps(momentos, ensure_ascii=False) + ";"), encoding="utf-8")
tam = sum(f.stat().st_size for f in WEB.rglob("*"))
print(f"{len(datos)} audios, {tam / 1e6:.1f} MB en {WEB}")
