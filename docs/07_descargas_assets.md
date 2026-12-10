# Descarga de los assets usados

Los zips originales de los dos packs que usa el juego están en `assets_descargados/`. También se pueden bajar
desde los enlaces de abajo. El juego no necesita los zips: ya trae las hojas que usa en `juego/assets/packs/`. Los
zips sirven para tener el pack completo, con todas sus piezas y los PSD, para el trabajo en Aseprite.

| Pack | Zip en `assets_descargados/` | Tamaño | Licencia |
|---|---|---|---|
| RPG Urban Pack (Kenney) | `kenney_rpg_urban_pack.zip` | 300 KB | CC0 1.0 (dominio público) |
| 3 Direction NPC Characters (Szadi art.) | `szadi_3_direction_npc_characters.zip` | 566 KB | Uso personal y comercial, con modificaciones; prohibido revenderlo o usarlo en logos |

## 1. RPG Urban Pack (mapas)

- **Página oficial:** https://kenney.nl/assets/rpg-urban-pack
  - Clic en «Download» y después en «Continue without donating...».
- **Descarga directa (copia en OpenGameArt, el mismo zip):** https://opengameart.org/sites/default/files/kenney_RPGurbanPack.zip
  - Página: https://opengameart.org/content/rpg-urban-pack
- **Lo que usa el juego:** `Tilemap/tilemap_packed.png` (486 piezas de 16×16, en una grilla de 27 columnas sin
  separación). El zip también trae cada pieza suelta en `Tiles/`.

## 2. 3 Direction NPC Characters (personajes)

- **Página oficial:** https://szadiart.itch.io/3-direction-npc-characters
  - Clic en «Download Now», después en «No thanks, just take me to the downloads» y al final en «Download» junto a
    `NPC_Characters_v1.0.zip`.
  - Es «nombre tu precio»: se puede bajar gratis o dejar un aporte.
  - itch.io genera el enlace al momento, así que no hay enlace directo fijo.
- **Lo que usa el juego:** las 6 hojas PNG (`Female1`, `Female2`, `Male1` a `Male4`).
  - Cada cuadro mide 32×48: 4 cuadros quieto y 4 caminando, en 3 direcciones (lado, frente y espalda) × 4
    versiones de color.
  - El zip trae además los PSD por capas (`_PSD/`), útiles para editar en Aseprite.

## Comprobar que el zip es el mismo

Huella SHA-256 de los zips de `assets_descargados/`, para compararla con un zip bajado de nuevo
(`sha256sum archivo.zip` en Linux, `Get-FileHash archivo.zip` en PowerShell):

```
4541d89d639fc7d1e905dd925e55b1c4977a41d983516228db1d57173bb9afaf  kenney_rpg_urban_pack.zip
b228936980a7a069e492fd91f707be495e759dc3fd90b73422d3dc8c6d0c4865  szadi_3_direction_npc_characters.zip
```

## Sobre el repo público

Los dos zips están subidos a `assets_descargados/` solo para esta tarea. Con Kenney no hay problema, porque es CC0.
La licencia de Szadi permite usar sus sprites en el juego, pero subir el zip original a un repo público es
redistribuir el pack completo. Por eso, después de la presentación el repo se pasará a privado.
