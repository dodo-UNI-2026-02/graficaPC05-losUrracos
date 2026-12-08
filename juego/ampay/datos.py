"""Datos fijos: lugares del barrio, famosos (parodias) y gente del barrio."""
from dataclasses import dataclass, field

# Colores chicha
ROSA = (255, 46, 136)
AMARILLO = (255, 230, 0)
VERDE = (0, 230, 118)
NARANJA = (255, 122, 0)
CIAN = (0, 208, 255)
MORADO = (138, 43, 226)
ROJO = (230, 30, 40)
TINTA = (20, 16, 28)
BLANCO = (250, 246, 236)
PIELES = [(240, 200, 160), (205, 150, 110), (160, 105, 70), (120, 80, 55)]


@dataclass(frozen=True)
class Lugar:
    id: str
    nombre: str
    puerta: tuple          # punto donde se para la gente (en la vereda)
    valor: float           # cuánto "pica" una foto aquí (0..1)
    interior: bool         # si la gente entra y desaparece
    radio: float = 34      # distancia a la puerta para contar como "en el lugar"


LUGARES = {
    "hotel":      Lugar("hotel", "Hotel Pasión", (110, 120), 1.0, True),
    "disco":      Lugar("disco", "Disco La Cumbia", (320, 120), 0.8, True),
    "estadio":    Lugar("estadio", "Estadio", (534, 120), 0.3, True),
    "quiosco":    Lugar("quiosco", "Quiosco Ujú", (88, 216), 0.15, False),
    "plaza":      Lugar("plaza", "Plaza", (300, 262), 0.2, False, 60),
    "cevicheria": Lugar("cevicheria", "Cevichería El Pulpo Loco", (548, 262), 0.5, False, 44),
}


@dataclass(frozen=True)
class Famoso:
    id: str
    nombre: str
    oficio: str
    piel: int
    pelo: tuple
    polo: tuple
    pantalon: tuple
    accesorio: str
    pareja: str | None           # pareja oficial al empezar
    lugares_dia: tuple
    lugares_noche: tuple
    mujer: bool = False


FAMOSOS = {
    "paulin": Famoso("paulin", "Paulin Warrior", "futbolista", 2, (25, 20, 20), (240, 240, 240), (30, 30, 70),
                     "gorra", "brenda", ("estadio", "estadio", "cevicheria"), ("disco", "hotel")),
    "brenda": Famoso("brenda", "Brenda Brillo", "reina de belleza", 0, (240, 210, 90), AMARILLO, (20, 20, 20),
                     "pelo_largo", "paulin", ("cevicheria", "plaza", "quiosco"), ("disco",), True),
    "cristian": Famoso("cristian", "Cristian Domingo", "cumbiambero", 1, (20, 15, 15), (30, 30, 30), (30, 30, 30),
                       "lentes", "yamila", ("plaza", "cevicheria"), ("disco", "disco", "hotel")),
    "yamila": Famoso("yamila", "Yamila Fuego", "salsera", 0, (120, 40, 20), ROSA, (40, 20, 40),
                     "pelo_largo", "cristian", ("cevicheria", "quiosco"), ("disco", "hotel"), True),
    "morsita": Famoso("morsita", "La Morsita", "futbolista", 3, (15, 10, 10), (200, 20, 30), (240, 240, 240),
                      "corte", None, ("estadio",), ("disco", "disco", "hotel")),
    "gato": Famoso("gato", "Gato Habana", "exfutbolista", 1, (80, 60, 40), (60, 120, 200), (200, 190, 160),
                   "corte", None, ("cevicheria", "plaza"), ("hotel", "cevicheria")),
}

CORTOS = {"paulin": "Paulin", "brenda": "Brenda", "cristian": "Cristian", "yamila": "Yamila", "morsita": "Morsita",
          "gato": "Gato"}

# El romance secreto que SÍ existe: se ven cada noche (la Beba Sideral sabe dónde)
ROMANCE_SECRETO = ("gato", "yamila")

FRASES_BEBA = [
    "Esta noche el amor brillará en el {lugar}...",
    "Los astros dicen: {lugar}. Ni más ni menos.",
    "Veo, veo... dos corazones en el {lugar}.",
]

FRASES_COMBI = ["¡Al fondo hay sitio!", "¡Baja, baja, baja!", "¡Habla, sube!", "¡Todo Arequipa, todo Arequipa!"]
FRASES_EMOLIENTE = ["¡Emoliente, caserito!", "¡Con linaza y uña de gato!", "¡Calientito pa' la garganta!"]
FRASES_CHISME = ["¿Ya viste?", "¡Uyuyuy!", "¡Qué roche!", "¡No te creo!", "¡Habla!", "¡Asu mare!"]


@dataclass
class Relaciones:
    """Parejas actuales. Cambian cuando un chisme se vuelve verdad."""
    pareja: dict = field(default_factory=lambda: {f.id: f.pareja for f in FAMOSOS.values()})

    def son_pareja(self, a, b):
        return self.pareja.get(a) == b

    def tiene_pareja(self, a):
        return self.pareja.get(a) is not None

    def juntar(self, a, b):
        """a y b pasan a ser pareja; sus ex quedan solteros. Devuelve la lista de ex."""
        ex = []
        for x in (a, b):
            antes = self.pareja.get(x)
            if antes and antes not in (a, b):
                self.pareja[antes] = None
                ex.append(antes)
        self.pareja[a], self.pareja[b] = b, a
        return ex
