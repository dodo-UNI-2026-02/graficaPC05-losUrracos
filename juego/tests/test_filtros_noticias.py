"""Tests de los filtros de imagen, los titulares y los sonidos generados."""
import random
import unittest
from unittest.mock import Mock, patch

import numpy as np

from ampay import filtros, noticias, sonido
from ampay.foto import Foto


class TestFiltros(unittest.TestCase):
    def setUp(self):
        self.img = np.random.default_rng(0).integers(0, 256, (52, 78, 3), dtype=np.uint8)

    def test_tv_mantiene_forma_y_tipo(self):
        out = filtros.tv_arr(self.img)
        self.assertEqual(out.shape, self.img.shape)
        self.assertEqual(out.dtype, np.uint8)

    def test_tv_oscurece_las_esquinas(self):
        blanco = np.full((60, 80, 3), 200, np.uint8)
        out = filtros.tv_arr(blanco)
        self.assertLess(out[:3, :3].mean(), out[28:32, 38:42].mean())

    def test_periodico_es_a_color(self):
        rojo = np.zeros((12, 12, 3), np.uint8)
        rojo[..., 0] = 220
        out = filtros.periodico_arr(rojo)
        self.assertEqual(out.shape, rojo.shape)
        self.assertGreater(out[..., 0].mean(), out[..., 2].mean() + 80)     # lo rojo sigue rojo
        blanco = filtros.periodico_arr(np.full((12, 12, 3), 255, np.uint8))
        self.assertGreater(blanco[..., 0].mean(), blanco[..., 2].mean())    # el papel es crema, no blanco
        self.assertLessEqual(len(np.unique(filtros.periodico_arr(self.img)[..., 1])), 12)  # pocas tintas

    def test_noche_oscurece_y_azula(self):
        gris = np.full((4, 4, 3), 200, np.uint8)
        out = filtros.noche_arr(gris, 1.0)
        self.assertLess(out[..., 0].mean(), out[..., 2].mean())
        self.assertTrue((filtros.noche_arr(gris, 0.0) == gris).all())

    def test_gris(self):
        out = filtros.gris_arr(self.img)
        self.assertEqual(out.shape, self.img.shape)
        self.assertTrue((out[..., 0] == out[..., 2]).all())

    def test_miniatura(self):
        self.assertEqual(filtros.miniatura_arr(self.img, 3).shape, (156, 234, 3))


