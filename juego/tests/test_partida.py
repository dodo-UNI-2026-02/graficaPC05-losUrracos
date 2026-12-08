"""Tests de las reglas de la partida: rating, denuncias, rumores que se vuelven verdad y citas."""
import unittest

from ampay import config
from ampay.foto import Foto
from ampay.datos import FAMOSOS, FAMOSOS_POR_MAPA, LUGARES, ROMANCE_SECRETO
from ampay.mapas import MAPAS
from ampay.partida import Partida, clave


def foto_pareja(a="paulin", b="yamila", jug=80, evidencia="floja", escandalo="infidelidad"):
    return Foto(tipo="pareja", pareja=(a, b), jugosidad=jug, evidencia=evidencia, lugar="hotel", escandalo=escandalo)


class TestEmitir(unittest.TestCase):
    def test_ganancia_segun_tono(self):
        p = Partida(0)
        g_suave, _ = p.calcular(foto_pareja(jug=60), "suave")
        g_picante, _ = p.calcular(foto_pareja(jug=60), "picante")
        g_bomba, _ = p.calcular(foto_pareja(jug=60), "bomba")
        self.assertEqual(g_suave, 6.0)
        self.assertLess(g_suave, g_picante)
        self.assertLess(g_picante, g_bomba)

    def test_evidencia_solida_no_trae_riesgo_salvo_bomba(self):
        p = Partida(0)
        self.assertEqual(p.calcular(foto_pareja(evidencia="solida"), "picante")[1], 0)
        self.assertGreater(p.calcular(foto_pareja(evidencia="solida"), "bomba")[1], 0)
        self.assertGreater(p.calcular(foto_pareja(evidencia="floja"), "picante")[1], 0)

    def test_foto_aburrida_baja_el_rating(self):
        p = Partida(0)
        p.rating = 5
        em = p.emitir(Foto(tipo="aburrida"), "suave")
        self.assertEqual(em.ganancia, config.RATING_ABURRIDO)
        self.assertEqual(p.rating, 5 + config.RATING_ABURRIDO)

    def test_sin_foto_es_relleno(self):
        p = Partida(0)
        em = p.emitir(None, "suave")
        self.assertLess(em.ganancia, 0)
        self.assertTrue(em.titular)

    def test_el_rating_no_baja_de_cero(self):
        p = Partida(0)
        p.emitir(None, "suave")
        self.assertEqual(p.rating, 0)

    def test_bombas_falsas_traen_denuncias_y_derrota(self):
        p = Partida(0)
        for _ in range(4):                                      # el mismo día, para no llegar al final
            p.emitir(foto_pareja(), "bomba")
            if p.estado != "jugando":
                break
        self.assertEqual(p.denuncias, config.MAX_DENUNCIAS)
        self.assertEqual(p.estado, "derrota_denuncias")

    def test_victoria_y_derrota_al_final(self):
        for rating, esperado in ((config.META_RATING + 1, "victoria"), (0, "derrota_rating")):
            p = Partida(0)
            p.dia = config.DIAS
            p.rating = rating
            p.emitir(Foto(tipo="solo", protagonista="gato", jugosidad=20, evidencia="solida"), "suave")
            self.assertEqual(p.estado, esperado)

    def test_ampayados_tienen_guardia_y_luego_disfraz(self):
        p = Partida(0)
        p.emitir(foto_pareja(evidencia="solida"), "suave")
        self.assertIn("paulin", p.guardias)
        self.assertNotIn("paulin", p.disfrazados)
        p.emitir(foto_pareja(evidencia="solida"), "suave")
        self.assertIn("paulin", p.disfrazados)


