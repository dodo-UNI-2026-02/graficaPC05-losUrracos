"""Tests de la simulación del barrio (ampay/mundo.py)."""
import unittest

from ampay import config
from ampay.mundo import Mundo, X_MIN, X_MAX, Y_MIN, Y_MAX, UnionFind, componentes_conectados
from ampay.partida import Partida, clave
from ampay.foto import Foto
from ampay.datos import FAMOSOS

DT = 1 / 30


def simular(mundo, visor=None, hasta=None):
    eventos = []
    while not mundo.terminado and (hasta is None or mundo.tiempo < hasta):
        mundo.actualizar(DT, visor)
        eventos += mundo.eventos
        mundo.eventos.clear()
    return eventos


class TestComponentesConectados(unittest.TestCase):
    """Sem04: union-find para agrupar a los chismosos que están cerca (corrillos)."""

    def test_union_find(self):
        uf = UnionFind(5)
        self.assertTrue(uf.unir(0, 1))
        self.assertTrue(uf.unir(1, 2))
        self.assertFalse(uf.unir(0, 2))                          # ya estaban en el mismo grupo
        self.assertEqual(uf.raiz(0), uf.raiz(2))
        self.assertNotEqual(uf.raiz(0), uf.raiz(3))

    def test_grupos_por_cercania_transitiva(self):
        from types import SimpleNamespace as P
        # a-b-c en cadena (cada uno a 20 px del siguiente) y d lejos
        nodos = [P(x=0, y=0), P(x=20, y=0), P(x=40, y=0), P(x=300, y=0)]
        grupos, enlaces = componentes_conectados(nodos, 26)
        tamanos = sorted(len(g) for g in grupos)
        self.assertEqual(tamanos, [1, 3])                       # a y c no se tocan, pero están conectados por b
        self.assertEqual(len(enlaces), 2)


