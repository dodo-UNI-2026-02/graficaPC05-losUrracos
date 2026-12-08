"""Tests de las reglas de la partida: rating, denuncias, el tigre y los encuentros del día."""
import unittest

from ampay import config
from ampay.datos import FAMOSOS, FAMOSOS_POR_MAPA, LUGARES
from ampay.foto import Foto
from ampay.partida import Partida


def chisme(sit="carrito", quien="gato", jug=80, otro=None):
    if sit == "pareja" and otro is None:
        otro = "yamila"
    if sit == "carrito" and otro is None:
        otro = "emoliente"
    return Foto(tipo="chisme", situacion=sit, protagonista=quien, otro=otro, jugosidad=jug, lugar="quiosco")


class TestPartida(unittest.TestCase):
    def test_mas_exagerado_mas_rating(self):
        p = Partida(0)
        g = [p.calcular(chisme(), t)[0] for t in ("suave", "picante", "bomba")]
        self.assertEqual(g[0], 8.0)
        self.assertLess(g[0], g[1])
        self.assertLess(g[1], g[2])

    def test_la_verdad_no_trae_riesgo(self):
        p = Partida(0)
        self.assertEqual(p.calcular(chisme(), "suave")[1], 0)
        self.assertGreater(p.calcular(chisme(), "picante")[1], 0)
        self.assertGreater(p.calcular(chisme(), "bomba")[1], p.calcular(chisme(), "picante")[1])

    def test_tres_inventados_seguidos_son_carceleta(self):
        p = Partida(0)
        for _ in range(config.DIAS):
            p.emitir(chisme(), "bomba")
            if p.estado != "jugando":
                break
            p.nuevo_dia()
        self.assertEqual(p.estado, "derrota_denuncias")
        self.assertEqual(p.denuncias, config.MAX_DENUNCIAS)

    def test_exagerar_todo_no_alcanza_para_la_carceleta(self):
        p = Partida(0)
        for _ in range(config.DIAS):
            p.emitir(chisme(), "picante")
            p.nuevo_dia() if p.dia < config.DIAS else None
        self.assertEqual(p.denuncias, 0)
        self.assertNotEqual(p.estado, "derrota_denuncias")

    def test_el_riesgo_se_acumula_entre_dias(self):
        p = Partida(0)
        p.emitir(chisme(), "bomba")
        p.nuevo_dia()
        p.emitir(chisme(), "picante")
        self.assertEqual(p.denuncias, 1)
        self.assertEqual(p.riesgo, 70 + 30 - config.RIESGO_DENUNCIA)

    def test_foto_aburrida_o_vacia_resta(self):
        p = Partida(0)
        self.assertEqual(p.calcular(None, "suave")[0], config.RATING_ABURRIDO)
        self.assertEqual(p.calcular(Foto(tipo="aburrida"), "picante")[0], config.RATING_ABURRIDO)
        self.assertEqual(p.calcular(chisme(jug=5), "suave")[0], config.RATING_ABURRIDO)

    def test_victoria_y_derrota_por_rating(self):
        for jug, esperado in ((100, "victoria"), (40, "derrota_rating")):
            p = Partida(0)
            for d in range(config.DIAS):
                p.emitir(chisme(jug=jug), "picante")
                if d < config.DIAS - 1:
                    p.nuevo_dia()
            self.assertEqual(p.estado, esperado, jug)

    def test_exclusiva_robada_vale_la_mitad(self):
        p = Partida(0)
        f = chisme()
        normal = p.calcular(f, "picante")[0]
        f.robada = True
        self.assertAlmostEqual(p.calcular(f, "picante")[0], round(normal * config.MULT_ROBADA, 1), places=1)

    def test_el_tigre_solo_sale_si_exageras(self):
        p = Partida(0)
        self.assertIsNone(p.emitir(chisme(), "suave").tigre)
        em = p.emitir(chisme("pareja", "paulin"), "bomba")
        self.assertIsNotNone(em.tigre)
        self.assertEqual(sorted(em.tigre.famosos), ["paulin", "yamila"])
        self.assertTrue(em.tigre.consecuencia)
        self.assertEqual(p.perseguidos, {"paulin": "pareja", "yamila": "pareja"})

    def test_el_titular_elegido_es_el_que_sale_al_aire(self):
        p = Partida(0)
        em = p.emitir(chisme(), "picante", "¡TITULAR DE PRUEBA!")
        self.assertEqual(em.titular, "¡TITULAR DE PRUEBA!")

    def test_elenco_distinto_cada_dia(self):
        p = Partida(3)
        for d in range(1, config.DIAS + 1):
            self.assertEqual(len(p.elencos[d]), FAMOSOS_POR_MAPA)
            self.assertTrue(set(p.elencos[d]) <= set(FAMOSOS))

    def test_encuentros_entre_famosos_de_hoy(self):
        for semilla in range(10):
            p = Partida(semilla)
            for _ in range(config.DIAS):
                citas = p.citas_del_dia()
                self.assertGreaterEqual(len(citas), 3)
                for c in citas:
                    self.assertIn(c.a, p.elenco)
                    self.assertIn(c.b, p.elenco)
                    self.assertIn(c.lugar, p.mapa.lugares)
                    self.assertIn(c.lugar, LUGARES)
                p.nuevo_dia()


if __name__ == "__main__":
    unittest.main()
