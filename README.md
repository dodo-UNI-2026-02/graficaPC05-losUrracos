# Ampay TV · El urraco (PC5 · GameJam)

Juego del GameJam del PC5 de Computación Gráfica (UNI 2026-2). Juego corto en **PyGame**
inspirado en la mecánica de *We Become What We Behold* (Nicky Case, 2016): fotografías gente, tus fotos salen en la
tele y el mundo cambia según lo que mostraste. Aquí eres el **urraco** de *Ampay TV con Magoly*.

> No se copia el arte, las escenas ni el estilo del juego de Nicky Case: solo la idea de "la foto cambia el mundo".
> La identidad propia es la **estética chicha** y la tele de señal abierta peruana. Los famosos son parodias con el
> nombre cambiado (Paulin Warrior, La Morsita...) y no se usan logos reales.

## Historia

Eres un **aspirante a urraco** de Magoly. Para quedarte con la chamba te ponen a prueba **3 días** (barrio, playa y
Nochebuena en el centro): tienes que llenar la barra de **rating** con fotos picantes.

| Final | Cuándo | Qué se ve |
|---|---|---|
| **Contratado** | Llenas o superas la barra de rating | De espaldas, con el chaleco del canal y la urraca en la espalda, caminando hacia el Congreso. «CONTINUARÁ...» |
| **Sin chamba** | No llenas la barra | Imagen partida en 3: sales del canal con tu cajita, vendes el Ujú! en la esquina y miras a Magoly en la tele de El Tambito |
| **Carceleta** | Tres denuncias por difamación | Tras las rejas te llega una carta del canal: te felicitan por tu trabajo... pero no contratan a alguien que está en cana |

## Relación con "Tres personas hacen un tigre"

Un rumor se vuelve **verdad** cuando lo repiten tres medios: tu foto en el programa (TV), la portada del diario chicha
al día siguiente (DIARIO) y la gente del barrio que se pasa el chisme cerca de la tele de la plaza y del quiosco
(CALLE, 8 personas; un corrillo de 3 cuenta doble). Al completarse, la pareja inventada **se junta de verdad**, sus ex quedan solteros y la denuncia
pendiente se perdona: "ya no es mentira".

## Cómo jugar

```powershell
cd juego
python main.py              # ventana de 1280x720
python main.py --completa   # pantalla completa
python main.py --mudo --semilla 3
```

Requisitos: Python 3 con `pygame-ce` (o `pygame`) y `numpy`.

| Control | Acción |
|---|---|
| Mouse | Mover la cámara (visor) |
| Clic izquierdo | Tomar foto (3 por día) |
| Rueda / clic derecho | Zoom (3 niveles; el máximo reconoce a los disfrazados) |
| Espacio | Terminar el día y pasar a la sala de edición |
| 1 2 3 / Q W E / Enter | En la sala de edición: elegir foto, tono del titular y salir al aire |
| R (en edición) | Retoque: ecualizar el histograma de la foto (de noche rinde ×1.15) |
| M o el parlante (esquina superior derecha) | Activar / desactivar el sonido, en cualquier pantalla |
| R (en el final) · Esc | Reiniciar · salir |

**Un día (≈46 s de calle, de 16:00 a 01:00):** tomas fotos → eliges una y cómo venderla (**suave** ×1.0,
**picante** ×1.5, **bomba** ×2.2) → sale al aire con rating, reacciones y, si exageraste una coincidencia,
**carta notarial**. **3 días, un mapa distinto cada día.** **Ganas** con 13 puntos de rating; **pierdes** con
3 denuncias o si no llegas a la meta.

## Los tres mapas

Misma plantilla en los tres (arriba 3 locales con puerta, al medio la pista o el camino, abajo el puesto de diarios,
la pantalla gigante y un tercer lugar), pero cada uno con su ambiente, su vehículo y sus carritos (máximo 2 por mapa
para no saturar). Definidos en `juego/ampay/mapas.py`.

| Día | Mapa | Lugares | Cruza | Carritos |
|---|---|---|---|---|
| 1 | **El barrio** | Hotel Pasión, Disco La Cumbia, Estadio, Quiosco Ujú, Plaza, Cevichería El Pulpo Loco | la combi | emoliente, anticuchos |
| 2 | **La playa** | Club de Playa Los Pitucos, Disco Sunset, Condominio Las Brisas, Canillita, Sombrillas, La orilla | el salvavidas en cuatrimoto | helados, emoliente |
| 3 | **Nochebuena en el centro** | Hostal Noche Buena, Chifa Dragón Feliz, Galería Gamarrita, Quiosco navideño, Árbol de Navidad, Feria de panetones | la combi navideña | emoliente, salchipapas |

## Personajes (parodias con nombre cambiado)

**En cada mapa salen solo 6 famosos al azar** (siempre el romance secreto Gato Habana + Yamila Fuego) y 2 o 3
especiales. **En la portada desfilan todos.**

