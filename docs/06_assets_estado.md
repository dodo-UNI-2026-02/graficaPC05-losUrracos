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
| Personajes de la calle | 39 | 39 | 33 (Szadi + perro de Shepardskin) | 8 famosos, 3 chicas de playa y 3 musculosos | Pack y hojas propias |
| Carritos y vehículos | 7 | 7 | 5 (Pixel Vehicle de Kenney) | 6 (4 carretillas, combi y combi navideña) | Aseprite, salvo la cuatrimoto (pack) |
| Fondos de los mapas | 6 | 6 | 3 en parte (Kenney) | 0 | Pack + decorados por código |
| Efectos en la calle | 6 | 6 | 0 | 0 | Código |
| Magoly | 4 | 2 | 0 | 4 (base de Jorly en Piskel + lentes y bocas) | Aseprite |
| Interfaz | 37 | 37 | 0 | 25 piezas en GIMP (logo, 4 fondos, HUD, botón, 14 letreros) | GIMP + código (textos y barras) |
| Finales | 9 | 9 | 5 en parte (Kenney y prisión) | urraco con cámara y urraco contratado | Pack + Aseprite + código (discoteca, Tambito, carta, textos), más el video de Jorly |
| **Imágenes** | **94** | **92** | **46** | **19** | |
| Sonido | 10 | 10 | 9 | 0 | Sonidos y músicas CC0 descargados (Kenney, OpenGameArt, BigSoundBank), más el audio del zip de Jorly |
| Fuentes | 3 | | | | Las del sistema (Impact, Arial Bold, Consolas Bold) |

## 1. Personajes de la calle (39 hojas)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy | Qué falta para la versión final |
|---|---|---|---|---|---|---|
| Famosos | 17 | ✔ | ✔ Szadi (una variante por famoso, ver tabla abajo) | | Pack | Su rasgo propio (cachos con luces, lentes, lámpara, casco, banda, micro…) y ropa moderna. Hoy se distinguen solo por el color y el nombre. |
| Rivales (Peluchón y Yiyí) | 2 | ✔ | ✔ Szadi | | Pack | Cámara al hombro (Peluchón) y micro (Yiyí). |
| Extras | 6 | ✔ | ✔ Szadi (toman las variantes libres del día) | | Pack | Ropa de calle en lugar de túnicas. |
| Chicas | 6 | ✔ | ✔ Szadi (3 de calle) | ✔ Piskel (3 en bikini) | Szadi en el barrio y el centro, Piskel en la playa | |
| Musculosos | 6 | ✔ | ✔ Szadi (3 de respaldo) | ✔ Piskel (3 en short) | Piskel en los tres mapas | |
| Vendedor de carrito | 1 | ✔ | ✔ Szadi (Male3 v2, señor calvo de bigote) | | Pack | Pose de empujar. |
| Firulais | 1 | ✔ | ✔ Dog Sprites (Shepardskin) | | Pack | Camina y mira; el pack trae también sentado y ladrando. |

La hoja `juego/assets/aseprite/grupos/Chicas_playa_packs.png` reúne las tres exportaciones del ZIP de Piskel.
Cada variante conserva tres orientaciones y ocho cuadros por orientación, cuatro de reposo y cuatro de caminata.
La hoja `juego/assets/aseprite/grupos/Musculosos_playa_packs.png` viene de `Musculosos_33px_Piskel.zip` y usa
el mismo formato. Sus siluetas ya miden de 32 a 34 píxeles de alto, así que se dibujan al tamaño original.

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
| Carritos (emoliente, anticuchos, helados, salchipapas) | 4 | ✔ | ✔ 2 de 4: anticuchos = `vendor`, salchipapas = `hotdog` (Pixel Vehicle, ×1) | ✔ 4 carretillas (`carritos/carritos.aseprite`, un cuadro por tipo) | Aseprite | Carretilla de 34×30 con ruedas de madera; el humo y el vapor siguen por código. |
| Combi | 1 | ✔ | ✔ `van_large` (Pixel Vehicle, ×2 = 70 px), ya no se usa | ✔ dibujada desde cero: alta, ventanas corridas, puerta corrediza, parrilla en el techo, franjas roja y amarilla | Aseprite | Sin cobrador. |
| Cuatrimoto | 1 | ✔ | ✔ `buggy` (Pixel Vehicle, ×2) | | Pack | El salvavidas es un Szadi sentado detrás. |
| Combi navideña | 1 | ✔ | ✔ `van` (Pixel Vehicle, ×2) | ✔ la misma combi con franjas verde y roja | Aseprite + código | Las luces y el gorro de Papá Noel siguen por código. |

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
| Nochebuena | Fachadas del hostal y el chifa, galería con vitrinas, veredas, pista y plaza de piedra | Quiosco navideño, feria de panetones, guirnaldas, pantalla y regalos (el árbol de Navidad animado es de Karsiori, CC0; los letreros, de GIMP) |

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
| Retrato: normal, entreabierta, hablando y «o» | 4 | ✔ (2) | — | ✔ base de Jorly (Piskel) + lentes de sol de diva y 4 bocas (`magoly/magoly.aseprite`, un cuadro por boca) | Aseprite. La boca cambia por sílabas con pausas (`sprites.boca_magoly`) |

