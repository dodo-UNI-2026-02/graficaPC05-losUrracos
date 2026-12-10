# Descarga de los assets

Desde el 2026-12-10 cada pack está en su carpeta `assets_fuente/terceros/<autor>_<pack>/`, con el archivo original,
`LICENCIA.txt` y `FUENTE.md`. El `FUENTE.md` tiene el enlace, la fecha, la huella SHA-256, qué trae y para qué nos
sirve. El índice está en `assets_fuente/README.md`. El juego no necesita estos archivos: las hojas que usa están en
`juego/assets/packs/`.

| Carpeta | Pack | Licencia | Original en el repo |
|---|---|---|---|
| `kenney_rpg_urban/` | RPG Urban Pack | CC0 | Sí |
| `szadi_npc/` | 3 Direction NPC Characters | Propia, sin reventa | No (`.gitignore`) |
| `kenney_roguelike_modern_city/` | Roguelike Modern City | CC0 | Sí |
| `kenney_pixel_vehicle/` | Pixel Vehicle Pack | CC0 | Sí |
| `kenney_roguelike_indoors/` | Roguelike Indoors | CC0 | Sí |
| `adarshs_prision/` | 2D Pixel Prison Game Assets | Gratis, sin redistribuir | No (`.gitignore`) |
| `shepardskin_perro/` | Dog Sprites | CC0 | Sí |

## Cómo se bajan

- **Kenney** (kenney.nl): «Download» y después «Continue without donating...». El enlace que genera solo funciona
  en el navegador que lo pidió; con `curl` devuelve una página HTML en lugar del zip.
  - Para el RPG Urban hay copia directa en OpenGameArt:
    https://opengameart.org/sites/default/files/kenney_RPGurbanPack.zip
- **itch.io** (Szadi, Adarsh S): «Download Now», «No thanks, just take me to the downloads» y «Download» junto al
  archivo. Son «nombra tu precio»: se pueden bajar gratis o dejar un aporte. itch.io genera el enlace al momento,
  así que no hay enlace directo fijo.
- **OpenGameArt** (Shepardskin): enlace al archivo en la sección «File(s)» de la página.
- El `.rar` de Adarsh S se abre con WinRAR (`C:\Program Files\WinRAR\UnRAR.exe x archivo.rar destino\`).

En Edge las descargas pueden quedar como «Sin confirmar NNN.crdownload» hasta que se aceptan en la ventana de
descargas.

## Comprobar que un archivo es el mismo

Comparar la huella SHA-256 con la de su `FUENTE.md` (`Get-FileHash archivo.zip` en PowerShell,
`sha256sum archivo.zip` en Linux).

## Sobre el repo público

Los originales de Kenney y Shepardskin son CC0, así que pueden estar en el repo. Los de Szadi y Adarsh S no permiten
redistribuir el archivo original: quedan solo en local y están en el `.gitignore`. El zip de Szadi estuvo subido en
`assets_descargados/` hasta el 2026-12-10; sigue en el historial de git, por eso el repo se pasará a privado
después de la presentación.

## Pendiente (solo si hace falta, al final)

- **Pocket Beach** (sebbyspoons, https://sebbyspoons.itch.io/pocket-beach): 2,24 USD. Trae arena, agua animada,
  palmeras, sombrillas y perezosas en vista desde arriba, 16×16. No permite redistribuir el original.
- Descartados: el tileset de playa de segart (es para juegos de lado), LimeZu gratis (solo uso privado) y
  Market Stalls (hecho con IA).