| Famoso | Qué tiene de especial |
|---|---|
| Paulin Warrior, Brenda Brillo | Pareja oficial |
| Cristian Domingo, Yamila Fuego | Pareja oficial... pero Yamila tiene un romance secreto con Gato Habana |
| La Morsita, Gato Habana | Futbolistas solteros |
| Cuerwen el Cachudo | Le fueron infiel: cachos de reno que se prenden cerca de una cita de verdad |
| La Pancera | Animal print; la más rápida del mapa |
| La Blanca de Chucuchito | Siempre se acerca a algún futbolista |
| La Focacha Farfulla | Solo sale de noche, a la juerga |
| Cristian Caverna («el Aladino») | Pareja de Pamela Lopera; se teletransporta «por arte de magia» |
| Pamela Lopera | Transmite en vivo: su chisme arranca con 2 vecinos contagiados |
| Carlota | Ex de Cristian Domingo: si los pescas juntos es escándalo de **reconciliación** |
| Cheila Riojas | Se para a tomarse selfies (más fácil de encuadrar) |
| La Señito Valcalcetín | La intocable: con titular BOMBA el riesgo es doble |
| Mario Heart | Piloto con casco; camina rápido |
| Susy Diez | Banda de congresista y frases absurdas |

| Especial | Qué hace |
|---|---|
| El Tigre Garreca | Aparece cuando se arma el primer corrillo: «¡Tres personas hacen un tigre!» |
| Laura Bozo | Grita «¡Que pase el desgraciado!» y espanta a las parejas que solo se saludan (nunca a una cita real) |
| La Chola Chabeca | Arma un concurso en el centro del mapa y la gente se junta: ideal para corrillos |
| Peluchón y Yiyí | El programa rival: si llegan primero a una cita real, esa foto vale la mitad |
| Yanet la Rulitos | Chismosa VIP: contagia a más distancia (algunos días reemplaza a Doña Cucha) |

Siguen también la **Beba Sideral** (revela dónde será la cita secreta), **Doña Cucha**, **Firulais**, los
**guardaespaldas** (1.ª vez en la tele) y el **disfraz** (2.ª vez). Sonidos y música generados con numpy.

## Temas del curso que usa el juego

| Semana | Tema | Dónde aparece en el juego | Código |
|---|---|---|---|
| Sem01 | Procesamiento de imágenes: ecualización del histograma | Botón **RETOQUE (R)** en la sala de edición: ecualiza la luminancia (Y) con la CDF; muestra el histograma antes/después. Arregla las fotos nocturnas (×1.15) | `filtros.ecualizar_arr`, `histograma_luma` |
| Sem01–02 | Filtros por píxel y espacios de color | Filtro de TV (viñeta, líneas, aberración), foto de diario (umbral/tramado), noche (oscurecer y azular), YCbCr | `filtros.tv_arr`, `periodico_arr`, `noche_arr`, `a_ycbcr` |
| Sem03 | Comparación de imágenes por histogramas (intersección de Swain–Ballard, 8×8×8 bins) | Si la foto se parece ≥85 % a la que saliste al aire ayer, es **¡REPETIDA!** y rinde la mitad | `filtros.histograma_arr`, `similitud_hist` |
| Sem04 | Componentes conectados (union-find) | Los chismosos a menos de 26 px forman un **corrillo**; uno de 3 o más cuenta doble para que el rumor llegue a la calle | `mundo.UnionFind`, `componentes_conectados` |
| Sem05 | Compresión JPEG (YCbCr, submuestreo 4:2:0, DCT 8×8, tablas de cuantización con factor de calidad) | El celular de WhatsApp de cada mañana: la foto pierde calidad con cada reenvío | `filtros.jpeg_arr`, `reenviar_arr` |
| Sem07 | Detección: cajas delimitadoras e intersección | La persona cuenta como "dentro de la foto" si ≥60 % de su caja cae en el visor; el Ampayómetro usa cercanía, miradas (producto punto) y encuadre | `foto.evaluar` |

## Estructura del código (`juego/`)

| Archivo | Qué hace |
|---|---|
| `main.py` | Punto de entrada (opciones `--completa`, `--mudo`, `--semilla`) |
| `ampay/config.py` | Todos los números de balance |
| `ampay/datos.py` | Lugares de los 3 mapas, famosos y especiales, frases criollas, relaciones |
| `ampay/mapas.py` | Los 3 mapas: lugares, a dónde va la gente de tarde y de noche, vehículo, carritos y especiales |
| `ampay/foto.py` | **Ampayómetro**: cercanía, miradas (producto punto), lugar, encuadre y escándalo |
| `ampay/partida.py` | Reglas: rating, riesgo y denuncias, rumores (TV + diario + calle), citas del día |
| `ampay/mundo.py` | Simulación del mapa del día: agendas, citas, vehículo, carritos, especiales, Beba, guardias, contagio |
| `ampay/filtros.py` | Procesamiento de imágenes con numpy: look de tele (grano, barrido, viñeta), tramado de diario, gris |
| `ampay/sonido.py` | Síntesis de sonido con numpy |
| `ampay/sprites.py` | Dibujo procedural del barrio y los personajes (placeholder del arte final) |
| `ampay/escenas.py` | Portada, tutorial, inicio del día con la portada del diario, calle, sala de edición, al aire, final |
| `ampay/app.py` | Bucle principal (superficie de 640×360 escalada ×2) |
| `herramientas/bot.py` | Bot que juega solo: capturas (`capturas`, `especiales`) y balance (`balance N`) |
| `herramientas/capturas_mapas.py` | Captura cada mapa de tarde y de noche en `previa/mapas/` |
| `tests/` | 82 tests con `unittest` (lógica, simulación, filtros, sonido y partidas completas sin ventana) |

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
| [docs/01_diseno.md](docs/01_diseno.md) | Diseño: ciclo de juego, pantalla única, Ampayómetro, riesgo vs. rating, personajes |
| [docs/02_decisiones_y_pendientes.md](docs/02_decisiones_y_pendientes.md) | Bitácora de decisiones y preguntas abiertas (actualizar en cada sesión) |