class TestMundo(unittest.TestCase):
    def test_un_dia_completo_sin_errores_y_dentro_de_la_pantalla(self):
        for semilla in range(3):
            m = Mundo(Partida(semilla), semilla)
            while not m.terminado:
                m.actualizar(DT)
                for p in m.famosos.values():
                    if p.visible:
                        self.assertTrue(X_MIN - 1 <= p.x <= X_MAX + 1 and Y_MIN - 1 <= p.y <= Y_MAX + 1, (p.id, p.x, p.y))

    def test_la_cita_secreta_ocurre_y_se_marca_como_real(self):
        m = Mundo(Partida(2), 2)
        juntos = False
        while not m.terminado:
            m.actualizar(DT)
            g, y = m.famosos["gato"], m.famosos["yamila"]
            if g.cita_con == "yamila" and y.cita_con == "gato":
                juntos = True
                self.assertLess(abs(g.x - y.x), 20)
        self.assertTrue(juntos)

    def test_en_cita_siempre_estan_juntos(self):
        """Invariante: si alguien está 'en cita' con otro, el otro también y están a menos de 20 px."""
        for semilla in range(8):
            p = Partida(semilla)
            for _ in range(2):
                m = Mundo(p, semilla)
                while not m.terminado:
                    m.actualizar(DT)
                    for f in m.famosos.values():
                        if f.cita_con:
                            otro = m.famosos[f.cita_con]
                            self.assertEqual(otro.cita_con, f.id, (semilla, f.id))
                            self.assertLess(abs(f.x - otro.x) + abs(f.y - otro.y), 20, (semilla, f.id))
                p.nuevo_dia()

    def test_hay_eventos_de_combi_beba_y_corazones(self):
        eventos = simular(Mundo(Partida(4), 4))
        tipos = {e[0] for e in eventos}
        self.assertIn("combi", tipos)
        self.assertIn("beba", tipos)
        self.assertIn("corazon", tipos)

    def test_la_beba_revela_el_lugar_de_la_cita_secreta(self):
        m = Mundo(Partida(1), 1)
        texto = m.revelar_prediccion()
        secreta = next(c for c in m.citas if c.secreta)
        self.assertEqual(m.prediccion[0], secreta.lugar)
        self.assertTrue(texto)
        self.assertIsNone(m.revelar_prediccion())                # solo habla una vez por día

    def test_guardaespaldas_bloquea_si_apuntas_mucho(self):
        p = Partida(0)
        fid = next(f for f in p.elenco if f not in ("gato", "yamila") and not FAMOSOS[f].solo_noche)
        p.ampayados[fid] = 1
        m = Mundo(p, 0)
        bloqueo = False
        for _ in range(int(20 / DT)):
            f = m.famosos[fid]
            visor = (f.x - 50, f.y - 46, 100, 68)
            m.actualizar(DT, visor)
            if any(e[0] == "sin_fotos" for e in m.eventos):
                bloqueo = True
                break
            m.eventos.clear()
        self.assertTrue(bloqueo)

    def test_famoso_ampayado_dos_veces_sale_disfrazado(self):
        p = Partida(0)
        p.ampayados["gato"] = 2
        m = Mundo(p, 0)
        self.assertTrue(m.famosos["gato"].disfrazado)
        otro = next(f for f in p.elenco if f != "gato")
        self.assertFalse(m.famosos[otro].disfrazado)

    def test_el_chisme_se_propaga_por_la_calle_hasta_volverse_verdad(self):
        p = Partida(3)
        p.emitir(Foto(tipo="pareja", pareja=("paulin", "yamila"), jugosidad=80, evidencia="floja",
                      lugar="hotel", escandalo="infidelidad"), "picante")
        p.nuevo_dia()
        m = Mundo(p, 3)
        eventos = simular(m)
        r = p.rumores[clave("paulin", "yamila")]
        self.assertGreaterEqual(r.efectivos, config.CONTAGIADOS_PARA_CALLE)
        self.assertTrue(r.completo)
        self.assertTrue(any(e[0] == "verdad" for e in eventos))
        self.assertTrue(p.relaciones.son_pareja("paulin", "yamila"))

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

    def test_focacha_solo_sale_de_noche(self):
        p = Partida(0)
        p.elencos[1] = sorted(["focacha", "gato", "yamila", "paulin", "brenda", "susy"])
        m = Mundo(p, 0)
        while m.hora < config.INICIO_NOCHE - 0.12:
            m.actualizar(DT)
            self.assertFalse(m.famosos["focacha"].visible)
        while not m.terminado and not m.famosos["focacha"].visible:
            m.actualizar(DT)
        self.assertTrue(m.famosos["focacha"].visible)

    def test_especiales(self):
        """Laura Bozo espanta citas falsas (nunca la secreta), la Chabeca junta gente y el rival roba exclusivas."""
        vistos = set()
        for semilla in range(12):
            p = Partida(semilla)
            p.especiales[1] = ["bozo", "chabeca", "rivales"]
            m = Mundo(p, semilla)
            secreta_juntos = False
            while not m.terminado:
                m.actualizar(DT)
                for ev in m.eventos:
                    vistos.add(ev[0])
                m.eventos.clear()
                g, y = m.famosos["gato"], m.famosos["yamila"]
                secreta_juntos |= g.cita_con == "yamila"
            self.assertTrue(secreta_juntos, semilla)
        self.assertTrue({"bozo", "concurso", "robo"} <= vistos, vistos)

    def test_el_tigre_aparece_con_el_corrillo(self):
        m = Mundo(Partida(0), 0)
        m.cameo_tigre(300, 200)
        while not m.terminado and m.tigre.estado != "fin":
            m.actualizar(DT)
            if any(e[0] == "tigre" for e in m.eventos):
                break
            m.eventos.clear()
        self.assertEqual(m.tigre.estado, "hablando")

    def test_misma_semilla_mismo_dia(self):
        def huella(semilla):
            m = Mundo(Partida(semilla), semilla)
            simular(m, hasta=10)
            return [(round(f.x, 2), round(f.y, 2)) for f in m.famosos.values()]
        self.assertEqual(huella(9), huella(9))


if __name__ == "__main__":
    unittest.main()
