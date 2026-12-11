"""Tests de integración: el juego completo corre sin ventana, de la portada al final."""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "herramientas"))

import pygame  # noqa: E402

from ampay import config, packs  # noqa: E402
from ampay.app import App  # noqa: E402
from ampay.escenas import AlAire, Calle, Edicion, Final, InicioDia, Portada, Tutorial  # noqa: E402
from ampay.mundo import Mundo  # noqa: E402
from ampay.partida import Partida  # noqa: E402
from ampay.sprites import dibujar_entidad  # noqa: E402
import bot  # noqa: E402


class TestJuegoCompleto(unittest.TestCase):
    def test_partidas_completas_con_el_bot(self):
        for semilla, tono in ((1, "picante"), (2, "bomba"), (3, "suave")):
            r = bot.jugar(semilla, 0.6, tono)
            self.assertIn(r["estado"], ("victoria", "derrota_rating", "derrota_denuncias"), r)
            if r["estado"] != "derrota_denuncias":
                self.assertEqual(r["dias"], config.DIAS)
            self.assertEqual(len(r["ganancias"]), r["dias"])

    def test_pasa_por_todas_las_escenas(self):
        app = App(semilla=4, sonido=False)
        b = bot.Bot(app, 0.6)
        vistas = set()
        for _ in range(int(400 / bot.DT)):
            app.paso(b.eventos(bot.DT), bot.DT)
            vistas.add(type(app.escena))
            if isinstance(app.escena, Final):
                break
        self.assertEqual(vistas, {Portada, Tutorial, InicioDia, Calle, Edicion, AlAire, Final})

    def test_foto_manual_con_clic(self):
        app = App(semilla=5, sonido=False)
        app.nueva_partida()
        for _ in range(30):                                       # la portada del día espera un toque
            app.paso([], bot.DT)
        app.paso([bot.ev_clic((320, 200))], bot.DT)              # sale de InicioDia
        calle = app.escena
        self.assertIsInstance(calle, Calle)
        app.paso([bot.ev_mover((300, 200)), bot.ev_clic((300, 200))], bot.DT)
        self.assertEqual(len(calle.fotos), 1)
        foto, img = calle.fotos[0]
        self.assertEqual(img.get_size(), config.ZOOMS[0])
        # rueda = zoom y el visor nunca se sale de la calle
        app.paso([pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=1, flipped=False, precise_x=0.0, precise_y=0.0,
                                     touch=False), bot.ev_mover((639, 299))], bot.DT)
        x, y, w, h = calle.visor
        self.assertEqual((w, h), config.ZOOMS[1])
        self.assertLessEqual(x + w, config.ANCHO)
        self.assertLessEqual(y + h, config.ALTO_CALLE)
        # máximo 3 fotos por día
        for _ in range(5):
            app.paso([bot.ev_clic((300, 200))], bot.DT)
        self.assertEqual(len(calle.fotos), config.FOTOS_POR_DIA)
        # el botón «¡AL CANAL!» lleva a la sala de edición
        app.paso([bot.ev_clic(calle.boton_canal().center)], bot.DT)
        app.paso([], bot.DT)
        self.assertIsInstance(app.escena, Edicion)

    def test_parlante_abre_y_ajusta_volumen_sin_tomar_fotos(self):
        app = App(semilla=5, sonido=False)
        app.nueva_partida()
        for _ in range(30):
            app.paso([], bot.DT)
        app.paso([bot.ev_clic((320, 200))], bot.DT)
        calle = app.escena
        boton = app.boton_sonido.center
        app.paso([bot.ev_clic(boton)], bot.DT)
        self.assertTrue(app.volumen_abierto)
        self.assertEqual(app.son.volumen, 1.0)

        barra = app.barra_volumen
        app.paso([bot.ev_clic(barra.center)], bot.DT)
        self.assertAlmostEqual(app.son.volumen, 0.5, delta=0.01)
        app.paso([bot.ev_mover((barra.left - 30, barra.centery))], bot.DT)
        self.assertTrue(app.son.mudo)
        app.paso([bot.ev_mover((barra.right + 2, barra.centery))], bot.DT)
        self.assertEqual(app.son.volumen, 1.0)
        x = barra.left + round((barra.width - 1) * 0.25)
        y = barra.bottom + 40   # soltar fuera del panel termina el arrastre
        soltar = pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(x * config.ESCALA, y * config.ESCALA))
        app.paso([soltar, bot.ev_mover((300, 200))], bot.DT)
        self.assertEqual(app.son.volumen, 0.25)

        app.paso([bot.ev_clic((300, 200))], bot.DT)
        self.assertFalse(app.volumen_abierto)
        self.assertEqual(calle.fotos, [])                        # el clic de cierre no llegó a la cámara
        app.paso([bot.ev_clic(boton)], bot.DT)
        app.paso([bot.ev_clic(boton)], bot.DT)
        self.assertFalse(app.volumen_abierto)
        self.assertFalse(app.son.mudo)
        app.paso([bot.ev_clic((300, 200))], bot.DT)
        self.assertEqual(len(calle.fotos), 1)

    def test_el_volumen_se_conserva_al_empezar_partida(self):
        app = App(semilla=5, sonido=False, volumen=0)
        self.assertTrue(app.son.mudo)
        app.paso([bot.ev_clic(app.boton_sonido.center), bot.ev_clic(app.barra_volumen.center)], bot.DT)
        self.assertAlmostEqual(app.son.volumen, 0.5, delta=0.01)
        volumen = app.son.volumen
        app.nueva_partida()
        self.assertEqual(app.son.volumen, volumen)

    def test_el_teclado_no_hace_nada(self):
        app = App(semilla=5, sonido=False)
        app.nueva_partida()
        for _ in range(30):
            app.paso([], bot.DT)
        calle = app.escena
        tecla = lambda k: pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)
        for k in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_m, pygame.K_ESCAPE):
            self.assertTrue(app.paso([tecla(k)], bot.DT))
        self.assertIs(app.escena, calle)
        self.assertFalse(app.son.mudo)

    def test_musica_de_la_previa_y_la_calle(self):
        app = App(semilla=6, sonido=False)
        with patch.object(app.son, "musica_on") as musica:
            app.nueva_partida()
            for dia in range(1, config.DIAS + 1):
                if dia > 1:
                    app.partida.dia = dia
                    app.cambiar(InicioDia(app))
                musica.assert_called_once_with(0.3, "inicio_dia")
                musica.reset_mock()
                app.escena.actualizar(0.7)
                app.paso([bot.ev_clic((320, 200))], bot.DT)
                self.assertIsInstance(app.escena, Calle)
                musica.assert_called_once_with(0.3)
                musica.reset_mock()

    def test_el_grupo_de_playa_dibuja_las_tres_variantes_de_piskel(self):
        partida = Partida(5)
        partida.dia = 2
        hoja = pygame.image.load(str(packs.CHICAS_PLAYA))
        self.assertEqual(hoja.get_size(), (256, 432))
        with patch.object(config, "ARTE", "packs"), patch("pygame.time.get_ticks", return_value=0):
            chicas = Mundo(partida, 5).grupos["chica"]["miembros"]
            self.assertEqual([b.x - a.x for a, b in zip(chicas, chicas[1:])], [20, 20])
            medidas = ((27, 40, 35), (29, 44, 38), (29, 44, 38))
            for k, (chica, (ancho, alto, pie)) in enumerate(zip(chicas, medidas)):
                chica.x, chica.y = 16, 41
                chica.paso = 2.0
                for mira, fila, espejo in (((0, 1), 1, False), ((0, -1), 2, False),
                                           ((-1, 0), 0, False), ((1, 0), 0, True)):
                    chica.mira = mira
                    for moviendo in (False, True):
                        chica.moviendo = moviendo
                        with self.subTest(variante=k, mira=mira, moviendo=moviendo):
                            col = 6 if moviendo else packs.fase_de(chica.id)
                            cuadro = hoja.subsurface((col * 32, (k * 3 + fila) * 48, 32, 48))
                            cuadro = pygame.transform.scale(cuadro, (ancho, alto))
                            if espejo:
                                cuadro = pygame.transform.flip(cuadro, True, False)
                            esperado = pygame.Surface((32, 48), pygame.SRCALPHA)
                            esperado.blit(cuadro, (16 - ancho // 2, 41 - pie))
                            real = pygame.Surface((32, 48), pygame.SRCALPHA)
                            dibujar_entidad(real, chica, 0)
                            silueta = real.get_bounding_rect(128)
                            self.assertIn(silueta.height, (31, 32, 33, 34))   # dibujo a mano: ±1 px
                            self.assertLessEqual(silueta.width, 17)
                            self.assertIn(silueta.bottom, (40, 41))
                            self.assertEqual(pygame.image.tobytes(real, "RGBA"), pygame.image.tobytes(esperado, "RGBA"))

    def test_el_grupo_mantiene_sus_sprites_fuera_de_la_playa(self):
        partida = Partida(5)
        for dia in (1, 3):
            partida.dia = dia
            chicas = Mundo(partida, 5).grupos["chica"]["miembros"]
            for chica in chicas:
                self.assertIn(packs.variante_extra(chica), packs.MUJERES)

    def test_los_musculosos_dibujan_sus_variantes_en_los_tres_mapas(self):
        partida = Partida(5)
        hoja = pygame.image.load(str(packs.MUSCULOSOS))
        self.assertEqual(hoja.get_size(), (256, 432))
        casos = ((1, (0, 1), 1, 1), (2, (1, 0), 0, 6), (3, (0, -1), 2, 0))
        with patch.object(config, "ARTE", "packs"), patch("pygame.time.get_ticks") as reloj:
            for dia, mira, fila, col in casos:
                partida.dia = dia
                grupo = Mundo(partida, 5).grupos["musculoso"]["miembros"]
                self.assertEqual([b.x - a.x for a, b in zip(grupo, grupo[1:])], [22, 22])
                for k, personaje in enumerate(grupo):
                    with self.subTest(dia=dia, variante=k):
                        personaje.x, personaje.y = 16, 41
                        personaje.mira = mira
                        personaje.moviendo = col >= 4
                        personaje.paso = 2.0
                        reloj.return_value = 250 * ((col - packs.fase_de(personaje.id)) % 4)
                        cuadro = hoja.subsurface((col * 32, (k * 3 + fila) * 48, 32, 48))
                        if mira == (1, 0):
                            cuadro = pygame.transform.flip(cuadro, True, False)
                        esperado = pygame.Surface((32, 48), pygame.SRCALPHA)
                        esperado.blit(cuadro, (0, 0))
                        real = pygame.Surface((32, 48), pygame.SRCALPHA)
                        dibujar_entidad(real, personaje, 0)
                        silueta = real.get_bounding_rect(128)
                        self.assertIn(silueta.height, (31, 32, 33, 34))   # dibujo a mano: ±1 px
                        self.assertEqual(silueta.bottom, 41)
                        self.assertEqual(pygame.image.tobytes(real, "RGBA"), pygame.image.tobytes(esperado, "RGBA"))

    def test_jugar_de_nuevo_desde_el_final(self):
        app = App(semilla=6, sonido=False)
        app.nueva_partida()
        app.partida.estado = "derrota_rating"
        app.cambiar(Final(app))
        for _ in range(60):
            app.paso([], bot.DT)
        app.paso([bot.ev_clic((320, 200))], bot.DT)
        for _ in range(80):
            app.paso([], bot.DT)
        with patch.object(app.son, "musica_on") as musica:
            app.paso([bot.ev_clic(Final.OTRA.center)], bot.DT)
            musica.assert_called_once_with(0.3, "inicio_dia")
        self.assertIsInstance(app.escena, InicioDia)
        self.assertEqual(app.partida.dia, 1)

    def test_pistas_de_los_finales(self):
        for estado, previa, cierre in (("victoria", "10_", "11_"), ("derrota_rating", "12_", "13_"),
                                      ("derrota_denuncias", "14_", "15_")):
            with self.subTest(estado=estado):
                app = App(semilla=6, sonido=False)
                app.nueva_partida()
                app.partida.estado = estado
                with patch.object(app.son, "musica_final") as musica:
                    app.cambiar(Final(app))
                    self.assertTrue(musica.call_args.args[0].startswith(previa))
                    self.assertFalse(musica.call_args.kwargs["bucle"])
                    app.escena.t = 1.6
                    app.paso([bot.ev_clic((320, 200))], bot.DT)
                    self.assertEqual(musica.call_count, 2)
                    self.assertTrue(musica.call_args.args[0].startswith(cierre))
                    self.assertTrue(musica.call_args.kwargs["bucle"])

    def test_video_de_carceleta_sin_musica_de_fondo(self):
        from ampay.video import FPS_CARCELETA
        app = App(semilla=6, sonido=False)
        app.nueva_partida()
        app.partida.estado = "derrota_denuncias"
        final = Final(app)
        video = final.video
        self.assertIsNotNone(video)
        final.t = 1.6
        final.evento(bot.ev_clic((320, 200)))
        eventos = []
        with patch.object(app.son, "pausar_musica", side_effect=lambda: eventos.append("pausa")), \
             patch.object(app.son, "reanudar_musica", side_effect=lambda: eventos.append("reanudar")), \
             patch("pygame.time.get_ticks") as reloj, patch.object(video, "audio", create=True) as audio:
            audio.play.side_effect = lambda: eventos.append("video")
            audio.stop.side_effect = lambda: eventos.append("fin")
            final.actualizar(final.INICIO_VIDEO - 0.01)
            self.assertEqual(eventos, [])
            for i in range(len(video.fotogramas)):
                reloj.return_value = 1000 + (i * 1000 + FPS_CARCELETA - 1) // FPS_CARCELETA
                if i == 1:
                    app.son.fijar_volumen(0)
                if i == 2:
                    app.son.fijar_volumen(0.65)
                final.actualizar(1 / FPS_CARCELETA)
                self.assertEqual(video.indice, i)
                self.assertEqual(eventos, ["pausa", "video"])
                audio.set_volume.assert_called_with(app.son.volumen)
            reloj.return_value += 100
            final.actualizar(0.1)
            self.assertIsNone(final.video)
            self.assertEqual(eventos, ["pausa", "video", "fin", "reanudar"])

    def test_los_tres_finales(self):
        """Contratado (discoteca), sin chamba (imagen en 3) y carceleta (carta del canal)."""
        from ampay import escenas
        dibujos = {"victoria": "final_contratado", "derrota_rating": "final_sin_chamba",
                   "derrota_denuncias": "final_carceleta"}
        for estado, funcion in dibujos.items():
            app = App(semilla=6, sonido=False)
            app.nueva_partida()
            app.partida.estado = estado
            app.cambiar(Final(app))
            for _ in range(60):
                app.paso([], bot.DT)
            llamado = []
            original = getattr(escenas, funcion)
            setattr(escenas, funcion, lambda *a, _o=original: (llamado.append(1), _o(*a)))
            try:
                app.paso([bot.ev_clic((320, 200))], bot.DT)
                for _ in range(120):
                    app.paso([], bot.DT)
            finally:
                setattr(escenas, funcion, original)
            self.assertEqual(app.escena.fase, 1, estado)
            self.assertTrue(llamado, estado)

    def test_salir_desde_el_final(self):
        app = App(semilla=7, sonido=False)
        app.nueva_partida()
        app.partida.estado = "victoria"
        app.cambiar(Final(app))
        for _ in range(60):
            app.paso([], bot.DT)
        app.paso([bot.ev_clic((320, 200))], bot.DT)
        for _ in range(80):
            app.paso([], bot.DT)
        self.assertFalse(app.paso([bot.ev_clic(Final.SALIR.center)], bot.DT))

    def test_pies_del_final_sin_chamba_no_tapan_el_resumen(self):
        from ampay import escenas

        app = App(semilla=6, sonido=False)
        app.nueva_partida()
        app.partida.estado = "derrota_rating"
        final = Final(app)
        final.fase, final.t = 1, 3.0
        with patch.object(escenas, "texto", wraps=escenas.texto) as dibujar_texto:
            final.dibujar(app.pantalla)

        textos = [llamada.args for llamada in dibujar_texto.call_args_list if llamada.args[0] is app.pantalla]
        _, *pies, resumen, _, _ = textos
        self.assertEqual(len(pies), 3)
        self.assertIn("famosos perjudicados", resumen[2])
        y_resumen = resumen[3][1]
        for _, fuente, mensaje, (_, y), _ in pies:
            self.assertLessEqual(y + fuente.size(mensaje)[1], y_resumen - 1, mensaje)


if __name__ == "__main__":
    unittest.main()
