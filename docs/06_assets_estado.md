# Estado de los assets: código, packs descargados y Aseprite

Esta lista lleva el avance del arte del juego. Hay tres orígenes posibles para cada asset:

- **Código:** lo dibuja Python en `sprites.py` y `decorados.py`. Se ve completo con `python main.py --codigo`.
- **Pack descargado:** sale de `juego/assets/packs/` y se usa tal como vino, sin recolorear ni editar. Es el arte que
  sale por defecto.
- **Aseprite:** es nuestra versión retocada a partir del pack o hecha desde cero. Esta columna todavía está vacía y
  se va llenando a medida que se hace.

Cada pack, con su licencia, está en `juego/assets/packs/CREDITOS.md`. Lo que trae cada uno y lo que le falta está en
`05_packs_inventario.md`. La lista completa, con notas de cada asset, está en `04_lista_assets.md`.

**Marcas:** ✔ = hecho. «Usa hoy» indica qué versión se ve al jugar con el arte por defecto.

## Resumen

| Grupo | Assets | Código | Pack | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Personajes de la calle | 39 | 39 | 32 (Szadi) | 0 | Pack, salvo Firulais |
| Carritos y vehículos | 7 | 7 | 0 | 0 | Código |
| Fondos de los mapas | 6 | 6 | 3 en parte (Kenney) | 0 | Pack + decorados por código |
| Efectos en la calle | 6 | 6 | 0 | 0 | Código |
| Magoly | 2 | 2 | 0 | 0 | Código (falta la prueba de Jorly en `assets/magoly/`) |
| Interfaz | 23 | 23 | 0 | 0 | Código |
| Finales | 9 | 9 | 0 | 0 | Código, más el video de Jorly en la carceleta |
| **Imágenes** | **92** | **92** | **35** | **0** | |
| Sonido | 9 | 8 | 0 | 0 | Sintetizado por código, más el audio del zip de Jorly |
| Fuentes | 3 | | | | Las del sistema (Impact, Arial Bold, Consolas Bold) |

## 1. Personajes de la calle (39 hojas)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy | Qué falta para la versión final |
|---|---|---|---|---|---|---|
| Famosos | 17 | ✔ | ✔ Szadi (una variante por famoso, ver tabla abajo) | | Pack | Su rasgo propio (cachos con luces, lentes, lámpara, casco, banda, micro…) y ropa moderna. Hoy se distinguen solo por el color y el nombre. |
| Rivales (Peluchón y Yiyí) | 2 | ✔ | ✔ Szadi | | Pack | Cámara al hombro (Peluchón) y micro (Yiyí). |
| Extras | 6 | ✔ | ✔ Szadi (toman las variantes libres del día) | | Pack | Ropa de calle en lugar de túnicas. |
| Chicas | 6 | ✔ | ✔ Szadi (3 de calle; en la playa usan las mismas) | | Pack | Las 3 en bikini. |
| Musculosos | 6 | ✔ | ✔ Szadi (3 de calle; en la playa usan los mismos) | | Pack | Brazos grandes, bividí, short y el cuadro de «sacar músculo». |
| Vendedor de carrito | 1 | ✔ | ✔ Szadi (Male3 v2, señor calvo de bigote) | | Pack | Pose de empujar. |
| Firulais | 1 | ✔ | — | | Código | No viene en ningún pack. |

**Sprites de Szadi asignados** (hoja, versión de color 0–3), definidos en `PREFERIDO` de `juego/ampay/packs.py`:

| Hombres | Variante | Mujeres | Variante |
|---|---|---|---|
| Paulin Warrior | Male4 v0 | Brenda Brillo | Female1 v2 |
| Cristian Domingo | Male2 v3 | Yamila Fuego | Female2 v0 |
| La Morsita | Male2 v0 | La Pancera | Female2 v2 |
| Gato Habana | Male1 v1 | La Blanca de Chucuchito | Female1 v3 |
| Cuerwen el Cachudo | Male3 v0 | Carlota | Female1 v0 |
| La Focacha Farfulla | Male4 v1 | Cheila Riojas | Female1 v1 |
| Cristian Caverna | Male4 v2 | Pamela Lopera | Female2 v1 |
| Mario Heart | Male1 v3 | La Señito Valcalcetín | Female2 v3 |
| Peluchón | Male2 v2 | Susy Diez | Female2 v0 |
| | | Yiyí | Female1 v2 |

Szadi trae solo 8 variantes de mujer para 10 personajes femeninos. Si dos que comparten variante salen el mismo día, el
juego le da otra libre a la segunda. Las chicas y los extras usan las variantes que sobran, así que alguna puede
parecerse a una famosa. Esto se arregla cuando cada famoso tenga su rasgo dibujado en Aseprite.

## 2. Carritos y vehículos (7)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy | Nota |
|---|---|---|---|---|---|---|
| Carritos (emoliente, anticuchos, helados, salchipapas) | 4 | ✔ | — | | Código | El RPG Urban no trae carritos. Los del Roguelike Modern City (con sombrilla) sirven de modelo, pero se ven desde arriba. |
| Combi con cobrador | 1 | ✔ | — | | Código | El taxi y la van de Kenney miden 32 px y se ven de frente; la combi cruza de lado y mide 66 px. |
| Cuatrimoto | 1 | ✔ | — | | Código | |
| Combi navideña | 1 | ✔ | — | | Código | |