class TestTemasDelCursoEnLasReglas(unittest.TestCase):
    def test_foto_repetida_rinde_la_mitad(self):
        p = Partida(0)
        normal, _ = p.calcular(foto_pareja(jug=60), "suave")
        f = foto_pareja(jug=60)
        f.similitud = config.SIMILITUD_REPETIDA + 0.01
        repetida, _ = p.calcular(f, "suave")
        self.assertAlmostEqual(repetida, normal * config.MULT_REPETIDA, places=1)

    def test_retoque_solo_ayuda_de_noche(self):
        p = Partida(0)
        f = foto_pareja(jug=60)
        f.retocada = True
        f.noche = 0.0
        self.assertEqual(p.calcular(f, "suave")[0], 6.0)
        f.noche = 1.0
        self.assertAlmostEqual(p.calcular(f, "suave")[0], 6.0 * config.MULT_RETOQUE_NOCHE, places=1)

    def test_corrillo_cuenta_como_mas_gente(self):
        p = Partida(0)
        p.emitir(foto_pareja(), "picante")
        p.nuevo_dia()
        r = p.rumores[clave("paulin", "yamila")]
        for i in range(config.CONTAGIADOS_PARA_CALLE - config.BONO_CORRILLO):
            p.contagiar(r, f"extra_{i}")
        self.assertFalse(r.completo)
        r.corrillo = config.TAMANO_CORRILLO                      # se juntaron 3 a chismear
        self.assertIsNotNone(p.revisar(r))
        self.assertTrue(r.completo)


class TestTresPersonasHacenUnTigre(unittest.TestCase):
    def test_el_rumor_necesita_tv_diario_y_calle(self):
        p = Partida(0)
        p.emitir(foto_pareja(), "picante")
        r = p.rumores[clave("paulin", "yamila")]
        self.assertEqual(r.repeticiones, 1)                      # solo la tele
        for i in range(config.CONTAGIADOS_PARA_CALLE):
            self.assertIsNone(p.contagiar(r, f"extra_{i}"))     # sin diario todavía no se completa
        self.assertFalse(r.completo)
        p.nuevo_dia()                                            # sale en el diario
        self.assertEqual(r.repeticiones, 3)
        msg = p.contagiar(r, "extra_99")
        self.assertTrue(r.completo)
        self.assertIn("SÍ están juntos", msg)

    def test_el_chisme_hecho_verdad_cambia_las_parejas_y_perdona_el_riesgo(self):
        p = Partida(0)
        p.emitir(foto_pareja(), "picante")
        riesgo_antes = p.riesgo
        self.assertGreater(riesgo_antes, 0)
        p.nuevo_dia()
        r = p.rumores[clave("paulin", "yamila")]
        rating_antes = p.rating
        for i in range(config.CONTAGIADOS_PARA_CALLE):
            p.contagiar(r, f"extra_{i}")
        self.assertTrue(p.relaciones.son_pareja("paulin", "yamila"))
        self.assertIsNone(p.relaciones.pareja["brenda"])         # la ex queda soltera
        self.assertIsNone(p.relaciones.pareja["cristian"])
        self.assertEqual(p.riesgo, 0)                            # ya no es mentira: no hay a quién denunciar
        self.assertEqual(p.rating, rating_antes + config.BONO_PROFECIA)

    def test_pareja_oficial_no_genera_rumor(self):
        p = Partida(0)
        p.emitir(foto_pareja("paulin", "brenda", escandalo="oficial"), "suave")
        self.assertEqual(p.rumores, {})

    def test_rumores_activos_solo_desde_el_dia_siguiente(self):
        p = Partida(0)
        p.emitir(foto_pareja(), "picante")
        self.assertEqual(p.rumores_activos(), [])
        p.nuevo_dia()
        self.assertEqual(len(p.rumores_activos()), 1)


