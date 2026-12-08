# Ampay TV · El urraco (proyecto alternativo del PC5)

Segundo proyecto del GameJam del PC5, en paralelo al del cruzado (carpeta superior). Juego corto en **PyGame**
inspirado en la mecánica de *We Become What We Behold* (Nicky Case, 2016): fotografías gente, tus fotos salen en la
tele y el mundo cambia según lo que mostraste. Aquí eres el **urraco** de *Ampay TV con Magoly*.

> No se copia el arte, las escenas ni el estilo del juego de Nicky Case: solo la idea de "la foto cambia el mundo".
> La identidad propia es la **estética chicha** y la tele de señal abierta peruana. Los famosos son parodias con el
> nombre cambiado (Paulin Warrior, La Morsita...) y no se usan logos reales.

## Relación con "Tres personas hacen un tigre"

Un rumor se vuelve **verdad** cuando lo repiten tres medios: tu foto en el programa (TV), la portada del diario chicha
al día siguiente (DIARIO) y la gente del barrio que se pasa el chisme cerca de la tele de la plaza y del quiosco
(CALLE, 6 personas). Al completarse, la pareja inventada **se junta de verdad**, sus ex quedan solteros y la denuncia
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
| M | Silenciar · **R** reiniciar (en el final) · **Esc** salir |

**Un día (≈46 s de calle, de 16:00 a 01:00):** tomas fotos → eliges una y cómo venderla (**suave** ×1.0,
**picante** ×1.5, **bomba** ×2.2) → sale al aire con rating, reacciones y, si exageraste una coincidencia,
**carta notarial**. 5 días. **Ganas** con 25 puntos de rating; **pierdes** con 3 denuncias o si no llegas a la meta.

## Qué hay en el barrio

- **Famosos** con agenda (estadio de día, disco y hotel de noche): Paulin Warrior, Brenda Brillo, Cristian Domingo,
  Yamila Fuego, La Morsita y Gato Habana. Hay parejas oficiales (fotos aburridas), **coincidencias** (se saludan unos
  segundos: foto jugosa pero evidencia floja) y un **romance secreto real** que se ve cada noche.
- **Corazoncitos** = cita de verdad (evidencia sólida, se puede vender picante sin riesgo).
- **La Beba Sideral** cruza el barrio una vez al día: si le tomas foto, revela dónde será la cita secreta.
- **La combi** ("¡Al fondo hay sitio!") arruina la foto si se cruza.
- **Guardaespaldas** para los ya ampayados (te tapan el lente si los apuntas mucho rato) y **disfraz** para los
  ampayados dos veces.
- **Doña Cucha** (ruleros rosados) contagia el chisme a más distancia; **Firulais** da "ternura" a la foto; el
  **emolientero** ambienta.
- Cumbia de fondo, obturador, bocina, jingle y trombón triste **generados con numpy** (no hay archivos de audio).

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
| `ampay/datos.py` | Lugares, famosos, frases criollas, relaciones |
| `ampay/foto.py` | **Ampayómetro**: cercanía, miradas (producto punto), lugar, encuadre y escándalo |
| `ampay/partida.py` | Reglas: rating, riesgo y denuncias, rumores (TV + diario + calle), citas del día |
| `ampay/mundo.py` | Simulación del barrio: agendas, citas, combi, Beba, guardias, contagio del chisme |
| `ampay/filtros.py` | Procesamiento de imágenes con numpy: look de tele (grano, barrido, viñeta), tramado de diario, gris |
| `ampay/sonido.py` | Síntesis de sonido con numpy |
| `ampay/sprites.py` | Dibujo procedural del barrio y los personajes (placeholder del arte final) |
| `ampay/escenas.py` | Portada, tutorial, inicio del día con la portada del diario, calle, sala de edición, al aire, final |
| `ampay/app.py` | Bucle principal (superficie de 640×360 escalada ×2) |
| `herramientas/bot.py` | Bot que juega solo: capturas (`capturas`, `especiales`) y balance (`balance N`) |
| `tests/` | 66 tests con `unittest` (lógica, simulación, filtros, sonido y partidas completas sin ventana) |

```powershell
cd juego
python -m unittest discover -s tests -t .
python herramientas\bot.py balance 10
python herramientas\bot.py capturas
```

## Previas

- `previa/`: maqueta inicial (dibujada por código con `herramientas/previa_mapa.py`).
- `previa/juego/`: capturas del prototipo jugable sacadas por el bot.

El arte final lo dibujará el equipo en Aseprite.

## Documentación

| Archivo | Contenido |
|---|---|
| [docs/01_diseno.md](docs/01_diseno.md) | Diseño: ciclo de juego, pantalla única, Ampayómetro, riesgo vs. rating, personajes |
| [docs/02_decisiones_y_pendientes.md](docs/02_decisiones_y_pendientes.md) | Bitácora de decisiones y preguntas abiertas (actualizar en cada sesión) |
