"""Los tres mapas del juego: uno por día, muy distintos entre sí (lógica pura, sin pygame).

Todos siguen la misma plantilla para que la simulación no cambie: arriba 3 locales con puerta, al medio la pista
(o el camino) por donde cruza el vehículo, y abajo 3 espacios abiertos: el puesto de diarios, la zona con la
pantalla gigante (donde la gente se entera del chisme) y un tercer lugar.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Mapa:
    id: str
    nombre: str
    lema: str
    lugares: tuple              # ids de datos.LUGARES
    dia: tuple                  # a dónde va la gente de tarde
    noche: tuple                # ...y de noche
    romanticos: tuple           # donde puede ser la cita secreta
    diarios: str                # puesto de diarios (2.ª repetición del chisme)
    pantalla: tuple             # la tele/pantalla gigante: quien pasa cerca se entera
    vehiculo: str               # "combi", "cuatrimoto" o "combi_navidad"
    carritos: tuple             # (tipo, x_desde, x_hasta, y): carritos ambulantes (máx. 2: no saturar)
    especiales: tuple           # especiales que pueden tocar en este mapa (se eligen al azar)


MAPAS = [
    Mapa("barrio", "El barrio", "Hotel, disco y cevichería: aquí empezó todo",
         ("hotel", "disco", "estadio", "quiosco", "plaza", "cevicheria"),
         dia=("estadio", "cevicheria", "plaza", "quiosco", "plaza"),
         noche=("disco", "hotel", "cevicheria", "disco"),
         romanticos=("hotel", "cevicheria"), diarios="quiosco", pantalla=(365, 250), vehiculo="combi",
         carritos=(("emoliente", 170, 250, 214), ("anticuchos", 470, 600, 214)),
         especiales=("chabeca", "bozo", "rivales")),
    Mapa("playa", "La playa", "Sol, arena y famosos en ropa de baño",
         ("club", "sunset", "condominio", "canillita", "sombrillas", "orilla"),
         dia=("sombrillas", "orilla", "canillita", "condominio", "sombrillas"),
         noche=("sunset", "club", "orilla", "sunset"),
         romanticos=("club", "orilla"), diarios="canillita", pantalla=(365, 238), vehiculo="cuatrimoto",
         carritos=(("helados", 160, 260, 212), ("emoliente", 460, 600, 212)),
         especiales=("bozo", "rivales", "chabeca")),
    Mapa("navidad", "Nochebuena en el centro", "Luces, panetones y el último chisme del año",
         ("hostal", "chifa", "galeria", "puesto", "arbol", "feria"),
         dia=("galeria", "feria", "arbol", "puesto", "galeria"),
         noche=("chifa", "hostal", "arbol", "feria"),
         romanticos=("hostal", "chifa"), diarios="puesto", pantalla=(365, 250), vehiculo="combi_navidad",
         carritos=(("emoliente", 170, 250, 214), ("salchipapas", 460, 600, 214)),
         especiales=("rivales", "chabeca", "bozo")),
]


def mapa_del_dia(dia):
    return MAPAS[max(0, min(len(MAPAS), dia) - 1)]