class TestMapasYElenco(unittest.TestCase):
    def test_tres_mapas_distintos_uno_por_dia(self):
        self.assertEqual(config.DIAS, len(MAPAS))
        p = Partida(0)
        vistos = []
        for _ in range(config.DIAS):
            vistos.append(p.mapa.id)
            for lugar in p.mapa.lugares + p.mapa.dia + p.mapa.noche + p.mapa.romanticos:
                self.assertIn(lugar, LUGARES)
            p.nuevo_dia()
        self.assertEqual(len(set(vistos)), config.DIAS)
        # los mapas no comparten lugares: son de verdad distintos
        todos = [l for m in MAPAS for l in m.lugares]
        self.assertEqual(len(todos), len(set(todos)))

    def test_en_cada_mapa_salen_solo_algunos_famosos_al_azar(self):
        elencos = set()
        for semilla in range(10):
            p = Partida(semilla)
            for d in range(1, config.DIAS + 1):
                hoy = p.elencos[d]
                self.assertEqual(len(hoy), FAMOSOS_POR_MAPA)
                self.assertLess(len(hoy), len(FAMOSOS))
                self.assertTrue(set(ROMANCE_SECRETO) <= set(hoy))
                elencos.add(tuple(hoy))
        self.assertGreater(len(elencos), 10)                     # cambia de partida en partida

    def test_las_citas_son_entre_los_de_hoy_y_en_lugares_del_mapa(self):
        for semilla in range(6):
            p = Partida(semilla)
            for _ in range(config.DIAS):
                for c in p.citas_del_dia():
                    self.assertIn(c.a, p.elenco)
                    self.assertIn(c.b, p.elenco)
                    self.assertIn(c.lugar, p.mapa.lugares)
                p.nuevo_dia()

    def test_carritos_sin_saturar(self):
        for m in MAPAS:
            self.assertLessEqual(len(m.carritos), 2)
            self.assertIn("emoliente", [c[0] for c in m.carritos])


class TestPersonajesNuevos(unittest.TestCase):
    def test_senito_duplica_el_riesgo_de_la_bomba(self):
        p = Partida(0)
        normal = p.calcular(foto_pareja("paulin", "yamila"), "bomba")[1]
        senito = p.calcular(foto_pareja("senito", "yamila"), "bomba")[1]
        self.assertEqual(senito, normal * 2)
        self.assertEqual(p.calcular(foto_pareja("senito", "yamila"), "picante")[1],
                         p.calcular(foto_pareja("paulin", "yamila"), "picante")[1])

    def test_lopera_transmite_en_vivo(self):
        p = Partida(0)
        p.emitir(foto_pareja("lopera", "gato", escandalo="infidelidad"), "picante")
        self.assertEqual(len(p.rumores[clave("lopera", "gato")].contagiados), 2)

    def test_exclusiva_robada_vale_la_mitad(self):
        p = Partida(0)
        f = foto_pareja(jug=60)
        normal = p.calcular(f, "suave")[0]
        f.robada = True
        self.assertAlmostEqual(p.calcular(f, "suave")[0], normal * config.MULT_ROBADA, places=1)
        p.robados.add(clave("paulin", "yamila"))
        p.nuevo_dia()
        self.assertEqual(p.robados, set())


class TestCitas(unittest.TestCase):
    def test_cada_dia_hay_cita_secreta_real_y_coincidencias(self):
        p = Partida(5)
        for _ in range(config.DIAS):
            citas = p.citas_del_dia()
            secretas = [c for c in citas if c.secreta]
            self.assertEqual(len(secretas), 1)
            self.assertTrue(secretas[0].real)
            self.assertTrue(any(not c.real for c in citas))
            self.assertEqual(p.prediccion(citas), secretas[0].lugar)
            for c in citas:
                self.assertFalse(p.relaciones.son_pareja(c.a, c.b) and not c.real)
            p.nuevo_dia()

    def test_nadie_tiene_dos_citas_a_la_vez(self):
        p = Partida(11)
        for _ in range(config.DIAS):
            citas = p.citas_del_dia()
            for i, c in enumerate(citas):
                for d in citas[i + 1:]:
                    if {c.a, c.b} & {d.a, d.b} and not (c.real and d.real):
                        self.assertGreaterEqual(abs(c.t0 - d.t0), 0.14)
            p.nuevo_dia()


if __name__ == "__main__":
    unittest.main()