## 6. Interfaz (37, con los letreros del mapa)

Desde el 10/12 la interfaz se hace en **GIMP 3** (instalado en `D:\GIMP`). Cada pieza es un `.xcf` con sus capas en
`assets_fuente/gimp/interfaz/` y su PNG en `juego/assets/gimp/`. Los textos y números que cambian (rating, hora,
riesgo, nombres) siguen por código encima de las piezas. Si falta un PNG, esa pieza se dibuja por código como antes.

| Asset | Cant. | Código | GIMP | Usa hoy |
|---|---|---|---|---|
| Logo AMPAY TV | 1 | ✔ | ✔ `logo.xcf` (sombra, placa con degradado, borde, brillo, letras Impact con contorno, TV, destello) | GIMP |
| Fondo rayado chicha (rosa, morado, amarillo, gris) | 4 | ✔ | ✔ `fondo_*.xcf`: baldosa de 80×80 con base y franjas (sin punteado) | GIMP |
| HUD de la calle: franja, rollo y cartas notariales | 5 | ✔ | ✔ `hud_franja.xcf` (base, separadores, línea rosa sin difuminado), `rollo_libre/usado.xcf` (16×24, centrados), `carta_on/off.xcf` | GIMP (los textos y barras, por código). Con el HUD de GIMP, «¡AL CANAL!» va a la derecha de los rollos |
| Letreros de los negocios del mapa | 14 | ✔ | ✔ 6 de neón (`letrero_hotel`, `disco`, `club`, `sunset`, `hostal`, `chifa`: placa metálica, halo suave, contorno oscuro para que se lean y un `_luz.png` que se prende y titila de noche) y 8 pintados (`letrero_estadio`, `diarios`, `pulpo`, `brisas`, `canillita`, `gamarrita`, `navidad`, `panetones`) | GIMP |
| Botones | 3 | ✔ | ✔ `boton.xcf`: un botón claro con relieve que el juego tiñe del color de cada botón | GIMP |
| Cabeceras de diarios | 3 | ✔ | | Código |
| Celular de WhatsApp | 1 | ✔ | | Código |
| Set de TV (marco, sello, cintillo) | 3 | ✔ | | Código |
| Paneles | 2 | ✔ | | Código |
| Barras del HUD (rating, riesgo, avance del día) | 3 | ✔ | | Código (cambian a cada rato) |

Evidencia: `assets_fuente/gimp/evidencias/lamina_*.png` (cada capa exportada por GIMP y el resultado). Para rehacer:
`python assets_fuente/gimp/scripts/hacer_interfaz.py` y luego `laminas_gimp.py`. Las capturas de la ventana de GIMP
salen con `powershell -File assets_fuente/gimp/scripts/capturas_gimp.ps1`.

## 7. Finales (9)

| Asset | Cant. | Código | Pack descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Contratado (fondo + urraco caminando) | 2 | ✔ | ✔ en parte: árboles y postes del RPG Urban | ✔ urraco contratado (`famosos/urraco_contratado.aseprite`: chaleco rosa del canal y logo en espalda y pecho) | Pack + Aseprite + código (la discoteca de noche, con neón, reflectores y una pareja saliendo) |
| Sin chamba (3 paneles + tele del Tambito) | 4 | ✔ | ✔ en parte: fachada del canal y esquina (RPG Urban), anaqueles (Roguelike Indoors) | | Pack + código: el Tambito tiene piso de losetas, refrigeradora de bebidas y caja registradora, y el urraco de pie mirando la tele (que usa el video de Jorly) |
| Carceleta (celda, carta, animación) | 3 | ✔ | ✔ la celda: muro, piso y reja (prisión de Adarsh S) | | Pack + código (carta) + video de Jorly (`assets/carceleta.zip`) |

