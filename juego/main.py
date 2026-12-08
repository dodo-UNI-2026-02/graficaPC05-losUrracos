"""Ampay TV · El urraco. Ejecutar: python main.py  [--completa] [--mudo] [--semilla N]"""
import argparse

from ampay.app import App


def main():
    ap = argparse.ArgumentParser(description="Ampay TV: prototipo del GameJam (PC5)")
    ap.add_argument("--completa", action="store_true", help="pantalla completa")
    ap.add_argument("--mudo", action="store_true", help="empieza sin sonido (se activa con M o el parlante)")
    ap.add_argument("--semilla", type=int, default=None, help="semilla para repetir una partida")
    args = ap.parse_args()
    app = App(semilla=args.semilla, pantalla_completa=args.completa)
    if args.mudo:
        app.son.alternar_mudo()
    app.correr()


if __name__ == "__main__":
    main()
