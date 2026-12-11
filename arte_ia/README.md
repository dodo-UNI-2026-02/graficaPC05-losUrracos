# Arte para Ampay TV con Stable Diffusion y Aseprite

El profesor aprobó usar IA, pero sin resultados genéricos. Por eso este flujo **no parte de un prompt suelto**:
parte del juego que ya existe y de una gráfica popular peruana concreta, y termina en archivos de Aseprite que el
equipo puede retocar a mano.

## El flujo

| Paso | Herramienta | Qué hace | Archivo |
|---|---|---|---|
| 1. Boceto | Python | Exporta los muñecos, carritos, retrato y mapas **desde el código del juego** (pose, colores de cada famoso, ubicación de los locales). | `bocetos.py` → `bocetos/` |
| 2. Estilo | Stable Diffusion | Reinterpreta cada boceto (img2img) con el prompt del estilo. La composición sigue al juego y el estilo lo pone SD. | `generar.py` → `pruebas/sd/` |
| 3. Limpieza | Python + Aseprite | Quita el fondo y las manchas sueltas, reduce al tamaño del juego y Aseprite fija la **paleta propia del estilo**, el tramado y el contorno. Guarda un `.aseprite` editable. | `postprocesar.py`, `aseprite/paletizar.lua` → `pruebas/assets/` |
| 4. Elegir | Python | Prepara una maqueta de la calle con cada estilo y láminas que comparan las distintas versiones de cada pieza. | `hoja.py` → `pruebas/<tanda>/hojas/`; `comparar.py` → `comparacion/` |
| 5. Mano | Equipo | Retoque en Aseprite: caras, animación de caminar (9 cuadros), detalles. | `.aseprite` |

Los textos (nombres, titulares, logo) **no los hace la IA**: se escriben con las fuentes del juego.

## Por qué no sale genérico

- **El boceto es nuestro:** la silueta, la pose y los colores salen del juego, no de lo que SD «suele» dibujar.
- **Cada estilo copia una gráfica popular peruana concreta** (cartel chicha, retablo ayacuchano, portada de diario
  chicha), no «pixel art» ni «cartoon».
- **Paleta cerrada por estilo** (14–18 colores, en `estilos.json`): todo lo que sale de SD se reduce a esos colores en
  Aseprite, así que todos los assets del estilo combinan y no tienen el brillo típico de la IA.
- **Retoque a mano al final** en Aseprite.

## Los 4 estilos de la prueba

Están en `estilos.json` (prompt, negativos, paleta y posproceso de cada uno):

| Estilo | Idea |
|---|---|
| A · Cartel chicha | Afiches flúor de conciertos de cumbia: tinta neón sobre negro, contorno grueso. |
| B · Retablo ayacuchano | Figuritas de pasta pintadas, cabezonas, flores; el barrio como un retablo. |
| C · Portada de diario chicha | Papel periódico, trama de puntos y colores corridos de imprenta (en fondos e interfaz). |
| D · Pixel cumbia | La evolución del estilo actual: pixel art con paleta propia (chicha + gris de neblina limeña), con la LoRA Pixel Art XL. |

## Instalación (PC Linux con AMD RX 5500 XT, 8 GB)

- **Stable Diffusion:** `stable-diffusion.cpp` versión Vulkan (no necesita CUDA ni ROCm) en
  `/mnt/datos1TB/Programas/IA/sdcpp/`, con SDXL base 1.0, el VAE fp16-fix y la LoRA Pixel Art XL en
  `/mnt/datos1TB/Programas/IA/modelos/`. Unos 2–2,5 min por imagen.
- **Aseprite 1.3.18** (Steam, nativo de Linux) en `/mnt/datos1TB/SteamLibrary/steamapps/common/Aseprite/aseprite`.
- Python: el `.venv` de `AmpayTV/` (pygame-ce, numpy, pillow).
- Otras rutas: variables `AMPAY_IA` y `ASEPRITE`.

## Uso

```bash
cd PC5/AmpayTV/arte_ia
../.venv/bin/python bocetos.py
../.venv/bin/python generar.py                               # todos (≈75 min)
../.venv/bin/python generar.py --estilos B_retablo --activos magoly --semillas 3
../.venv/bin/python postprocesar.py
../.venv/bin/python hoja.py
../.venv/bin/python comparar.py      # láminas por asset en comparacion/ (código vs. v1, v2, v3... por estilo)
```

`generar.py` no repite una imagen que ya existe: para otra versión, usa otra semilla (`--semilla0`).
