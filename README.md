# Ampay TV · El urraco (PC5 · GameJam) · versión simple

> Rama `simple`: versión con menos mecánicas (sin habilidades, sin especiales salvo Peluchón y Yiyí, sin rumores
> que juntan parejas). La versión completa está en `main`.

Juego del GameJam del PC5 de Computación Gráfica (UNI 2026-2). Juego corto en **PyGame**
inspirado en la mecánica de *We Become What We Behold* (Nicky Case, 2016): fotografías gente, tus fotos salen en la
tele y el mundo cambia según lo que mostraste. Aquí eres el **urraco** de *Ampay TV con Magoly*.

> No se copia el arte, las escenas ni el estilo del juego de Nicky Case: solo la idea de "la foto cambia el mundo".
> La identidad propia es la **estética chicha** y la tele de señal abierta peruana. Los famosos son parodias con el
> nombre cambiado (Paulin Warrior, La Morsita...) y no se usan logos reales.

## Historia

Eres un **aspirante a urraco** de Magoly. Para quedarte con la chamba te ponen a prueba **3 días** (barrio, playa y
Nochebuena en el centro): tienes que llenar la barra de **rating** con chismes.

| Final | Cuándo | Qué se ve |
|---|---|---|
| **Contratado** | Llenas o superas la barra de rating | De espaldas, con el chaleco rosa del canal y la urraca en la espalda, caminando de noche hacia una discoteca a cazar el próximo ampay. «CONTINUARÁ...» |
| **Sin chamba** | No llenas la barra | Imagen partida en 3: sales del canal con tu cajita, vendes el Diario Cero en la esquina y miras a Magoly en la tele de El Tambito |
| **Carceleta** | Dos denuncias por difamación (tres titulares INVENTADOS seguidos) | Tras las rejas te llega una carta del canal: te felicitan por tu trabajo... pero no contratan a alguien que está en cana |

## Relación con "Tres personas hacen un tigre"

Los chismes, y más si son exagerados, le traen problemas a la gente: **ese problema es el tigre**. Cuando sacas al aire
un titular EXAGERADO o INVENTADO, la tele, el diario del día siguiente y la calle lo repiten. Al otro día:

- la pantalla previa cuenta qué le pasó al famoso («Le hicieron funa en TikTok y nadie le vende en el barrio»);
- en la calle el famoso anda con una nubecita negra y la gente le grita su chisme en la cara («¡Paga lo que debes!»);
- en el final, Magoly cuenta a cuántos famosos perjudicaste.

LA VERDAD no le hace daño a nadie, pero rinde poco: para ganar hay que exagerar algo... y cargar con el tigre.

## Cómo jugar

```powershell
cd juego
python main.py              # ventana de 1280x720
python main.py --completa   # pantalla completa
python main.py --mudo --semilla 3
python main.py --codigo     # arte dibujado por código (sin los packs descargados)
```

Por defecto el juego usa los assets descargados sin modificar: mapas con piezas del RPG Urban Pack de Kenney,
personajes de Szadi art., combi, cuatrimoto y 2 carritos del Pixel Vehicle Pack de Kenney, Firulais de Shepardskin
y, en los finales, piezas del RPG Urban, del Roguelike Indoors de Kenney y del pack de prisión de Adarsh S
(`juego/assets/packs/`, créditos en `CREDITOS.md`). Los packs completos, con su licencia y su origen, están en
`assets_fuente/`. El estado de cada asset (código, pack o Aseprite) está en `docs/06_assets_estado.md`.

Requisitos: Python 3 con `pygame-ce` (o `pygame`) y `numpy`.

El juego es **puro mouse** (el teclado no hace nada).

| Control | Acción |
|---|---|
| Mouse | Mover la cámara (visor) |
| Clic izquierdo en la calle | Tomar foto (3 por día) |
| Rueda / clic derecho | Zoom (3 niveles) |
| Botón «¡AL CANAL!» (abajo, junto al rollo) | Terminar el día y pasar a la sala de edición (parpadea con el rollo lleno) |
| Botones de la sala de edición | Elegir foto, elegir uno de los 3 titulares y salir al aire |
| Parlante (esquina superior derecha) | Abrir la barra de volumen en cualquier pantalla. Haz clic o arrastra para ajustar la música, los efectos y el audio del video. 0 % silencia el juego. Otro clic en el parlante o fuera del panel lo cierra. |
| Botones del final | Jugar de nuevo · salir |

