# Packs descargados: qué sirve y qué falta (2026-12-10)

Desde el 2026-12-10 los packs completos están en `assets_fuente/terceros/<autor>_<pack>/`, cada uno con su
archivo original, `LICENCIA.txt` y `FUENTE.md` (qué trae y para qué nos sirve), más una copia descomprimida en
`extraido/` (fuera de git). Índice en `assets_fuente/README.md`. Solo las hojas que usa el juego están copiadas en
`juego/assets/packs/`, con sus licencias en `CREDITOS.md`. La licencia de Szadi permite usarlas en el juego; lo que
prohíbe es revender el pack o usarlo en un logo.

- **RPG Urban Pack** de Kenney, licencia CC0 (en el juego).
- **3 Direction NPC Characters** de Szadi art. Permite uso comercial y modificaciones; prohíbe revenderlo y
  usarlo en logos (en el juego).
- **Roguelike Modern City** de Kenney, licencia CC0.
- **Pixel Vehicle Pack** de Kenney, CC0 (bajado el 2026-12-10): 50 vehículos **de lado**, entre ellos van, bus,
  buggy y dos camioncitos de comida (`vendor`, `hotdog`).
- **Roguelike Indoors** de Kenney, CC0 (2026-12-10): muebles de interior de 16×16.
- **2D Pixel Prison Game Assets** de Adarsh S, gratis sin redistribuir (2026-12-10): puertas de celda con barrotes,
  cama y muros, en otro estilo y escala.
- **Dog Sprites** de Shepardskin, CC0 (2026-12-10): perro de lado con caminar, sentarse y ladrar.

Por ahora la presentación usa los assets originales, sin retoques en Aseprite.

La maqueta de la calle se arma con `arte_ia/maqueta_packs.py`, que genera
`arte_ia/maquetas/calle_kenney_x2.png`. El script lee los packs de `arte_ia/packs/` (fuera de git; se arma
descomprimiendo los zips de `assets_fuente/terceros/`).

## Qué trae cada pack

| Pack | Contenido |
|---|---|
| RPG Urban (486 piezas de 16×16) | **Suelo:** vereda gris, plaza beige, pasto y agua con borde (tipo piscina), asfalto con línea discontinua, cruce peatonal y estacionamiento. **Edificios:** techos planos, fachadas de ladrillo rojo y naranja, cornisas, unas 6 ventanas, unas 10 puertas, 2 vitrinas, toldo verde, escaleras y rejas de madera y de malla. **Mobiliario:** postes, semáforos, señales, barreras de obra, bancas, tachos, grifo, buzón, cajas, maceteros y árboles verdes y otoñales. **Vehículos:** taxi, auto rojo y van verde. **Personas:** 6 en 4 direcciones con 3 cuadros, de 9×14 px (cabezonas). |
| Roguelike Modern City (1036 piezas) | Vista cenital (no muestra las fachadas). Lo útil para nosotros: **carritos de comida con sombrilla**, cajas de frutas, paradero de bus, mobiliario urbano y autos. |
| Szadi NPC | 6 cuerpos × 4 versiones de color = **24 personajes**, en cuadros de 32×48 (la figura mide unos 15×35 px). Tienen lado, frente y espalda, con 4 cuadros quieto y 4 caminando. **La ropa es medieval:** túnicas, capas, vestidos largos y un anciano con barba. Paleta oscura con contorno negro. |

## Mapas

Con el RPG Urban se arma la plantilla del juego: 3 locales arriba, la pista al medio y 3 espacios abajo (ver la
maqueta). Lo que falta va en la columna de la derecha y se dibuja en Aseprite con la misma grilla de 16 px y la
misma paleta.

| Mapa | Sale del pack | Falta dibujar |
|---|---|---|
| Barrio | Pista, veredas, cruce, 2 fachadas (hotel y disco), plaza con árboles y bancas, mobiliario, taxi | Letreros (neón del Hotel Pasión, Disco La Cumbia, Cevichería El Pulpo Loco), quiosco de diarios, pantalla gigante, estadio (solo hay pasto y reja: faltan tribuna y arcos), capa de noche (ventanas encendidas y neones) |
| Playa | Pista, vereda, fachadas recoloreadas para el club, la disco y el condominio, y el agua como base del mar | **Arena**, orilla con olas (el agua del pack es de piscina), sombrillas, toallas, palmeras, canillita, letreros y capa de noche |
| Nochebuena | Pista, veredas, fachadas, plaza y mobiliario | Árbol de Navidad, luces y guirnaldas, feria de panetones, quiosco navideño, fachada del chifa (faroles, letrero rojo), Galería Gamarrita, letreros y capa de noche |

