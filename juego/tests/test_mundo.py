"""Tests de la simulación de la calle (ampay/mundo.py)."""
import math
import unittest

from ampay import config
from ampay.datos import FAMOSOS
from ampay.foto import Foto
from ampay.mundo import Mundo, X_MIN, X_MAX, Y_MIN, Y_MAX
from ampay.partida import Partida

DT = 1 / 30


def simular(mundo, hasta=None):
    eventos = []
    while not mundo.terminado and (hasta is None or mundo.tiempo < hasta):
        mundo.actualizar(DT)
        eventos += mundo.eventos
        mundo.eventos.clear()
    return eventos


class TestMundo(unittest.TestCase):
    def test_un_dia_completo_sin_errores_y_dentro_de_la_pantalla(self):
        for semilla in range(3):
            m = Mundo(Partida(semilla), semilla)
            while not m.terminado:
                m.actualizar(DT)
                for p in list(m.famosos.values()) + [g for gr in m.grupos.values() for g in gr["miembros"]]:
                    if p.visible:
                        self.assertTrue(X_MIN - 1 <= p.x <= X_MAX + 1 and Y_MIN - 1 <= p.y <= Y_MAX + 1, (p.id, p.x, p.y))

    def test_hay_combi_y_el_rival_graba(self):
        tipos = set()
        for semilla in range(3):
            tipos |= {e[0] for e in simular(Mundo(Partida(semilla), semilla))}
        self.assertIn("combi", tipos)
        self.assertIn("rival", tipos)

    def test_los_famosos_se_acercan_a_carritos_grupos_y_otros_famosos(self):
        """En un día hay ocasiones de cada chisme: pareja, carrito, perro y grupitos."""
        vistos = set()
        for semilla in range(3):
            m = Mundo(Partida(semilla), semilla)
            while not m.terminado:
                m.actualizar(DT)
                for f in m.famosos.values():
                    if not f.visible:
                        continue
                    for o in m.entidades:
                        if o is f or not o.visible or math.dist((f.x, f.y), (o.x, o.y)) > 20:
                            continue
                        if o.tipo == "chica" and not FAMOSOS[f.id].mujer:
                            vistos.add("chicas")
                        elif o.tipo == "musculoso" and FAMOSOS[f.id].mujer:
                            vistos.add("musculosos")
                        elif o.tipo in ("famoso", "carrito", "perro"):
                            vistos.add(o.tipo)
        self.assertEqual(vistos, {"famoso", "carrito", "perro", "chicas", "musculosos"})

    def test_hay_un_grupito_de_chicas_y_uno_de_musculosos(self):
        m = Mundo(Partida(0), 0)
        self.assertEqual(sorted(m.grupos), ["chica", "musculoso"])
        self.assertEqual(len([e for e in m.entidades if e.tipo == "chica"]), 3)
        self.assertEqual(len([e for e in m.entidades if e.tipo == "musculoso"]), 3)

    def test_el_tigre_la_calle_le_grita_al_famoso_perjudicado(self):
        p = Partida(3)
        victima = p.elencos[2][0]
        p.emitir(Foto(tipo="chisme", situacion="perro", protagonista=victima, jugosidad=80), "bomba")
        p.nuevo_dia()
        m = Mundo(p, 3)
        self.assertEqual(m.famosos[victima].datos["tigre"], "perro")
        gritos = 0
        while not m.terminado:
            m.actualizar(DT)
            f = m.famosos[victima]
            gritos += sum(1 for e in m.extras if e.burbuja and e.burbuja[1] > 1.79
                          and math.dist((e.x, e.y), (f.x, f.y)) < 50)
        self.assertGreater(gritos, 0)

    def test_solo_estan_los_famosos_de_hoy_y_el_mapa_del_dia(self):
        p = Partida(1)
        for _ in range(config.DIAS):
            m = Mundo(p, 1)
            self.assertEqual(sorted(m.famosos), p.elenco)
            self.assertEqual(m.mapa.id, p.mapa.id)
            self.assertLessEqual(len(m.carritos), 2)
            p.nuevo_dia()

    def test_los_carritos_ambulantes_se_mueven_dentro_de_su_tramo(self):
        m = Mundo(Partida(2), 2)
        inicio = [c.x for c in m.carritos]
        gritos = set()
        while not m.terminado:
            m.actualizar(DT)
            for c in m.carritos:
                self.assertTrue(c.datos["x0"] - 1 <= c.x <= c.datos["x1"] + 1)
                if c.burbuja:
                    gritos.add(c.id)
        self.assertNotEqual(inicio, [c.x for c in m.carritos])
        self.assertEqual(gritos, {c.id for c in m.carritos})

    def test_misma_semilla_mismo_dia(self):
        def huella(semilla):
            m = Mundo(Partida(semilla), semilla)
            simular(m, hasta=10)
            return [(round(f.x, 2), round(f.y, 2)) for f in m.famosos.values()]
        self.assertEqual(huella(9), huella(9))


if __name__ == "__main__":
    unittest.main()