**Un día (≈46 s de calle, de 16:00 a 01:00):** pescas a famosos con algo al lado (3 fotos) → eliges la foto y el
titular → sale al aire. **3 días, un mapa distinto cada día.** **Ganas** con 40 puntos de rating; **pierdes** con
2 denuncias o si no llegas a la meta.

| Lo que el famoso tiene al lado | Chisme (ejemplo de titular INVENTADO) |
|---|---|
| Otro famoso | «¡Paulin y Yamila se casan en secreto!» |
| Un carrito ambulante | «¡Gato se fue sin pagar el emoliente!» |
| Firulais | «¡Brenda tiene a su perro muerto de hambre!» |
| El grupito de chicas (famosos) | «¡Mario tiene un harén en la playa!» |
| El grupito de musculosos (famosas) | «¡Cheila se casa con su entrenador!» |
| Nada | «¡Susy se retira para vender ceviche!» (pica poco) |

| Titular | Rating | Riesgo | Tigre |
|---|---|---|---|
| LA VERDAD | ×1 | 0 | no |
| EXAGERADO | ×1.6 | +30 | sí |
| INVENTADO | ×2.3 | +70 | sí |

Cada 100 de riesgo cae una carta notarial; 2 cartas = carceleta. Si Peluchón y Yiyí ya están grabando al famoso,
tu foto vale la mitad.

## Los tres mapas

Misma plantilla en los tres (arriba 3 locales con puerta, al medio la pista o el camino, abajo el puesto de diarios,
la pantalla gigante y un tercer lugar), pero cada uno con su ambiente, su vehículo y sus carritos (máximo 2 por mapa
para no saturar). Definidos en `juego/ampay/mapas.py`.

| Día | Mapa | Lugares | Cruza | Carritos |
|---|---|---|---|---|
| 1 | **El barrio** | Hotel Pasión, Disco La Cumbia, Estadio, Quiosco Diario Cero, Plaza, Cevichería El Pulpo Loco | la combi | emoliente, anticuchos |
| 2 | **La playa** | Club de Playa Los Pitucos, Disco Sunset, Condominio Las Brisas, Canillita, Sombrillas, La orilla | el salvavidas en cuatrimoto | helados, emoliente |
| 3 | **Nochebuena en el centro** | Hostal Noche Buena, Chifa Dragón Feliz, Galería Gamarrita, Quiosco navideño, Árbol de Navidad, Feria de panetones | la combi navideña | emoliente, salchipapas |

## Personajes (parodias con nombre cambiado)

**En cada mapa salen 6 famosos al azar** (de 17); en la portada desfilan todos. No tienen habilidades: solo pasean,
se cruzan entre ellos, se compran algo en los carritos y se acercan al grupito que les gusta.

Paulin Warrior, Brenda Brillo, Cristian Domingo, Yamila Fuego, La Morsita, Gato Habana, Cuerwen el Cachudo,
La Pancera, La Blanca de Chucuchito, La Focacha Farfulla, Cristian Caverna, Carlota, Cheila Riojas, Pamela Lopera,
La Señito Valcalcetín, Mario Heart y Susy Diez.

En el mapa también andan **Peluchón y Yiyí** (el programa rival), los **carritos ambulantes**, **Firulais**, un
**grupito de chicas** (en bikini en la playa) y uno de **musculosos**, y la gente del barrio.

### Sonido de la versión local de Jhorly

La portada y la calle usan *Cumbia Switchblade (2)*. La pantalla previa de cada día reproduce *2018-11-15*
de Doctor_Dreamchip en bucle, incluso al volver a jugar. La sala de edición usa *Jazz Lounge*.

Cada veredicto suena una vez. Al continuar, se corta el sonido anterior y empieza la música del desenlace en bucle.

| Veredicto | Al continuar |
|---|---|
| 10 · ¡Estás contratado! | 11 · Disco, rumbo a la discoteca |
| 12 · No te quedas | 13 · Violín durante los tres paneles, con el televisor en silencio |
| 14 · ¡A la carceleta! | 15 · Piano y violín durante la carta |

En la carceleta, el piano y el violín se pausan justo antes de que el video reproduzca su audio.
Cuando vuelve la carta, la música continúa desde donde se pausó. Si falta un archivo de los finales
o la pista lo-fi, esa pantalla queda sin música de fondo. Los [créditos de audio](juego/assets/packs/CREDITOS.md)
incluyen las fuentes y los nombres de los cinco MP3 de Pixabay que se conservan solo en local.

## Temas del curso que usa el juego

