"""Tests del Ampayómetro (ampay/foto.py): el chisme sale de lo que el famoso tiene al lado."""
import unittest
from types import SimpleNamespace

from ampay.foto import evaluar

X, Y = 300, 230


def ent(id, x, y, tipo="famoso", **datos):  # datos: p. ej. vende="emoliente" para un carrito
    if "vende" in datos:
        datos["tipo"] = datos.pop("vende")
    return SimpleNamespace(id=id, tipo=tipo, x=x, y=y, mira=(0, 1), visible=True, datos=datos)


def visor_en(x, y, w=100, h=68):
    return (x - w / 2, y - 12 - h / 2, w, h)


class TestAmpayometro(unittest.TestCase):
    def foto(self, *entidades, visor=None, obstaculos=()):
        return evaluar(visor or visor_en(X, Y), list(entidades), 0.3, obstaculos)

    def test_dos_famosos_juntos_son_pareja(self):
        f = self.foto(ent("paulin", X - 6, Y), ent("yamila", X + 6, Y))
        self.assertEqual((f.tipo, f.situacion), ("chisme", "pareja"))
        self.assertEqual(sorted(f.famosos), ["paulin", "yamila"])
        self.assertGreater(f.jugosidad, 80)

    def test_famoso_junto_al_carrito(self):
        f = self.foto(ent("gato", X - 8, Y), ent("carrito_emoliente", X + 8, Y, "carrito", vende="emoliente"))
        self.assertEqual(f.situacion, "carrito")
        self.assertEqual(f.otro, "emoliente")
        self.assertEqual(f.famosos, ["gato"])

    def test_famoso_con_el_perro(self):
        f = self.foto(ent("gato", X - 6, Y), ent("firulais", X + 6, Y, "perro"))
        self.assertEqual(f.situacion, "perro")

    def test_chicas_solo_cuentan_para_ellos_y_musculosos_para_ellas(self):
        chica = ent("chica_0", X + 8, Y, "chica")
        musculoso = ent("musculoso_0", X + 8, Y, "musculoso")
        self.assertEqual(self.foto(ent("paulin", X - 6, Y), chica).situacion, "chicas")
        self.assertEqual(self.foto(ent("brenda", X - 6, Y), chica).situacion, "solo")
        self.assertEqual(self.foto(ent("brenda", X - 6, Y), musculoso).situacion, "musculosos")
        self.assertEqual(self.foto(ent("paulin", X - 6, Y), musculoso).situacion, "solo")

    def test_solo_pica_poco(self):
        solo = self.foto(ent("gato", X, Y))
        pareja = self.foto(ent("paulin", X - 6, Y), ent("yamila", X + 6, Y))
        self.assertEqual(solo.situacion, "solo")
        self.assertLess(solo.jugosidad, 35)
        self.assertLess(solo.jugosidad, pareja.jugosidad)

    def test_lejos_vale_menos_que_cerca(self):
        cerca = self.foto(ent("gato", X - 6, Y), ent("firulais", X + 6, Y, "perro"))
        lejos = self.foto(ent("gato", X - 16, Y), ent("firulais", X + 16, Y, "perro"))
        self.assertLess(lejos.jugosidad, cerca.jugosidad)

    def test_centrado_vale_mas_que_en_el_borde(self):
        par = (ent("paulin", X - 6, Y), ent("yamila", X + 6, Y))
        centro = self.foto(*par)
        borde = self.foto(*par, visor=visor_en(X + 38, Y))
        self.assertLess(borde.jugosidad, centro.jugosidad)

    def test_sin_famosos_es_aburrida(self):
        f = self.foto(ent("extra_1", X, Y, "extra"))
        self.assertEqual(f.tipo, "aburrida")
        self.assertEqual(f.famosos, [])

    def test_la_combi_arruina_la_foto(self):
        x, y, w, h = visor_en(X, Y)
        f = self.foto(ent("paulin", X - 6, Y), ent("yamila", X + 6, Y), obstaculos=[(x, y, w, h, "combi")])
        self.assertEqual(f.tipo, "arruinada")
        self.assertIn("combi", f.arruinada)

    def test_elige_el_mejor_chisme_del_encuadre(self):
        f = self.foto(ent("gato", X - 6, Y), ent("firulais", X - 18, Y, "perro"), ent("yamila", X + 6, Y))
        self.assertEqual(f.situacion, "pareja")


if __name__ == "__main__":
    unittest.main()
