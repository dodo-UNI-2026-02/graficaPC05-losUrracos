"""Ampay TV · El urraco. Ejecutar: python main.py  [--completa] [--mudo] [--semilla N] [--codigo]"""
import argparse
import os


def main():
    ap = argparse.ArgumentParser(description="Ampay TV: prototipo del GameJam (PC5)")
    ap.add_argument("--completa", action="store_true", help="pantalla completa")
    ap.add_argument("--mudo", action="store_true", help="empieza sin sonido (se activa con M o el parlante)")
    ap.add_argument("--semilla", type=int, default=None, help="semilla para repetir una partida")
    ap.add_argument("--codigo", action="store_true", help="arte dibujado por código en lugar de los packs descargados")
    args = ap.parse_args()
    if args.codigo:
        os.environ["AMPAY_ARTE"] = "codigo"
    from ampay.app import App                    # después de elegir el arte (config lo lee al importarse)
    app = App(semilla=args.semilla, pantalla_completa=args.completa)
    if args.mudo:
        app.son.alternar_mudo()
    app.correr()


if __name__ == "__main__":
    main()