| Semana | Tema | Dónde aparece en el juego | Código |
|---|---|---|---|
| Sem01–02 | Filtros por píxel y espacios de color | Filtro de TV (viñeta, líneas, aberración), foto de diario a color (posterizado y tramado), noche (oscurecer y azular), YCbCr | `filtros.tv_arr`, `periodico_arr`, `noche_arr`, `a_ycbcr` |
| Sem05 | Compresión JPEG (YCbCr, submuestreo 4:2:0, DCT 8×8, tablas de cuantización con factor de calidad) | El filtro se conserva para las pruebas de compresión, fuera de las pantallas de inicio | `filtros.jpeg_arr`, `reenviar_arr` |
| Sem07 | Detección: cajas delimitadoras e intersección | La persona cuenta como "dentro de la foto" si ≥60 % de su caja cae en el visor; el Ampayómetro usa lo que tiene al lado, la cercanía y el encuadre | `foto.evaluar` |

En esta rama ya no se usan la ecualización (retoque), la similitud de histogramas (foto repetida) ni union-find
(corrillos); siguen en la rama `main`.

## Estructura del código (`juego/`)

| Archivo | Qué hace |
|---|---|
| `main.py` | Punto de entrada (opciones `--completa`, `--mudo`, `--semilla`, `--codigo`) |
| `ampay/config.py` | Todos los números de balance |
| `ampay/datos.py` | Lugares de los 3 mapas, famosos, el programa rival, frases criollas y gritos del tigre |
| `ampay/mapas.py` | Los 3 mapas: lugares, a dónde va la gente de tarde y de noche, vehículo y carritos |
| `ampay/foto.py` | **Ampayómetro**: qué tiene el famoso al lado (situación), cercanía y encuadre |
| `ampay/partida.py` | Reglas: rating, riesgo y denuncias, el tigre (famosos perjudicados), encuentros del día |
| `ampay/noticias.py` | Titulares por chisme y tono, portadas del diario y la consecuencia del tigre |
| `ampay/mundo.py` | Simulación del mapa del día: famosos, grupitos, carritos, Firulais, vehículo, Peluchón y Yiyí, la calle que persigue al famoso |
| `ampay/filtros.py` | Procesamiento de imágenes con numpy: look de tele (grano, barrido, viñeta), tramado de diario, gris |
| `ampay/sonido.py` | Carga los efectos y controla el cambio de música entre la calle y la sala de edición |
| `ampay/sprites.py` | Dibujo procedural del barrio y los personajes (con `--codigo`), carritos, vehículos, perro y luces |
| `ampay/packs.py` | Arte con los packs descargados: mapas armados con piezas de Kenney y personajes de Szadi (sin modificar) |
| `ampay/decorados.py` | Decorados por código que no vienen en ningún pack (quiosco, pantalla gigante, sombrillas, árbol...) |
| `ampay/escenas.py` | Portada, tutorial, inicio del día (portada del diario y el tigre), calle, sala de edición con 3 titulares, al aire, final |
| `ampay/app.py` | Bucle principal (superficie de 640×360 escalada ×2) |
| `herramientas/bot.py` | Bot que juega solo: capturas (`capturas`, `especiales`) y balance (`balance N`) |
| `herramientas/capturas_mapas.py` | Captura cada mapa de tarde y de noche en `previa/mapas_packs/` (o `previa/mapas/` con `AMPAY_ARTE=codigo`) |
| `tests/` | 60 tests con `unittest` (lógica, simulación, filtros, sonido y partidas completas sin ventana) |

```powershell
cd juego
python -m unittest discover -s tests -t .
python herramientas\bot.py balance 10
python herramientas\bot.py capturas
```

## Previas

- `previa/`: maqueta inicial (dibujada por código con `herramientas/previa_mapa.py`).
- `previa/juego/`: capturas del prototipo jugable sacadas por el bot.
- `previa/mapas/`: los 3 mapas de tarde y de noche.

El arte final lo dibujará el equipo en Aseprite.

## Documentación

| Archivo | Contenido |
|---|---|
| [docs/01_diseno.md](docs/01_diseno.md) | Diseño de la versión completa (rama `main`): ciclo de juego, Ampayómetro, riesgo vs. rating |
| [docs/02_decisiones_y_pendientes.md](docs/02_decisiones_y_pendientes.md) | Bitácora de decisiones y preguntas abiertas (actualizar en cada sesión) |
| [docs/03_mecanicas.md](docs/03_mecanicas.md) | Inventario de las mecánicas de esta versión simple y lo que se quitó |