**Vehículos:** del pack sirven el taxi y la van como base de la combi, pero hay que dibujar la combi con cobrador, la
combi navideña y la cuatrimoto. **Carritos:** el RPG Urban no tiene ninguno; los de sombrilla del Modern City
sirven de modelo, pero los 4 carritos (emoliente, anticuchos, helados y salchipapas) hay que dibujarlos.

**Con el Pixel Vehicle Pack (2026-12-10)** hay vehículos de lado, como cruzan la calle en el juego: `van_large`
(35×19) o `bus` (45×21) para la combi, `buggy` (23×14) para la cuatrimoto y `vendor` (38×22) o `hotdog` (40×29)
como carritos. Son más chicos que los nuestros (la combi mide 66 px), así que irían escalados ×2. Firulais puede
salir de **Dog Sprites** (de lado, ×1/×2/×4).

### De qué pack saldría cada asset que falta

| Asset | Pack base (`assets_fuente/terceros/`) | Pieza |
|---|---|---|
| Combi y combi navideña | `kenney_pixel_vehicle` | `van_large.png` o `bus.png` |
| Cuatrimoto | `kenney_pixel_vehicle` | `buggy.png` |
| Carritos | `kenney_pixel_vehicle` / `kenney_roguelike_modern_city` | `vendor.png`, `hotdog.png` / carritos con sombrilla |
| Firulais | `shepardskin_perro` | `dog_walkx1.gif`, `dog_sprite_sheetx1.gif` |
| Final «sin chamba» | `kenney_rpg_urban` | Fachada, cruce, semáforo, vitrina con toldo |
| Final «carceleta» | `adarshs_prision` + `kenney_roguelike_indoors` | `celldoor.png`, `bed.png`, muros / muebles |
| Final «contratado» | `kenney_rpg_urban` | Pista, árboles y postes (el Congreso no está en ningún pack) |
| Patrullero (carceleta) | `kenney_pixel_vehicle` | `police.png` |
| Urraco, Magoly | Ninguno | Szadi como cuerpo base del urraco; Magoly propia o la prueba de Jorly |

## Personajes (39 hojas necesarias)

| Grupo | Necesarias | De los packs | Falta |
|---|---|---|---|
| Extras | 6 | Sí: 6 de Kenney o 24 de Szadi | Cambiar la ropa medieval de Szadi por ropa de calle |
| Famosos | 17 | Cuerpos base (12 distintos entre los dos packs) | El rasgo de cada uno (cachos con luces, lentes, lámpara, casco, banda, micro…) y ropa moderna |
| Rivales | 2 | Cuerpo base | Cámara al hombro (Peluchón) y micro (Yiyí) |
| Chicas | 6 | No | Las 3 de calle se pueden adaptar de Szadi; las 3 en bikini se dibujan |
| Musculosos | 6 | No | Todo (bividí, short, cuadro de «sacar músculo») |
| Vendedor de carrito | 1 | Cuerpo base | Pose de empujar |
| Firulais | 1 | No | Todo |

## Escala y estilo (lo que muestra la maqueta)

- **Szadi (~15×35 px)** quedan a la altura de una puerta de Kenney (32 px). Encajan con la calle y se leen mejor que
  los nuestros (~12×24), pero son más grandes. Entran 3–4 personas por local en lugar de 5–6.
- **Kenney (~9×14 px)** son cabezones: van con su propia calle, pero se ven pequeños para un juego de mirar caras y
  sacar fotos.
- **Mezclar los dos packs de personajes desentona.** Szadi tiene una paleta oscura con contorno, y Kenney es claro y
  plano. Hay que elegir uno para todos los personajes.
- Las piezas de Kenney son muy reconocibles: para que no se vea «genérico» hay que recolorearlas con una paleta propia
  y llenarlas de letreros y objetos peruanos.
