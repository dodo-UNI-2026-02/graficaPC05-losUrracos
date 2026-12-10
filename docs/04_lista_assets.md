# Lista de assets (rama `simple`, 2026-12-09)

Hoy el juego dibuja y sonoriza todo por código (`ampay/sprites.py`, `ampay/escenas.py`, `ampay/sonido.py`). Esta lista
dice qué hay que rehacer como archivo para tener **un mismo estilo**. Incluye lo que probó Jorly (retrato de Magoly y
video de la carceleta), que también se rehace.

Medidas de referencia del código: pantalla interna de **640×360** (se escala ×2), calle de **640×300** y cuerpo de una
persona de unos **12×24 px**.

**Hoja de personaje:** 3 direcciones (abajo, arriba y lado; el otro lado se refleja) × 3 cuadros (quieto + 2 de
caminar) = 9 cuadros. El cuadro «abajo, quieto» se reutiliza en la portada, en la pantalla previa y en el elenco.

## Resumen

| # | Grupo | Archivos |
|---|---|---|
| 1 | Personajes de la calle | 39 |
| 2 | Carritos y vehículos | 7 |
| 3 | Fondos de los mapas | 6 |
| 4 | Efectos en la calle | 6 |
| 5 | Magoly | 2 |
| 6 | Interfaz | 23 |
| 7 | Finales | 9 |
| | **Imágenes** | **92** |
| 8 | Sonido | 9 |
| 9 | Fuentes | 3 |

## 1. Personajes de la calle (39 hojas)

| Asset | Cant. | Notas |
|---|---|---|
| Famosos | 17 | Paulin Warrior, Brenda Brillo, Cristian Domingo, Yamila Fuego, La Morsita, Gato Habana, Cuerwen el Cachudo (cachos con lucecitas), La Pancera, La Blanca de Chucuchito, La Focacha Farfulla, Cristian Caverna, Carlota, Cheila Riojas, Pamela Lopera, La Señito Valcalcetín, Mario Heart, Susy Diez. Cada uno con su accesorio (gorra, lentes, cachos, cartera, lámpara, celular, micro, casco, banda...). |
| Rivales | 2 | Peluchón (con cámara al hombro) y Yiyí (con micro). |
| Extras (gente del barrio) | 6 | Hoy hay 10 en pantalla con colores al azar. Propuesta: 3 hombres y 3 mujeres, mejor si se pueden recolorear. |
| Chicas | 6 | 3 con ropa de calle + las mismas 3 en bikini (playa). |
| Musculosos | 6 | 3 en bividí + 3 en short (playa). Agregar un cuadro de «sacar músculo». |
| Vendedor de carrito | 1 | Empuja el carrito desde atrás. El mismo para los 4 carritos. |
| Firulais | 1 | Perro que sigue a los famosos. |

## 2. Carritos y vehículos (7)

| Asset | Cant. | Notas |
|---|---|---|
| Carritos | 4 | Emoliente (ollas con vapor), anticuchos (parrilla con humo), helados (triciclo con sombrilla) y salchipapas (vitrina). 2 cuadros cada uno para el vapor o el humo. |
| Vehículos | 3 | Combi con cobrador colgado, cuatrimoto con el salvavidas y combi navideña con luces y gorro. Cruzan la pista y arruinan la foto. |

## 3. Fondos de los mapas (6)

| Asset | Cant. | Notas |
|---|---|---|
| Fondo de tarde | 3 | 640×300. Barrio (Hotel Pasión, Disco La Cumbia, Estadio, quiosco de diarios, plaza con la pantalla gigante, Cevichería El Pulpo Loco), playa (Club Los Pitucos, Disco Sunset, Condominio Las Brisas, canillita, sombrillas, orilla) y Nochebuena (Hostal Noche Buena, Chifa Dragón Feliz, Galería Gamarrita, quiosco navideño, árbol de Navidad, feria de panetones). Se respeta la plantilla: 3 locales arriba, pista al medio y 3 espacios abiertos abajo. |
| Capa de noche | 3 | PNG transparente del mismo tamaño con ventanas encendidas, neones, guirnaldas y la pantalla gigante prendida. Se mezcla según la hora. |