class TestTemasDelCurso(unittest.TestCase):
    def setUp(self):
        g = np.tile(np.linspace(0, 255, 80), (48, 1))
        self.img = np.stack([g, g[::-1], np.full_like(g, 120)], -1).astype(np.uint8)

    # Sem02 / Sem05
    def test_ycbcr_ida_y_vuelta(self):
        rnd = np.random.default_rng(1).integers(0, 256, (20, 20, 3), dtype=np.uint8)
        self.assertLessEqual(np.abs(filtros.a_rgb(filtros.a_ycbcr(rnd)).astype(int) - rnd).max(), 1)

    def test_dct_ortonormal(self):
        self.assertTrue(np.allclose(filtros.DCT @ filtros.DCT.T, np.eye(8)))

    def test_jpeg_peor_calidad_mas_error(self):
        errores = [np.abs(filtros.jpeg_arr(self.img, q).astype(int) - self.img).mean() for q in (95, 50, 10)]
        self.assertLess(errores[0], errores[1])
        self.assertLess(errores[1], errores[2])

    def test_jpeg_tamanos_no_multiplos_de_8(self):
        out = filtros.jpeg_arr(self.img[:37, :61], 50)
        self.assertEqual(out.shape, (37, 61, 3))

    def test_tabla_de_calidad(self):
        self.assertTrue((filtros.tabla_calidad(filtros.Q_LUMA, 50) == filtros.Q_LUMA).all())
        self.assertTrue((filtros.tabla_calidad(filtros.Q_LUMA, 10) > filtros.Q_LUMA).all())

    def test_reenviar_acumula_artefactos(self):
        e1 = np.abs(filtros.reenviar_arr(self.img, 1).astype(int) - self.img).mean()
        e6 = np.abs(filtros.reenviar_arr(self.img, 6).astype(int) - self.img).mean()
        self.assertGreater(e6, e1)

    # Sem01
    def test_ecualizar_estira_el_histograma(self):
        oscura = (self.img // 4).astype(np.uint8)
        eq = filtros.ecualizar_arr(oscura)
        y = filtros.a_ycbcr(eq)[..., 0]
        self.assertGreater(y.max() - y.min(), 200)
        self.assertGreater(eq.mean(), oscura.mean() * 2)

    def test_ecualizar_imagen_plana_no_falla(self):
        plana = np.full((10, 10, 3), 77, np.uint8)
        self.assertTrue((filtros.ecualizar_arr(plana) == plana).all())

    # Sem03
    def test_similitud_de_histogramas(self):
        h = filtros.histograma_arr(self.img)
        self.assertAlmostEqual(h.sum(), 1.0)
        self.assertAlmostEqual(filtros.similitud_hist(h, h), 1.0)
        otra = filtros.histograma_arr(255 - self.img)
        self.assertLess(filtros.similitud_hist(h, otra), 0.9)
        movida = filtros.histograma_arr(np.roll(self.img, 5, axis=1))   # mismo contenido, otro encuadre
        self.assertGreater(filtros.similitud_hist(h, movida), 0.85)


class TestNoticias(unittest.TestCase):
    SITUACIONES = ("pareja", "carrito", "perro", "chicas", "musculosos", "solo")

    def chisme(self, sit):
        quien = "brenda" if sit == "musculosos" else "paulin"
        otro = {"pareja": "yamila", "carrito": "anticuchos"}.get(sit)
        return Foto(tipo="chisme", situacion=sit, protagonista=quien, otro=otro, jugosidad=80, lugar="hotel")

    def test_titulares_con_nombres_para_cada_chisme(self):
        rng = random.Random(0)
        for sit in self.SITUACIONES:
            for tono in ("suave", "picante", "bomba"):
                t = noticias.titular(self.chisme(sit), tono, rng)
                self.assertNotIn("{", t)
                self.assertTrue(any(n in t.upper() for n in ("PAULIN", "BRENDA")), (sit, tono, t))
        self.assertIn("ANTICUCHOS", noticias.titular(self.chisme("carrito"), "bomba", rng).upper())

    def test_portada_para_todos_los_tipos(self):
        fotos = [self.chisme(s) for s in self.SITUACIONES] + [Foto(tipo="aburrida"), Foto(tipo="arruinada")]
        for foto in fotos:
            diario, grande, bajada = noticias.portada(foto, random.Random(1))
            self.assertIn(diario, noticias.DIARIOS)
            self.assertTrue(grande and bajada)

    def test_el_tigre_solo_si_se_exagera(self):
        for sit in self.SITUACIONES:
            self.assertIsNone(noticias.tigre(self.chisme(sit), "suave"))
            self.assertTrue(noticias.tigre(self.chisme(sit), "picante"))
            self.assertTrue(noticias.tigre(self.chisme(sit), "bomba"))
        self.assertIsNone(noticias.tigre(Foto(tipo="aburrida"), "bomba"))

    def test_reacciones_segun_ganancia(self):
        self.assertTrue(set(noticias.reacciones(10, random.Random(0))) <= set(noticias.REACCIONES["alta"]))
        self.assertTrue(set(noticias.reacciones(-2, random.Random(0))) <= set(noticias.REACCIONES["baja"]))


class TestSonido(unittest.TestCase):
    def test_ondas_validas(self):
        for f in (sonido.obturador, sonido.pop, sonido.caja_registradora, sonido.trombon_triste, sonido.bocina,
                  sonido.estrellitas, sonido.zumbido, sonido.jingle):
            onda = f()
            self.assertGreater(len(onda), 100, f.__name__)
            self.assertTrue(np.isfinite(onda).all(), f.__name__)

    def test_cumbia_dura_cuatro_compases(self):
        onda = sonido.cumbia(4, 100)
        self.assertAlmostEqual(len(onda) / sonido.SR, 4 * 4 * 60 / 100, places=2)
        self.assertLess(np.abs(onda).max(), 3)

    def test_sin_audio_no_falla(self):
        s = sonido.Sonidos(activo=False)
        s.tocar("obturador")
        s.musica_on()
        s.fijar_volumen(0)
        s.musica_off()

    def test_volumen_maestro_ajusta_musica_y_efectos_en_curso(self):
        s = sonido.Sonidos(activo=False)
        efecto = s.sonidos["pop"] = Mock()
        with patch("ampay.sonido._archivo", return_value="musica.mp3"), patch("pygame.mixer.music") as musica:
            s.fijar_volumen(0.5)
            s.musica_on(0.4)
            musica.set_volume.assert_called_with(0.2)
            s.tocar("pop", 0.8)
            efecto.set_volume.assert_called_with(0.4)
            s.pausar_musica()
            s.fijar_volumen(-1)
            self.assertTrue(s.mudo)
            musica.set_volume.assert_called_with(0)
            efecto.set_volume.assert_called_with(0)
            s.tocar("pop", 0.8)
            s.fijar_volumen(2)
            self.assertEqual(s.volumen, 1)
            s.reanudar_musica()
            musica.set_volume.assert_called_with(0.4)
            efecto.set_volume.assert_called_with(0.8)
            musica.pause.assert_called_once()
            musica.unpause.assert_called_once()
            musica.play.assert_called_once()
            efecto.play.assert_called_once()

    def test_cumbia_de_respaldo_respeta_el_volumen(self):
        s = sonido.Sonidos(activo=False)
        cumbia = s.sonidos["cumbia"] = Mock()
        with patch("ampay.sonido._archivo", side_effect=["calle.mp3", None]), patch("pygame.mixer.music") as musica:
            s.musica_on(0.4)
            s.fijar_volumen(0.5)
            s.musica_on(0.4, "edicion")
            musica.stop.assert_called_once()
            cumbia.set_volume.assert_called_with(0.2)
            s.fijar_volumen(0.25)
            cumbia.set_volume.assert_called_with(0.1)
            cumbia.play.assert_called_once_with(loops=-1)


if __name__ == "__main__":
    unittest.main()