El urraco de los finales sale del **Male4 v3** de Szadi (chaleco sobre polo a rayas) con su hoja propia en Aseprite
(`famosos/urraco.aseprite`): sin gorra y con la cámara al pecho. En el final «contratado» se le pinta encima, por código,
el logo de la urraca en la espalda. Los extras de la calle pueden tomar el Male4 v3 original, que no tiene cámara.

En la carceleta no hay cama: hay una sola reja hecha con la puerta `celldoor2` angostada (barrotes finos) y una
sola cerradura a la derecha.

## 8. Sonido (10) y 9. Fuentes (3)

| Asset | Cant. | Código | Descargado | Aseprite | Usa hoy |
|---|---|---|---|---|---|
| Efectos | 7 | ✔ | obturador, clic, error, monedas, jingle de saxo, bocina y jingle de steel | (no aplica) | Descargados, CC0 (`assets_fuente/sonido/armar_sonidos.py`; los sintetizados de `sonido.py` quedan de respaldo) |
| Música de fondo (portada y calle) | 1 | ✔ | Tropical Loop (wipics) | (no aplica) | Descargada, CC0 |
| Música de la sala de edición | 1 | ✔ | Funky House (Of Far Different Nature) | (no aplica) | Descargada, CC0 |
| Audio de la carceleta | 1 | — | Zip de Jorly | (no aplica) | Zip de Jorly |
| Fuentes | 3 | — | Las del sistema | (no aplica) | `C:/Windows/Fonts` (pendiente: fuentes libres en `assets/fuentes/`) |

## Retoques hechos (10/12)

| Personaje u objeto | Herramienta | Qué cambió | Archivo |
|---|---|---|---|
| Cheila Riojas | Piskel (Jorly) | Rubia, falda corta | `assets_fuente/piskel/jorly/` |
| La Focacha Farfulla | Piskel (Jorly) + Aseprite | Camiseta de la selección; luego sin la túnica de lado ni el punto rojo en la nuca | `famosos/focacha.aseprite` |
| Cristian Domingo | Piskel (Jorly) + Aseprite | Sin barba; luego lentes oscuros con brillo y todo de negro | `famosos/cristian.aseprite` |
| Cuerwen el Cachudo | Aseprite | Cachos con lucecitas, sin la pluma | `famosos/cuerwen.aseprite` |
| Paulin Warrior | Aseprite | Gorra azul, polo blanco, pantalón azul | `famosos/paulin.aseprite` |
| Mario Heart | Aseprite | Casco rojo con franja y corazón en el pecho | `famosos/heart.aseprite` |
| Brenda Brillo | Aseprite | Corona de reina en lugar del lazo | `famosos/brenda.aseprite` |
| Susy Diez | Aseprite | Banda cruzada | `famosos/susy.aseprite` |
| Urraco | Aseprite | Cámara al pecho | `famosos/urraco.aseprite` |
| Urraco contratado | Aseprite | Chaleco rosa del canal y logo de la urraca | `famosos/urraco_contratado.aseprite` |
| Magoly | Piskel (Jorly) + Aseprite | Lentes de sol de diva y 4 bocas | `magoly/magoly.aseprite` |
| Combi y combi navideña | Aseprite | Dibujadas desde cero, sin cobrador | `vehiculos/` |
| Carretillas (4) | Aseprite | Dibujadas desde cero | `carritos/carritos.aseprite` |

Cada `.aseprite` tiene la capa «1 base» (Szadi, Jorly o Kenney) y la capa «2 retoque» con solo los píxeles que cambiaron.
Las láminas `assets_fuente/aseprite/evidencias/lamina_*.png` muestran las dos capas, el resultado y la paleta. Los
retoques se hicieron con scripts (`assets_fuente/aseprite/scripts/`) y Aseprite por línea de comandos, con ayuda de IA.

Las hojas de los famosos van en `juego/assets/aseprite/famosos/<id>.png` (256×144: lado, frente y espalda). El famoso
que tiene hoja propia la usa siempre y deja libre su variante de Szadi para los extras (`packs.hoja_propia`).

## Cómo se cambia un asset por su versión de Aseprite

1. Exportar el PNG con el mismo tamaño de cuadro: 32×48 para los personajes y 16×16 por pieza para los mapas.
2. Guardarlo en `juego/assets/aseprite/` con la misma ruta que el original (por ejemplo,
   `assets/aseprite/szadi_npc/Male3.png`). El juego lo usa en lugar del pack si existe (`packs._ruta()`).
3. Marcar ✔ en la columna «Aseprite» de esta lista y cambiar «Usa hoy».
