# Mecánicas de la versión simple (rama `simple`, 2026-12-08)

Inventario de lo que hace el juego en esta rama, para seguir puliendo. La columna **Decisión** es para anotar
*queda*, *pulir* (con qué) o *eliminar*. Los números salen de `juego/ampay/config.py`. La lista de la versión
completa (33 mecánicas) queda en la rama `main`.

## 1. Estructura

| # | Mecánica | Cómo funciona | Decisión |
|---|---|---|---|
| 1 | 3 días, 3 mapas | Barrio, playa y Nochebuena en el centro; ≈46 s de calle por día, de tarde a noche. | |
| 2 | Meta y finales | 40 de rating al final del día 3. Finales: contratado, sin chamba y carceleta. | |
| 3 | Tutorial de Magoly | 5 páginas, botón SALTAR. | |
| 4 | Pantalla previa al día | Elenco del día, portada del diario, celular de WhatsApp y el tigre de ayer. | |

## 2. Cámara y fotos

| # | Mecánica | Cómo funciona | Decisión |
|---|---|---|---|
| 5 | Cámara con el mouse | Clic dispara; rueda o clic derecho: 3 niveles de zoom. | |
| 6 | 3 fotos por día | Botón «¡AL CANAL!» para terminar el día (parpadea con el rollo lleno). | |
| 7 | Ampayómetro | % = valor del chisme × cercanía × encuadre. Valores: chicas o musculosos 1.0, carrito 0.95, perro 0.95, pareja 0.9, solito 0.3. | |
| 8 | Chisme según lo que tiene al lado | Otro famoso, un carrito, Firulais, el grupito de chicas (si es famoso) o el de musculosos (si es famosa). | |
| 9 | Obstáculos | La combi, la cuatrimoto o la combi navideña arruinan la foto. | |

## 3. La calle

| # | Mecánica | Cómo funciona | Decisión |
|---|---|---|---|
| 10 | Famosos | 6 al azar por día. Pasean, se cruzan (4 encuentros por día), se compran algo en los carritos y se acercan al grupito que les gusta. Sin habilidades. | |
| 11 | Grupitos | 3 chicas (en bikini en la playa) y 3 musculosos (en short en la playa, en bividí en los otros mapas). Se mudan de sitio cada 14–20 s. | |
| 12 | Carritos ambulantes | Máximo 2 por mapa, pregonan y avanzan despacio. | |
| 13 | Firulais | Sigue a los famosos. | |
| 14 | Peluchón y Yiyí | Se pegan a un famoso y lo graban unos segundos: si le tomas foto a ese famoso, vale la mitad. | |

## 4. Sala de edición y emisión

| # | Mecánica | Cómo funciona | Decisión |
|---|---|---|---|
| 15 | Elegir foto | Una de las 3 del día. | |
| 16 | Tres titulares | LA VERDAD ×1 (riesgo 0), EXAGERADO ×1.6 (+30), INVENTADO ×2.3 (+70). Cada botón muestra el titular que saldría. | |
| 17 | Foto aburrida o sin foto | −2 de rating (inventar sobre nada suma la mitad del riesgo). | |
| 18 | Denuncias | Cada 100 de riesgo, una carta notarial; 2 = carceleta. Tres INVENTADOS seguidos = carceleta. | |

## 5. El tigre («Tres personas hacen un tigre»)

| # | Mecánica | Cómo funciona | Decisión |
|---|---|---|---|
| 19 | Consecuencia | Un titular EXAGERADO o INVENTADO le trae un problema al famoso (tabla `TIGRE` en `noticias.py`). | |
| 20 | Al día siguiente | La pantalla previa cuenta el problema; en la calle el famoso lleva una nubecita negra, su nombre sale en rojo, la gente le grita su chisme y él responde «¡Es mentira!». | |
| 21 | Final | Magoly cuenta a cuántos famosos perjudicaste. | |
| 22 | WhatsApp (JPEG/DCT) | La foto de ayer se reenvía: 2 veces si era la verdad, 6 si era exagerado y 10 si era inventado. Solo es visual. | |

## 6. Interfaz

| # | Mecánica | Cómo funciona | Decisión |
|---|---|---|---|
| 23 | Puro mouse | El teclado no hace nada. | |
| 24 | Parlante | Silencia el sonido en cualquier pantalla. | |
| 25 | Ayudas | Nombres sobre los famosos, burbujas y pistas del día 1. | |

## Lo que se quitó respecto a `main`

- Habilidades de los famosos (Cuerwen, Pancera, Blanca, Focacha, Caverna, Carlota, Cheila, Lopera, Señito, Susy).
- Especiales: Chola Chabeca, Tigre Garreca, Rulitos, Doña Cucha.
- Guardaespaldas y disfraz.
- Rumores TV + diario + calle con contagio, corrillos (union-find) y parejas que se juntan de verdad.
- Romance secreto, pareja oficial e infidelidad.
- Valor del lugar y de la noche, evidencia sólida/floja, retoque (ecualización) y foto repetida (histogramas).

## Balance (bot, 8 partidas por perfil, meta 45 al probar)

| Estrategia | Rating promedio | Resultado |
|---|---|---|
| Solo LA VERDAD | ≈27 | pierde |
| Solo EXAGERADO | ≈43 | gana con meta 40, pierde con 45 |
| Mezcla (INVENTADO hasta donde no cae la 2.ª denuncia) | ≈55 | gana |
| Solo INVENTADO | ≈63 | carceleta |

El bot saca fotos casi perfectas (~95 %); por eso la meta quedó en 40, para que una persona pueda ganar mezclando.
