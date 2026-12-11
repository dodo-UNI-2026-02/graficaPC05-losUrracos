# Ampay TV · El urraco

Juego en PyGame para la PC5 (GameJam) de Computación Gráfica, UNI 2026-2.

**Integrantes:** Hector Espinoza Benavente · Jorly Inga Chavez

**Jugar:** [dodoslime.itch.io/ampay-tv](https://dodoslime.itch.io/ampay-tv) (Windows)

**Videos:** [demo jugada](https://drive.google.com/file/d/14wvoFkKBf5GSy_v3enqFSHWiuTZSb772/view?usp=sharing) · [tráiler](https://www.youtube.com/watch?v=4Uy2qpi1xCc)

Eres un aspirante a urraco del programa *Ampay TV*. Tienes 3 días para llenar la barra de rating fotografiando a
famosos y sacando sus chismes al aire. Mientras más exageras, más rating ganas... y más problemas causas.

![Portada](docs/capturas/portada.png)

## Tres personas hacen un tigre

Cuando un titular EXAGERADO o INVENTADO sale al aire, lo repiten la tele, el diario y la calle. Al día siguiente el
famoso carga con ese chisme: la gente le grita en la cara y su vida cambia, aunque no fuera cierto. Ese problema es
el tigre. LA VERDAD no le hace daño a nadie, pero rinde poco.

| Calle | Al día siguiente |
|---|---|
| ![Calle](docs/capturas/calle.png) | ![El tigre en la calle](docs/capturas/tigre.png) |

## Cómo se juega

Un día dura unos 46 segundos de calle; el juego completo, menos de 5 minutos.

1. **Calle:** mueve la cámara con el mouse y toma hasta 3 fotos de famosos con algo al lado (otro famoso, un
   carrito, un perro, un grupito).
2. **Sala de edición:** elige la foto y uno de los tres titulares.
3. **Al aire:** el chisme sale en la tele y suma rating.

| Titular | Rating | Riesgo | Tigre |
|---|---|---|---|
| LA VERDAD | ×1 | 0 | no |
| EXAGERADO | ×1.6 | +30 | sí |
| INVENTADO | ×2.3 | +70 | sí |

| Edición | Al aire |
|---|---|
| ![Sala de edición](docs/capturas/edicion.png) | ![Al aire](docs/capturas/al_aire.png) |

**Controles:** solo mouse. Clic para tomar la foto, rueda o clic derecho para el zoom, botón «¡AL CANAL!» para
terminar el día. El parlante de la esquina ajusta el volumen.

## Finales

| Contratado | Sin chamba | Carceleta |
|---|---|---|
| ![Contratado](docs/capturas/final_contratado.png) | ![Sin chamba](docs/capturas/final_sin_chamba.png) | ![Carceleta](docs/capturas/final_carceleta.png) |
| Llenas la barra de rating (40 puntos) | No llegas a la meta | Juntas 2 denuncias por difamación |

## Ejecutar

Requiere Python 3.10 o superior.

```powershell
pip install -r requirements.txt
cd juego
python main.py
```

Opciones: `--completa` (pantalla completa) y `--mudo` (empieza sin sonido).

Pruebas: `python -m unittest discover -s tests -t .` desde `juego/`.

## Temas del curso en el juego

| Tema | Dónde aparece | Código |
|---|---|---|
| Filtros por píxel y espacios de color | Look de TV, foto de diario, noche | `filtros.py` |
| Cajas delimitadoras e intersección | Una persona sale en la foto si el 60 % de su caja cae en el visor | `foto.py` |

## Estructura

| Carpeta | Contenido |
|---|---|
| `juego/ampay/` | Código del juego: reglas (`partida.py`), mapa y personajes (`mundo.py`), escenas, filtros y sonido |
| `juego/assets/` | Arte y sonido que usa el juego |
| `juego/tests/` | Pruebas con `unittest` |
| `assets_fuente/` | Fuentes del arte (Aseprite, GIMP, Piskel), packs descargados con su licencia y la selección de sonidos |
| `docs/` | [Proceso de desarrollo](docs/desarrollo.md) y capturas |

## Créditos

Arte del equipo en Piskel, Aseprite y GIMP, sobre packs gratuitos de Kenney, Szadi art., Adarsh S, Shepardskin y
Karsiori. Sonidos de Freesound (CC0) y Pixabay. Detalle y licencias en
[CREDITOS.md](juego/assets/packs/CREDITOS.md).

Los famosos son parodias con el nombre cambiado. Todo es ficción y humor.
