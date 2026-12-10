"""Paso 2 del flujo: Stable Diffusion (sd.cpp con Vulkan) genera las imágenes base.

Uso:
  python generar.py                       # todos los estilos y assets, 1 semilla
  python generar.py --estilos A_cartel_chicha --activos cuerwen,magoly --semillas 3
  python generar.py --pasos 12 --rapido    # prueba rápida a menor resolución

Salida: pruebas/<estilo>/<activo>_s<semilla>.png (más un .txt con el prompt usado).
"""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
IA = Path(os.environ.get("AMPAY_IA", "/mnt/datos1TB/Programas/IA"))
SD = IA / "sdcpp" / "sd-cli"
MODELO = IA / "modelos" / "sd_xl_base_1.0.safetensors"
VAE = IA / "modelos" / "sdxl.vae.safetensors"
LORAS = IA / "modelos"
VERSION = os.environ.get("VERSION", "v2")   # cada tanda en su carpeta: pruebas/v1, pruebas/v2...


def cargar():
    estilos = json.loads((AQUI / "estilos.json").read_text())["estilos"]
    activos = json.loads((AQUI / "activos.json").read_text())["activos"]
    return estilos, activos


def prompt_de(estilo, activo):
    p = f"{activo['sujeto']}, {estilo['prompt']}"
    if activo["tipo"] in ("sprite", "retrato"):
        p += f", {estilo.get('fondo_sprite', 'plain solid white background')}, simple background"
    if estilo.get("lora"):
        p += f" <lora:{estilo['lora']}:0.9>"
    return p


FONDO_DE_ESTILO = {"A_cartel_chicha": "negro", "B_retablo": "blanco", "C_diario_chicha": "papel",
                   "D_pixel_cumbia": "blanco"}
FUERZA = {"sprite": 0.86, "retrato": 0.84, "fondo": 0.84}   # cuánto se aleja SD del boceto (la interfaz va sin boceto)
for _t in FUERZA:                                             # FUERZA_SPRITE=0.92 python generar.py
    FUERZA[_t] = float(os.environ.get(f"FUERZA_{_t.upper()}", FUERZA[_t]))
TEXTURAR = os.environ.get("TEXTURAR", "0") == "1"   # ensucia el boceto: con colores planos SD devuelve vector plano


def texturar(boceto, destino, semilla):
    """Grano, manchas de color y bordes temblados sobre el boceto, para que SD no copie superficies planas."""
    import numpy as np
    from PIL import Image, ImageFilter
    if destino.exists():
        return destino
    rng = np.random.default_rng(semilla)
    im = Image.open(boceto).convert("RGB")
    w, h = im.size
    # bordes temblados: desplaza cada píxel con un ruido suave
    a = np.asarray(im).astype(np.float32)
    dx = np.asarray(Image.fromarray((rng.random((h // 24 + 1, w // 24 + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 - 0.5
    dy = np.asarray(Image.fromarray((rng.random((h // 24 + 1, w // 24 + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 - 0.5
    yy, xx = np.mgrid[0:h, 0:w]
    xs = np.clip(xx + dx * 10, 0, w - 1).astype(int)
    ys = np.clip(yy + dy * 10, 0, h - 1).astype(int)
    a = a[ys, xs]
    # manchas grandes de luz y sombra
    m = np.asarray(Image.fromarray((rng.random((h // 64 + 1, w // 64 + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    a *= (0.8 + 0.4 * m)[..., None]
    # grano fino de papel
    a += rng.normal(0, 18, a.shape)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    destino.parent.mkdir(parents=True, exist_ok=True)
    out.save(destino)
    return destino


def boceto_de(estilo_id, activo_id):
    if activo_id == "interfaz":                 # la captura tiene textos: SD los copia como garabatos
        return None
    for nombre in (f"{activo_id}_{FONDO_DE_ESTILO.get(estilo_id, 'blanco')}", activo_id):
        ruta = AQUI / "bocetos" / f"{nombre}.png"
        if ruta.exists():
            return ruta
    return None


def generar(estilo_id, estilo, activo_id, activo, semilla, pasos, rapido, salida):
    destino = salida / estilo_id / f"{activo_id}_s{semilla}.png"
    if destino.exists():
        return destino, 0.0
    destino.parent.mkdir(parents=True, exist_ok=True)
    w, h = activo["w"], activo["h"]
    if rapido:
        w, h = w * 3 // 4 // 64 * 64, h * 3 // 4 // 64 * 64
    prompt = prompt_de(estilo, activo)
    neg = estilo["negativo"] + ", cropped, cut off, multiple characters, duplicate"
    if activo["tipo"] == "fondo":
        neg += ", signboard text, letters, words, logo"
    if activo["tipo"] == "sprite":
        neg += ", portrait, close-up, scenery, landscape, trees, decorations, headphones, frame, border, deer head, animal head, newspaper page, collage, text columns"
    cmd = [str(SD), "-m", str(MODELO), "--vae", str(VAE), "--lora-model-dir", str(LORAS),
           "-p", prompt, "-n", neg, "-W", str(w), "-H", str(h), "--steps", str(pasos), "--cfg-scale", "6.5",
           "--sampling-method", "dpm++2m", "--scheduler", "karras", "-s", str(semilla), "--vae-tiling",
           "-o", str(destino)]
    boceto = boceto_de(estilo_id, activo_id)
    if boceto is not None and TEXTURAR:
        boceto = texturar(boceto, salida.parent / "bocetos_tex" / f"{boceto.stem}_s{semilla}.png", semilla)
    if boceto is not None:
        from PIL import Image
        w, h = Image.open(boceto).size
        if rapido:
            w, h = w * 3 // 4 // 64 * 64, h * 3 // 4 // 64 * 64
        i = cmd.index("-W")
        cmd[i + 1], cmd[i + 3] = str(w), str(h)
        cmd += ["-i", str(boceto), "--strength", str(FUERZA[activo["tipo"]])]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=SD.parent, env={**os.environ, "LD_LIBRARY_PATH": str(SD.parent)},
                       capture_output=True, text=True)
    if r.returncode != 0 or not destino.exists():
        print(r.stdout[-1500:], r.stderr[-1500:])
        raise SystemExit(f"Falló {estilo_id}/{activo_id}")
    destino.with_suffix(".txt").write_text(f"{prompt}\n\nNEG: {neg}\nseed {semilla}, {pasos} pasos, {w}x{h}, boceto {boceto}\n")
    return destino, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--estilos", default="")
    ap.add_argument("--activos", default="")
    ap.add_argument("--semillas", type=int, default=1)
    ap.add_argument("--semilla0", type=int, default=11)
    ap.add_argument("--pasos", type=int, default=18)
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--salida", default=str(AQUI / "pruebas" / VERSION / "sd"))
    a = ap.parse_args()
    estilos, activos = cargar()
    sel_e = a.estilos.split(",") if a.estilos else list(estilos)
    sel_a = a.activos.split(",") if a.activos else list(activos)
    salida = Path(a.salida)
    for e in sel_e:
        for ac in sel_a:
            for k in range(a.semillas):
                ruta, seg = generar(e, estilos[e], ac, activos[ac], a.semilla0 + k, a.pasos, a.rapido, salida)
                print(f"{e}/{ac} s{a.semilla0 + k}: {seg:.0f} s -> {ruta.name}", flush=True)


if __name__ == "__main__":
    main()
