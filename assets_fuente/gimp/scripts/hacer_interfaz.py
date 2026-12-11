"""Corre interfaz.py dentro de GIMP (por consola) y copia los PNG al juego (juego/assets/gimp/).

Uso (desde la raíz del repo):  python assets_fuente/gimp/scripts/hacer_interfaz.py
GIMP 3 está en D:\\GIMP; si está en otro lado, definir la variable GIMP_CONSOLE.
"""
import os
import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
SCRIPT = Path(__file__).resolve().parent / "interfaz.py"
INTERFAZ = RAIZ / "assets_fuente" / "gimp" / "interfaz"
JUEGO = RAIZ / "juego" / "assets" / "gimp"
GIMP = os.environ.get("GIMP_CONSOLE", r"D:\GIMP\bin\gimp-console-3.exe")


def main():
    orden = f"RAIZ=r'{RAIZ.as_posix()}'; exec(open(r'{SCRIPT.as_posix()}', encoding='utf-8').read())"
    r = subprocess.run([GIMP, "-i", "--quit", "--batch-interpreter", "python-fu-eval", "-b", orden],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    salida = r.stdout + r.stderr
    print("\n".join(l for l in salida.splitlines() if l.startswith("ok") or "Error" in l or "Traceback" in l))
    if "INTERFAZ LISTA" not in salida:
        raise SystemExit("GIMP no terminó la interfaz:\n" + salida[-2000:])
    JUEGO.mkdir(parents=True, exist_ok=True)
    for png in INTERFAZ.glob("*.png"):
        shutil.copyfile(png, JUEGO / png.name)
    print("copiados a", JUEGO.relative_to(RAIZ))


if __name__ == "__main__":
    main()