## 4. Efectos en la calle (6)

| Asset | Cant. | Notas |
|---|---|---|
| Nubecita del tigre | 1 | Nube negra con rayito sobre el famoso perjudicado (2 cuadros). |
| Partículas | 3 | Confeti, estrella y corazón. |
| Visor de la cámara | 1 | Esquinas, «REC» y nivel de zoom. Se estira a los 3 tamaños de zoom. |
| Burbuja de diálogo | 1 | Estirable (9 partes). |

## 5. Magoly (2), lo que probó Jorly

| Asset | Cant. | Notas |
|---|---|---|
| Retrato normal y hablando | 2 | 40×48 px, como pide `assets/magoly/README.md`. Sale en el tutorial, al aire, en el veredicto y en la tele del Tambito. |

## 6. Interfaz (23)

| Asset | Cant. | Notas |
|---|---|---|
| Logo AMPAY TV | 1 | Portada, HUD y set de TV. |
| Fondo rayado chicha | 3 | Rosa (portada, al aire), morado (tutorial, edición) y amarillo (inicio del día, final). Se repite como mosaico. |
| Cabeceras de diarios | 3 | Diario Cero, Tromba y El Populacho (o los nombres que elijamos). |
| Celular de WhatsApp | 1 | Marco del teléfono con el chat de «Tías del barrio». |
| Set de TV | 3 | Marco de la tele, sello «¡AMPAY!» y cintillo «EXCLUSIVO» + «EN VIVO». |
| HUD de la calle | 7 | Barra inferior, ícono de foto (rollo), carta notarial (denuncia), sol, luna, parlante encendido y parlante apagado. |
| Botones | 3 | Botón base (normal y con el mouse encima), botón de titular (se tiñe de celeste, naranja o rosa) y botón grande («¡AL AIRE!», «¡AL CANAL!»). |
| Paneles | 2 | Caja estirable y panel del Ampayómetro. |

## 7. Finales (9)

| Asset | Cant. | Notas |
|---|---|---|
| Contratado | 2 | Fondo del atardecer con la avenida y el Congreso + el urraco de espaldas con el chaleco del canal caminando (animado). |
| Sin chamba | 4 | 3 paneles (sale del canal con su cajita, vende el diario en la esquina, mira la tele en el Tambito) + lo que pasa en la tele del Tambito (animado; hoy es el video de Jorly). |
| Carceleta | 3 | Celda con rejas y banca, carta del canal y la animación final, que reemplaza el video de Jorly (`assets/carceleta.zip`). |

El urraco solo aparece en los finales (en la calle el jugador es la cámara). Si se quiere una sola hoja para él:
de espaldas, de frente con un diario y sentado en la celda.

## 8. Sonido (9)

| Asset | Cant. | Notas |
|---|---|---|
| Efectos | 7 | Obturador (foto), pop (botones), caja registradora (sube el rating), trombón triste (pierdes), bocina (combi), zumbido (foto arruinada) y jingle (al aire / ganas). `estrellitas` está en el código pero no se usa. |
| Música | 1 | Cumbia de fondo en bucle. Opcional: una por mapa. |
| Audio de la carceleta | 1 | Acompaña la animación final (hoy viene dentro del zip de Jorly). |

## 9. Fuentes (3)

Hoy se leen de `C:/Windows/Fonts` y no vienen con el juego: títulos (Impact), texto (Arial Bold) y letra chica
(Consolas Bold). Reemplazarlas por fuentes libres dentro de `assets/fuentes/`.

## No hacen falta como asset

- Las miniaturas de las fotos, la portada del diario con la foto y el WhatsApp pixelado: salen de la captura real de
  la calle con los filtros de `filtros.py` (son temas del curso).
- Los textos (titulares, nombres, frases): se escriben con las fuentes.
- La pantalla de «relleno» cuando no tomaste fotos: hoy es solo texto. Opcional: dibujar las palomas de la plaza.
