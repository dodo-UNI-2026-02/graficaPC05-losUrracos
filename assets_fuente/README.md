# assets_fuente: originales y archivos de trabajo (el juego no lee esta carpeta)

El juego solo carga lo que está en `juego/assets/`. Aquí van los originales de terceros y los archivos
de trabajo de Aseprite y Piskel.

```
assets_fuente/
├── terceros/<autor>_<pack>/     un pack por carpeta, sin tocar
│   ├── <archivo original>.zip   el zip o rar tal como se bajó
│   ├── LICENCIA.txt             la licencia del autor
│   ├── FUENTE.md                enlace, fecha, huella SHA-256, qué trae y para qué nos sirve
│   └── extraido/                el pack descomprimido para mirarlo (fuera de git)
├── piskel/jorly/                lo que hizo Jorly en Piskel (zips originales y PNG: Magoly, Focacha, Cristian, Cheila)
├── gimp/
│   ├── interfaz/                .xcf con capas y PNG de la interfaz (logo, fondos, HUD, botón, letreros del mapa)
│   ├── evidencias/              láminas con cada capa exportada por GIMP
│   └── scripts/                 interfaz.py (corre dentro de GIMP), hacer_interfaz.py, laminas_gimp.py, capturas_gimp.ps1
└── aseprite/
    ├── famosos/ magoly/ vehiculos/ carritos/   .aseprite (capa «1 base» + capa «2 retoque») y PNG base/resultado
    ├── evidencias/              láminas con las capas, el resultado y la paleta de cada .aseprite
    └── scripts/                 cómo se generan (ver abajo)
```

Para rehacer todo, desde la raíz del repo y en este orden:

```
python assets_fuente/aseprite/scripts/famosos.py        # hojas de famosos (y copia la de Cheila tal cual)
python assets_fuente/aseprite/scripts/magoly.py         # 4 caras de Magoly
python assets_fuente/aseprite/scripts/objetos.py        # combis, carretillas y urraco
python assets_fuente/aseprite/scripts/armar_aseprite.py # .aseprite con capas (usa Aseprite por línea de comandos)
python assets_fuente/aseprite/scripts/laminas.py        # láminas de evidencia
powershell -File assets_fuente/aseprite/scripts/capturas_aseprite.ps1   # capturas de la ventana de Aseprite
python assets_fuente/gimp/scripts/hacer_interfaz.py     # interfaz en GIMP 3 (D:\GIMP) y copia al juego
python assets_fuente/gimp/scripts/laminas_gimp.py       # láminas de evidencia de la interfaz
powershell -File assets_fuente/gimp/scripts/capturas_gimp.ps1           # capturas de la ventana de GIMP
```

Cada script copia su resultado a `juego/assets/aseprite/`.

## Packs descargados

| Carpeta | Pack | Licencia | Original en el repo | En el juego hoy |
|---|---|---|---|---|
| `kenney_rpg_urban/` | RPG Urban Pack | CC0 | Sí | Sí (los 3 mapas) |
| `szadi_npc/` | 3 Direction NPC Characters | Propia, sin reventa | **No** | Sí (todos los personajes) |
| `kenney_roguelike_modern_city/` | Roguelike Modern City | CC0 | Sí | No |
| `kenney_pixel_vehicle/` | Pixel Vehicle Pack | CC0 | Sí | Sí (cuatrimoto; la combi parte de `van_large`) |
| `kenney_roguelike_indoors/` | Roguelike Indoors | CC0 | Sí | No |
| `adarshs_prision/` | 2D Pixel Prison Game Assets | Gratis, sin redistribuir | **No** | No |
| `shepardskin_perro/` | Dog Sprites | CC0 | Sí | No |
| `karsiori_arboles_navidad/` | FREE Pixel Art Christmas Trees Pack – Animated | CC0 | Sí | Sí (árbol de la plaza en Nochebuena) |
| `kenney_interface_sounds/` | Interface Sounds | CC0 | Sí | Sí (clic y error) |
| `kenney_music_jingles/` | Music Jingles | CC0 | Sí | Sí (jingle del día y el «sale mal») |
| `oga_retro_synth_sfx/` | 50 CC0 retro / synth SFX | CC0 | Sí | No (candidatos) |
| `oga_camara/` | Camera y CameraShudder | CC0 | Sí | Sí (obturador) |
| `oga_compra/` | Purchasing Sound Effect | CC0 | Sí | Sí (sube el rating) |
| `oga_musica/` | Tropical Loop, Funky House y 028 | CC0 | Sí | Sí (música de la calle y de la edición) |
| `bigsoundbank_bocina/` | Horn #3 | CC0 | Sí | Sí (bocina de la combi) |

**Sonidos:** `sonido/armar_sonidos.py` copia al juego los elegidos (diccionario `ELEGIDOS`) y
`sonido/armar_probador.py` arma `sonido/probador.html` para escuchar todos los candidatos y comparar.

Pendiente para el final, solo si hace falta: **Pocket Beach** (sebbyspoons, 2,24 USD) para la playa.

## Reglas

1. **Los originales no se editan.** Para retocar algo se copia a `aseprite/`, se trabaja ahí y se exporta el PNG a
   `juego/assets/aseprite/` (el juego lo prefiere al del pack si existe, ver `packs._ruta()`).
2. **Al bajar un pack nuevo:** carpeta `terceros/<autor>_<pack>/` con el archivo original, su `LICENCIA.txt` y un
   `FUENTE.md` como los de los demás. Agregarlo a la tabla de arriba y a `juego/assets/packs/CREDITOS.md` cuando el
   juego lo use.
3. **Si la licencia no permite redistribuir el original**, el zip o rar va al `.gitignore`. En el repo queda su
   `FUENTE.md` con el enlace y la huella para volver a bajarlo.
4. **Nombres:** en minúsculas y con guion bajo, sin tildes, ñ ni espacios (salvo el nombre original del archivo
   descargado, que se deja tal cual para poder comparar la huella).
