"""Arma probador_online.html: solo sonidos y música encontrados en Freesound (CC0) y Pixabay.

    python assets_fuente/sonido/online/buscar_freesound.py      (Pixabay se lista desde el navegador: pixabay_lista.txt)
    python assets_fuente/sonido/online/bajar_candidatos.py
    python assets_fuente/sonido/online/armar_probador_online.py
"""
import html
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MOMENTOS = [("musica_calle", "Música de la portada y la calle (bucle)"),
            ("musica_edicion", "Música de la sala de edición (bucle)"),
            ("obturador", "Obturador: al tomar la foto"), ("pop", "Botones y elegir foto o titular"),
            ("zumbido", "Rollo lleno (error)"), ("caja", "Sube el rating"),
            ("trombon", "Sale mal o Peluchón te gana la foto"), ("bocina", "Pasa la combi"),
            ("jingle", "Empieza el día / al aire"),
            ("victoria", "Pantalla «¡Estás contratado!»"),
            ("final_contratado", "Final bueno: contratado, rumbo a la discoteca"),
            ("previa_no_quedas", "Pantalla «No te quedas»"),
            ("final_sin_chamba", "Final malo: sin chamba"),
            ("previa_carceleta", "Pantalla «A la carceleta»"),
            ("final_carceleta", "Final peor: carceleta")]


def leer():
    items = []
    for linea in (AQUI / "freesound_lista.txt").read_text(encoding="utf-8").splitlines():
        k, sid, u, t, d, mp3 = linea.split("|")
        items.append(dict(k=k, sitio="Freesound", id=sid, u=u, t=t, d=float(d),
                          pag=f"https://freesound.org/people/{u}/sounds/{sid}/", lic="CC0",
                          arch=f"candidatos/freesound/{k}_{sid}.mp3", clave=f"freesound/{k}_{sid}"))
    for linea in (AQUI / "pixabay_lista.txt").read_text(encoding="utf-8").splitlines():
        k, pid, u, t, d, slug, _ = linea.split("|")
        tipo = "music" if k.startswith(("musica", "final")) or "/music/" in slug else "sound-effects"
        items.append(dict(k=k, sitio="Pixabay", id=pid, u=u, t=t, d=float(d),
                          pag=f"https://pixabay.com/{tipo}/{slug}/", lic="Licencia de Pixabay",
                          arch=f"candidatos/pixabay/{k}_{pid}.mp3", clave=f"pixabay/{k}_{pid}"))
    return items


items = leer()
partes = []
for k, titulo in MOMENTOS:
    partes.append(f"<h2>{html.escape(titulo)} <code>{k}</code></h2>")
    for sitio in ("Freesound", "Pixabay"):
        lista = [i for i in items if i["k"] == k and i["sitio"] == sitio]
        partes.append(f"<h3>{sitio} <small>({len(lista)})</small></h3><div class='grilla'>")
        for i in lista:
            partes.append(
                f"<div class='s {sitio.lower()}'><span class='t'>{html.escape(i['t'])}</span>"
                f"<span class='m'>{html.escape(i['u'])} · {i['d']:.0f} s · {i['lic']}</span>"
                f"<audio controls preload='none' src='{i['arch']}'></audio>"
                f"<a href='{i['pag']}' target='_blank'>Ver en {sitio}</a><code>{i['clave']}</code></div>")
        partes.append("</div>")

(AQUI / "probador_online.html").write_text(f"""<!DOCTYPE html><html lang="es"><meta charset="utf-8">
<title>Probador · Freesound y Pixabay · Ampay TV</title>
<style>body{{font-family:system-ui;background:#1d1528;color:#eee;margin:24px}}h1{{color:#ff2e88}}
h2{{color:#ffd400;margin-top:32px;border-top:1px solid #443;padding-top:16px}}h3{{color:#ccc;margin:12px 0 6px}}
.grilla{{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:8px}}
.s{{background:#2a2038;border-radius:8px;padding:8px;display:flex;flex-direction:column;gap:4px;border-left:4px solid}}
.freesound{{border-color:#ff8a1a}}.pixabay{{border-color:#2ee59d}}.t{{font-weight:600}}.m{{font-size:12px;color:#bbb}}
.s code{{font-size:11px;color:#999}}a{{color:#7ac8ff;font-size:12px}}audio{{width:100%}}p{{max-width:900px}}</style>
<h1>Probador · Freesound y Pixabay</h1>
<p>Solo sonidos encontrados en <b>Freesound</b> (borde naranja, todos con licencia CC0) y <b>Pixabay</b> (borde verde,
licencia de contenido de Pixabay: uso gratis, también comercial, sin dar crédito; se excluyeron los generados con IA).
Cada uno tiene el enlace a su página como evidencia. Para elegir, dime la clave gris de cada momento
(por ejemplo <code>pixabay/musica_calle_557460</code>).</p>
{''.join(partes)}
</html>""", encoding="utf-8")
print(len(items), "candidatos en probador_online.html")
