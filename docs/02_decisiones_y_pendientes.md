# 02 · Decisiones y pendientes

## Decisiones

| Fecha | Decisión |
|---|---|
| 2026-12-02 | Ampay TV es un proyecto aparte dentro de `PC5/AmpayTV/`, en paralelo al del cruzado. |
| 2026-12-02 | Una sola pantalla con vista 3/4 desde arriba; el jugador solo mueve el visor (no camina). La variedad viene de que el mundo cambia tras cada emisión, no de mapas nuevos. |
| 2026-12-02 | Rumor = verdad cuando lo repiten 3 medios: programa, diario chicha y calle. Al completarse, la pareja se junta de verdad, sus ex quedan solteros y el riesgo de ese chisme se perdona. |
| 2026-12-02 | Previa del mapa dibujada por código (`herramientas/previa_mapa.py`), sin IA; el arte final lo dibuja el equipo en Aseprite. |
| 2026-12-02 | **Prototipo jugable** en `juego/` (PyGame + numpy), todo dibujado y sonorizado por código mientras no haya arte. |
| 2026-12-02 | Ampayómetro **multiplicativo** (cercanía^0.7 × miradas × lugar × encuadre × escándalo): para un 100 hace falta todo a la vez. Infidelidad ×1.6, romance ×1.25, pareja oficial ×0.4. |
| 2026-12-02 | Evidencia **sólida** solo si la pareja está en una cita real (aparecen corazoncitos). Riesgo por titular: suave 0/15, picante 0/40, bomba 25/75 (sólida/floja); 100 de riesgo = 1 denuncia. |
| 2026-12-02 | Cada día: cita secreta real (Gato Habana + Yamila Fuego, de noche, hotel o cevichería), una salida de pareja oficial y hasta 4 coincidencias entre famosos al azar. |
| 2026-12-02 | Consecuencias de salir en la tele: 1.ª vez guardaespaldas, 2.ª vez disfraz (solo se reconoce con zoom máximo). |
| 2026-12-02 | Personajes criollos: la Beba Sideral (revela la cita secreta), la combi, el emolientero, Doña Cucha la chismosa y Firulais. |
| 2026-12-02 | Balance con el bot (`herramientas/bot.py balance`): con meta 25, un bot mediocre gana ~40–60 % de las partidas. |
| 2026-12-02 | Temas del curso como mecánicas (ver tabla en el README): foto repetida por similitud de histogramas (≥85 % → ×0.5), JPEG de WhatsApp que se degrada con los reenvíos, corrillos por componentes conectados (3+ chismosos cuentan +2) y retoque por ecualización (×1.15 de noche). |
| 2026-12-02 | Con los corrillos la calle pide **8** contagiados (antes 6). Balance con el bot: 2–6 victorias de 8 según habilidad y tono; se mantiene parejo. |
| 2026-12-07 | **3 días = 3 mapas** muy distintos (barrio, playa, Nochebuena en el centro) con la misma plantilla de lugares; meta bajada a **13** (balance con el bot: 40–70 % de victorias). |
| 2026-12-07 | Elenco completo: 17 famosos y 6 especiales (incluye Carlota, Cheila Riojas y Cristian Caverna, pedidos por el equipo). En cada mapa salen solo 6 famosos al azar (siempre Gato + Yamila) y 2–3 especiales; en la portada desfilan todos. |
| 2026-12-07 | Carritos ambulantes (emoliente en los 3 mapas, más anticuchos, helados o salchipapas): máximo 2 por mapa y 12 vecinos (antes 16) para no saturar. |
| 2026-12-07 | Botón de parlante en todas las pantallas (además de la tecla M); `--mudo` empieza silenciado. |
| 2026-12-07 | **Historia**: eres un aspirante a urraco a prueba 3 días. Tres finales: contratado (de espaldas con el chaleco del canal rumbo al Congreso, «continuará»), sin chamba (imagen en 3: sale del canal, vende periódicos, mira a Magoly desde El Tambito) y carceleta (carta del canal: lo felicitan pero no lo contratan). Se quitó el giro del «urraco ampayado». |

## Pendientes

- [ ] **Multijugador (más adelante, no desarrollar todavía):** 2 aspirantes a urraco compiten y solo uno consigue la chamba. Primero se termina la versión de un jugador.

- [ ] Que el equipo lo juegue y diga si la meta de 25 es justa para alguien que lo juega por primera vez.
- [ ] Arte dibujado por el equipo en Aseprite: fondo del barrio en 3/4 y hojas de personajes; reemplazar `sprites.py`.
- [ ] Paleta chicha propia (la gótica del cruzado no sirve).
- [ ] Nombre definitivo del programa y de los diarios (hoy: Ampay TV, Ujú!, Tromba, El Populacho).
- [ ] Decidir si se queda este proyecto o el del cruzado para la presentación del 11/12.
