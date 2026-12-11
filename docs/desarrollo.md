# Proceso de desarrollo

Resumen de cómo se hizo el juego: arte, sonido y código.

## Arte

Pixel art a 640×360, escalado ×2. Las bases vienen de packs gratuitos (mapas de Kenney, personajes de Szadi art.) y
encima el equipo dibujó y retocó lo propio.

| Herramienta | Qué se hizo | Fuentes |
|---|---|---|
| Piskel / PixelApp | Magoly (hablando y con la boca abierta), Cheila Riojas, la Focacha, Cristian Domingo, grupitos de la playa | `assets_fuente/piskel/` |
| Aseprite | Famosos retocados, el urraco (con y sin chaleco), carritos y combis | `assets_fuente/aseprite/` |
| GIMP | Interfaz: fondos, franja del HUD, botones, rollos, carta y letreros de neón de los locales | `assets_fuente/gimp/` |

| Diseño en PixelApp | Retoque en Aseprite | Interfaz en GIMP |
|---|---|---|
| ![Cheila](../assets_fuente/piskel/jorly/diseno_cheila_pixelapp.png) | ![Urraco](../assets_fuente/aseprite/evidencias/lamina_urraco_contratado.png) | ![Letrero](../assets_fuente/gimp/evidencias/lamina_letrero_disco.png) |

Cada pieza retocada tiene su lámina (antes y después) en la carpeta `evidencias/` de su herramienta.

## Sonido

1. Se buscaron candidatos en Freesound (solo CC0) y Pixabay (sin contenido generado con IA) para cada momento del
   juego: música de la calle y de la edición, efectos y los 6 momentos de los finales.
2. El equipo los escuchó en un probador web y votó un top 3 por momento.
3. El top 1 de cada momento quedó en `juego/assets/sonidos/jhorly/`.

Listas de candidatos y scripts de búsqueda: `assets_fuente/sonido/online/`. Fuentes y licencias:
[CREDITOS.md](../juego/assets/packs/CREDITOS.md).

## Código

- PyGame + numpy, sin motor. El bucle está en `juego/ampay/app.py` y cada pantalla es una escena en `escenas.py`.
- Las reglas (rating, riesgo, denuncias y el tigre) están separadas del dibujo en `partida.py`, para probarlas sin
  ventana.
- `juego/tests/`: pruebas con `unittest`, incluidas partidas completas hasta los 3 finales.
- `juego/herramientas/bot.py`: un bot que juega solo para ajustar el balance y sacar capturas.

## Versiones

| Etapa | Qué cambió |
|---|---|
| Prototipo | Todo dibujado por código, una sola pantalla, muchas mecánicas |
| Versión simple | Menos reglas: el chisme sale de lo que el famoso tiene al lado y 3 titulares |
| Packs y arte propio | Mapas con Kenney, personajes de Szadi, arte del equipo en Piskel, Aseprite y GIMP |
| Historia y finales | 3 días en 3 mapas, Magoly como jefa y 3 finales |
| Sonido | Selección votada de Freesound y Pixabay, música propia para cada final |