## 3. Fondos de los mapas (6)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Barrio (tarde) | 1 | ✔ | ✔ en parte | | Pack + decorados por código |
| Playa (tarde) | 1 | ✔ | ✔ en parte | | Pack + decorados por código |
| Nochebuena (tarde) | 1 | ✔ | ✔ en parte | | Pack + decorados por código |
| Capa de noche (×3) | 3 | ✔ | — | | Código: oscurece la imagen y enciende las ventanas de Kenney (posiciones en `packs.ventanas()`) |

Qué sale del pack y qué sigue por código en cada mapa:

| Mapa | Piezas de Kenney (RPG Urban) | Sigue por código (`decorados.py` y `dibujar_luces`) |
|---|---|---|
| Barrio | Techos, fachadas de ladrillo, ventanas, puerta del hotel, vitrina y toldo de la disco, veredas, pista con línea y cruce peatonal, cancha con reja, plaza de pasto, pileta, árboles, bancas y cajas de la cevichería | Letreros, torres de luz del estadio, quiosco de diarios, pantalla gigante, toldo rojo y platos de la cevichería |
| Playa | Fachadas del club, la Sunset y el condominio, veredas, árboles (no hay palmeras), mar con borde | **Arena:** el pack no trae; se usan sus losetas beige, que parecen piso. También las olas, canillita, sombrillas, toallas, pantalla gigante y letreros |
| Nochebuena | Fachadas del hostal y el chifa, galería con vitrinas, veredas, pista y plaza de piedra | Quiosco navideño, árbol de Navidad, feria de panetones, guirnaldas, pantalla y letreros |

Solo hay 2 colores de ladrillo (rojo y naranja). Por eso los locales se parecen entre mapas.

## 4. Efectos en la calle (6)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Nubecita del tigre | 1 | ✔ | — | | Código (subida para que quede sobre la cabeza más alta de Szadi) |
| Partículas (confeti, estrella, corazón) | 3 | ✔ | — | | Código |
| Visor de la cámara | 1 | ✔ | — | | Código |
| Burbuja de diálogo | 1 | ✔ | — | | Código |

## 5. Magoly (2)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Retrato normal y hablando | 2 | ✔ | — | | Código. El juego carga `assets/magoly/normal.png` y `hablando.png` si existen; hoy esa carpeta solo tiene el README |

## 6. Interfaz (23)

Se queda dibujada por código (decisión del 2026-12-10): el fondo rayado y la interfaz actual funcionan bien, y si se
rehacen muchas veces pierden calidad. Si se pule, se hace en Aseprite o en el mismo código, sin IA ni packs.

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Logo AMPAY TV | 1 | ✔ | — | | Código |
| Fondo rayado chicha (rosa, morado, amarillo) | 3 | ✔ | — | | Código |
| Cabeceras de diarios | 3 | ✔ | — | | Código |
| Celular de WhatsApp | 1 | ✔ | — | | Código |
| Set de TV (marco, sello, cintillo) | 3 | ✔ | — | | Código |
| HUD de la calle | 7 | ✔ | — | | Código |
| Botones | 3 | ✔ | — | | Código |
| Paneles | 2 | ✔ | — | | Código |

## 7. Finales (9)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Contratado (fondo + urraco caminando) | 2 | ✔ | — | | Código |
| Sin chamba (3 paneles + tele del Tambito) | 4 | ✔ | — | | Código (la tele usa el video de Jorly) |
| Carceleta (celda, carta, animación) | 3 | ✔ | — | | Código + video de Jorly (`assets/carceleta.zip`) |

El urraco de los finales sigue por código (gorra, chaleco con la urraca y cámara). Si se pasa a Szadi, conviene una
hoja propia hecha en Aseprite.

## 8. Sonido (9) y 9. Fuentes (3)

| Asset | Cant. | Código | Descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Efectos | 7 | ✔ (sintetizados en `sonido.py`) | — | (no aplica) | Código |
| Música de fondo | 1 | ✔ | — | (no aplica) | Código |
| Audio de la carceleta | 1 | — | Zip de Jorly | (no aplica) | Zip de Jorly |
| Fuentes | 3 | — | Las del sistema | (no aplica) | `C:/Windows/Fonts` (pendiente: fuentes libres en `assets/fuentes/`) |

## Cómo se cambia un asset por su versión de Aseprite

1. Exportar el PNG con el mismo tamaño de cuadro: 32×48 para los personajes y 16×16 por pieza para los mapas.
2. Guardarlo en `juego/assets/aseprite/` con la misma ruta que el original (por ejemplo,
   `assets/aseprite/szadi_npc/Male3.png`). El juego lo usa en lugar del pack si existe (`packs._ruta()`).
3. Marcar ✔ en la columna «Aseprite» de esta lista y cambiar «Usa hoy».
