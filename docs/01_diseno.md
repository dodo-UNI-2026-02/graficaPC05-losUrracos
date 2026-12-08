# 01 · Diseño de Ampay TV

> **Estado (2026-12-02):** ya hay un prototipo jugable en `juego/` que implementa casi todo este documento. Los
> números finales (46 s por día, meta de 25 puntos, riesgos por titular) y los personajes criollos agregados
> (combi, carritos, Doña Cucha, Firulais) están en el README y en `02_decisiones_y_pendientes.md`.

## Idea en una línea

Eres el urraco de *Ampay TV con Magoly*: tomas fotos en un barrio de Lima, las fotos salen en la tele y en los diarios
chicha, y lo que muestras se vuelve verdad. Ganas rating inventando romances, pero cada ampay "armado" te acerca a una
demanda.

## Pantalla única (vista 3/4 desde arriba)

Todo el juego ocurre en **una sola pantalla** (640×360 internos, escalada a 1280×720 o 1920×1080). No hay personaje
que caminar: el jugador mueve el **visor de la cámara** con el mouse y dispara con clic.

- Vista elevada en ángulo (piso visto desde arriba, personas de frente): así se ve quién es cada uno y **hacia dónde
  mira**, que el Ampayómetro necesita.
- Sprites de personas de 24–32 px.

```
┌──────────────────────────────────────────────┐
│ [HOTEL]          [DISCOTECA]      [ESTADIO]  │
│ ─ ─ ─ ─ ─ ─ ─ ─ calle / vereda ─ ─ ─ ─ ─ ─ ─ │
│   🚶    🚶          🚶       🚶     🚶        │
│ [QUIOSCO UJÚ]   [PLAZA con TV]   [RESTAURANT]│
└──────────────────────────────────────────────┘
          📺 franja inferior: el programa / rating
```

| Lugar | Función |
|---|---|
| Hotel, discoteca | Fotos con mucho valor (sobre todo de noche) |
| Estadio | Los futbolistas aparecen aquí de día |
| Restaurante | Citas "inocentes": poco valor, sin riesgo |
| Quiosco | Cada día muestra la portada con tu foto (2.ª repetición del rumor) |
| Plaza con TV | Los NPC ven el programa y propagan el chisme (3.ª repetición) |

## Ciclo de un día (≈55 s)

1. **Calle (≈40 s):** los famosos y la gente se mueven entre los lugares. Tomas hasta 3 fotos (rollo limitado).
2. **Al aire (≈10 s):** eliges la mejor foto; sale en el programa con sello de **¡AMPAY!**, titular en el zócalo,
   rating y reacción del público.
3. **Consecuencias:** el mundo cambia según la noticia (ver abajo) y empieza el día siguiente.

3 días ≈ 3–4 min en total (máximo del enunciado: 5 min), **un mapa distinto por día** (barrio, playa y Nochebuena en
el centro; ver el README). Día y noche se alternan con un filtro de color sobre la misma escena.

## Ampayómetro (puntaje de una foto)

Al disparar se revisa qué personajes quedan dentro del rectángulo del visor:

| Factor | Sube | Baja |
|---|---|---|
| Quiénes salen | Dos famosos que "no deberían" estar juntos | Uno solo o gente cualquiera |
| Distancia entre ellos | Muy cerca | Lejos |
| Miradas | Uno frente al otro (producto punto de las direcciones) | Lados opuestos |
| Lugar | Puerta del hotel o la discoteca, de noche | Bodega a mediodía |
| Encuadre | Ambos completos y centrados | Cortados o diminutos |

## Riesgo vs. rating

- **Ampay real:** esperas a que de verdad entren juntos al hotel. Mucho rating, sin riesgo, exige paciencia.
- **Ampay armado:** una coincidencia de dos segundos vendida como romance. Rating rápido pero llena la **barra de
  denuncias** (cartas notariales).

## Victoria y derrota

- **Victoria:** llegar a la meta de rating al final del día 5.
- **Derrota:** 2 denuncias (te botan del programa) o rating por debajo del mínimo (cancelan el segmento).
  _Por decidir si quedan las dos._

## El mundo reacciona (escalada)

Después de cada emisión, según la noticia:

- El famoso ampayado sale disfrazado (gorra y lentes) y es más difícil de reconocer.
- Aparece un guardaespaldas que te tapa o te espanta.
- Una turba de curiosos sigue al famoso y bloquea las fotos.
- Si el chisme completa las 3 repeticiones, se vuelve verdad: la pareja se separa, hay fans peleando, etc.

## Personajes (parodias, nombres cambiados)

| Parodia | Inspirado en | Zona habitual |
|---|---|---|
| Paulin Warrior | Futbolista | Estadio, discoteca |
| Jeferson Leján "La Morsita" | Futbolista | Estadio, discoteca |
| Cristian Domingo | Cantante de cumbia | Discoteca, restaurante |
| Gato Habana | Exfutbolista | Restaurante, hotel |
| Bailarinas, conductoras y modelos inventadas | — | Discoteca, hotel, restaurante |

Reglas de tono: caricatura, nada explícito (el ampay es "verlos juntos"), mezclar parodias con famosos inventados y no
usar logos reales (ni del programa real ni de los diarios).

## Diarios chicha del quiosco

*Ujú*, *Tromba*, *El Populacho*. Portada generada con plantillas: "¡PAULIN EN ATRACA!", "¡LE SACÓ LA VUELTA!".

## Final con giro (por decidir)

- El último ampay es de ti mismo: alguien te fotografió y "te volviste noticia".
- La ciudad termina creyendo todo lo inventado, aunque nada era cierto.

## Plan técnico

- **PyGame** (pygame-ce ya instalado).
- **La foto:** `screen.subsurface(rect).copy()` + filtros del curso con `surfarray`/numpy (grano, desenfoque,
  viñeta, look VHS para la tele, diario a color con pocas tintas, trama de imprenta y papel crema).
- **Puntaje:** distancias, producto punto de las miradas y la zona que contiene el encuadre.
- **NPC:** máquinas de estados con rutas entre puntos de interés y horarios de día/noche.
- **Línea gráfica:** estética chicha (fluorescentes, tipografía de cartel), interfaz de tele de señal abierta
  ("EN VIVO", zócalos, sello de AMPAY) y portadas de diario chicha.
