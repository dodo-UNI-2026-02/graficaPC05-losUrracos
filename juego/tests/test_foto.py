"""Tests del Ampayómetro (ampay/foto.py)."""
import unittest
from types import SimpleNamespace

from ampay.datos import Relaciones, LUGARES
from ampay.foto import evaluar


def persona(id, x, y, mira=(0, 1), tipo="famoso", **kw):
    base = dict(id=id, tipo=tipo, x=x, y=y, mira=mira, visible=True, disfrazado=False, cita_con=None,
                bloqueando=False)
    base.update(kw)
    return SimpleNamespace(**base)


def visor_en(x, y, w=100, h=68):
    return (x - w / 2, y - 12 - h / 2, w, h)


HOTEL = LUGARES["hotel"].puerta
NOCHE = 0.9


class TestAmpayometro(unittest.TestCase):
    def setUp(self):
        self.rel = Relaciones()

    def test_ampay_perfecto_en_el_hotel_de_noche(self):
        x, y = HOTEL
        a = persona("paulin", x - 6, y, mira=(1, 0), cita_con="yamila")
        b = persona("yamila", x + 6, y, mira=(-1, 0), cita_con="paulin")
        foto = evaluar(visor_en(x, y), [a, b], NOCHE, self.rel, zoom=1)
        self.assertEqual(foto.tipo, "pareja")
        self.assertGreaterEqual(foto.jugosidad, 90)
        self.assertEqual(foto.evidencia, "solida")
        self.assertEqual(foto.escandalo, "infidelidad")      # Paulin tiene pareja oficial (Brenda)

    def test_los_ex_juntos_son_reconciliacion(self):
        x, y = HOTEL
        a = persona("carlota", x - 6, y, mira=(1, 0))
        b = persona("cristian", x + 6, y, mira=(-1, 0))
        rel = Relaciones()
        rel.pareja["cristian"] = None
        foto = evaluar(visor_en(x, y), [a, b], NOCHE, rel, zoom=1)
        self.assertEqual(foto.escandalo, "reconciliacion")

    def test_el_lugar_es_del_mapa_de_hoy(self):
        x, y = HOTEL
        a = persona("paulin", x - 6, y, mira=(1, 0))
        b = persona("yamila", x + 6, y, mira=(-1, 0))
        lugares = ("club", "sunset", "condominio", "canillita", "sombrillas", "orilla")
        foto = evaluar(visor_en(x, y), [a, b], NOCHE, self.rel, zoom=1, lugares=lugares)
        self.assertEqual(foto.lugar, "club")
        self.assertIn("+ club de noche", foto.motivos)

    def test_de_espaldas_y_lejos_es_aburrido(self):
        x, y = 300, 180
        a = persona("paulin", x - 25, y, mira=(-1, 0))
        b = persona("yamila", x + 25, y, mira=(1, 0))
        foto = evaluar(visor_en(x, y, 124, 84), [a, b], 0.2, self.rel)
        self.assertLess(foto.jugosidad, 15)
        self.assertIn("- ni se miran", foto.motivos)
        self.assertEqual(foto.evidencia, "floja")

    def test_mirarse_sube_el_puntaje(self):
        x, y = 300, 180
        espalda = evaluar(visor_en(x, y), [persona("gato", x - 6, y, (-1, 0)), persona("brenda", x + 6, y, (1, 0))],
                          0.2, self.rel)
        frente = evaluar(visor_en(x, y), [persona("gato", x - 6, y, (1, 0)), persona("brenda", x + 6, y, (-1, 0))],
                         0.2, self.rel)
        self.assertGreater(frente.jugosidad, espalda.jugosidad * 2)

    def test_el_hotel_pica_mas_de_noche(self):
        x, y = HOTEL
        par = [persona("gato", x - 6, y, (1, 0)), persona("brenda", x + 6, y, (-1, 0))]
        tarde = evaluar(visor_en(x, y, 124, 84), par, 0.1, self.rel)
        noche = evaluar(visor_en(x, y, 124, 84), par, NOCHE, self.rel)
        self.assertGreater(noche.jugosidad, tarde.jugosidad)

    def test_pareja_oficial_aburre(self):
        x, y = HOTEL
        oficial = evaluar(visor_en(x, y), [persona("paulin", x - 6, y, (1, 0)), persona("brenda", x + 6, y, (-1, 0))],
                          NOCHE, self.rel)
        infiel = evaluar(visor_en(x, y), [persona("paulin", x - 6, y, (1, 0)), persona("yamila", x + 6, y, (-1, 0))],
                         NOCHE, self.rel)
        self.assertEqual(oficial.escandalo, "oficial")
        self.assertLess(oficial.jugosidad, infiel.jugosidad / 2)

    def test_la_combi_arruina_la_foto(self):
        x, y = 300, 170
        par = [persona("gato", x - 6, y, (1, 0)), persona("brenda", x + 6, y, (-1, 0))]
        rect = visor_en(x, y)
        foto = evaluar(rect, par, NOCHE, self.rel, obstaculos=[(rect[0], rect[1], 66, 50)])
        self.assertEqual(foto.tipo, "arruinada")
        self.assertEqual(foto.jugosidad, 0)

    def test_guardaespaldas_tapa_el_lente(self):
        x, y = 300, 170
        gente = [persona("gato", x - 6, y, (1, 0)), persona("brenda", x + 6, y, (-1, 0)),
                 persona("guardia_gato", x, y + 8, tipo="guardia", bloqueando=True)]
        self.assertEqual(evaluar(visor_en(x, y), gente, NOCHE, self.rel).arruinada, "¡Mano en el lente!")

    def test_disfrazado_solo_se_reconoce_con_zoom_maximo(self):
        x, y = HOTEL
        par = [persona("gato", x - 6, y, (1, 0), disfrazado=True), persona("brenda", x + 6, y, (-1, 0))]
        lejos = evaluar(visor_en(x, y, 124, 84), par, NOCHE, self.rel, zoom=0)
        cerca = evaluar(visor_en(x, y, 78, 52), par, NOCHE, self.rel, zoom=2)
        self.assertNotEqual(lejos.tipo, "pareja")
        self.assertEqual(cerca.tipo, "pareja")

    def test_fuera_del_encuadre_no_cuenta(self):
        a = persona("paulin", 100, 200, (1, 0))
        b = persona("yamila", 400, 200, (-1, 0))
        foto = evaluar(visor_en(100, 200), [a, b], NOCHE, self.rel)
        self.assertEqual(foto.tipo, "solo")
        self.assertEqual(foto.protagonista, "paulin")

    def test_nadie_famoso(self):
        foto = evaluar(visor_en(300, 200), [persona("extra_1", 300, 200, tipo="extra")], 0.5, self.rel)
        self.assertEqual(foto.tipo, "aburrida")

    def test_la_beba_sideral_vale_algo_y_no_tiene_riesgo(self):
        foto = evaluar(visor_en(300, 190), [persona("beba", 300, 190, tipo="beba")], 0.3, self.rel)
        self.assertEqual(foto.tipo, "beba")
        self.assertEqual(foto.evidencia, "solida")
        self.assertGreater(foto.jugosidad, 30)

    def test_jugosidad_siempre_entre_0_y_100(self):
        import random
        rng = random.Random(0)
        ids = ["paulin", "brenda", "cristian", "yamila", "morsita", "gato"]
        for _ in range(300):
            gente = [persona(i, rng.uniform(0, 640), rng.uniform(110, 300), (rng.uniform(-1, 1), rng.uniform(-1, 1)))
                     for i in ids]
            foto = evaluar(visor_en(rng.uniform(60, 580), rng.uniform(60, 280)), gente, rng.random(), self.rel,
                           zoom=rng.randint(0, 2))
            self.assertGreaterEqual(foto.jugosidad, 0)
            self.assertLessEqual(foto.jugosidad, 100)


if __name__ == "__main__":
    unittest.main()
