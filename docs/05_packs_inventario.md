# Packs descargados: qué sirve y qué falta (2026-12-10)

Los packs completos se bajaron en `arte_ia/packs/`, que queda fuera de git. Solo las hojas que usa el juego están
copiadas en `juego/assets/packs/`, con sus licencias en `CREDITOS.md`. La licencia de Szadi permite usarlas en el
juego; lo que prohíbe es revender el pack o usarlo en un logo.

- **RPG Urban Pack** de Kenney, licencia CC0. Se bajó de OpenGameArt, porque el enlace de kenney.nl solo funciona
  dentro del navegador.
- **Roguelike Modern City** de Kenney, licencia CC0.
- **3 Direction NPC Characters** de Szadi art. Permite uso comercial y modificaciones; prohíbe revenderlo y
  usarlo en logos.

La maqueta de la calle se arma con `arte_ia/maqueta_packs.py`, que genera
`arte_ia/maquetas/calle_kenney_x2.png`. Las hojas numeradas de piezas están en `arte_ia/packs/hojas/`.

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
