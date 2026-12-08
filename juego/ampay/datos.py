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
    nocturno: bool = False  # pica mucho más de noche (hotel, disco...)
    corto: str = ""         # nombre corto para el Ampayómetro


def _L(id, nombre, puerta, valor, interior, radio=34, nocturno=False, corto=""):
    return Lugar(id, nombre, puerta, valor, interior, radio, nocturno, corto or id)


# Los lugares de los tres mapas (cada mapa usa los suyos: ver mapas.py). Misma plantilla en los tres:
# arriba 3 locales con puerta (y=120), abajo 3 espacios abiertos (puesto de diarios, zona con pantalla y otro).
LUGARES = {l.id: l for l in (
    # Día 1 · El barrio
    _L("hotel", "Hotel Pasión", (110, 120), 1.0, True, nocturno=True),
    _L("disco", "Disco La Cumbia", (320, 120), 0.8, True, nocturno=True),
    _L("estadio", "Estadio", (534, 120), 0.3, True),
    _L("quiosco", "Quiosco Ujú", (88, 216), 0.15, False),
    _L("plaza", "Plaza", (300, 262), 0.2, False, 60),
    _L("cevicheria", "Cevichería El Pulpo Loco", (548, 262), 0.5, False, 44, corto="cevichería"),
    # Día 2 · La playa
    _L("club", "Club de Playa Los Pitucos", (110, 120), 1.0, True, nocturno=True, corto="club"),
    _L("sunset", "Disco Sunset", (320, 120), 0.8, True, nocturno=True, corto="sunset"),
    _L("condominio", "Condominio Las Brisas", (534, 120), 0.5, True, corto="condominio"),
    _L("canillita", "Canillita de la playa", (88, 216), 0.15, False, corto="canillita"),
    _L("sombrillas", "Sombrillas", (300, 252), 0.35, False, 60),
    _L("orilla", "La orilla", (548, 262), 0.45, False, 50),
    # Día 3 · Nochebuena en el centro
    _L("hostal", "Hostal Noche Buena", (110, 120), 1.0, True, nocturno=True, corto="hostal"),
    _L("chifa", "Chifa Dragón Feliz", (320, 120), 0.8, True, nocturno=True, corto="chifa"),
    _L("galeria", "Galería Gamarrita", (534, 120), 0.3, True, corto="galería"),
    _L("puesto", "Quiosco navideño", (88, 216), 0.15, False, corto="quiosco"),
    _L("arbol", "Árbol de Navidad", (300, 262), 0.4, False, 60, corto="árbol"),
    _L("feria", "Feria de panetones", (548, 262), 0.5, False, 44, corto="feria"),
)}


@dataclass(frozen=True)
class Famoso:
    id: str
    nombre: str
    corto: str
    oficio: str
    piel: int
    pelo: tuple
    polo: tuple
    pantalon: tuple
    accs: tuple                  # accesorios que se dibujan (ver sprites.dibujar_persona)
    pareja: str | None = None    # pareja oficial al empezar
    mujer: bool = False
    vel: float = 38
    solo_noche: bool = False     # no sale hasta que oscurece
    frases: tuple = ()           # lo que dice de vez en cuando
    habilidad: str = ""          # se explica en la presentación del día


NEGRO_PELO = (20, 15, 15)
RUBIO = (240, 210, 90)

# Famosos que pueden salir en un ampay (parodias con nombres cambiados)
FAMOSOS = {f.id: f for f in (
    Famoso("paulin", "Paulin Warrior", "Paulin", "futbolista", 2, (25, 20, 20), (240, 240, 240), (30, 30, 70),
           ("gorra",), "brenda"),
    Famoso("brenda", "Brenda Brillo", "Brenda", "reina de belleza", 0, RUBIO, AMARILLO, (20, 20, 20),
           ("pelo_largo",), "paulin", True),
    Famoso("cristian", "Cristian Domingo", "Cristian", "cumbiambero", 1, NEGRO_PELO, (30, 30, 30), (30, 30, 30),
           ("lentes",), "yamila"),
    Famoso("yamila", "Yamila Fuego", "Yamila", "salsera", 0, (120, 40, 20), ROSA, (40, 20, 40),
           ("pelo_largo",), "cristian", True),
    Famoso("morsita", "La Morsita", "Morsita", "futbolista", 3, (15, 10, 10), (200, 20, 30), (240, 240, 240),
           ("corte",)),
    Famoso("gato", "Gato Habana", "Gato", "exfutbolista", 1, (80, 60, 40), (60, 120, 200), (200, 190, 160),
           ("corte",)),
    Famoso("cuerwen", "Cuerwen el Cachudo", "Cuerwen", "cantante despechado", 0, (90, 60, 30), (200, 30, 40),
           (40, 40, 60), ("cachos",), frases=("Snif...", "¿Por qué a mí?", "Feliz Navidad... para otros",
                                              "Yo la quería..."),
           habilidad="Le fueron infiel: los cachos se le prenden cerca de una cita de verdad."),
    Famoso("pancera", "La Pancera", "Pancera", "modelo", 1, (40, 25, 20), (230, 170, 60), (30, 20, 20),
           ("pelo_largo", "manchas", "lentes"), mujer=True, vel=62, frases=("¡Grrr!", "¡Sin fotos, cariño!"),
           habilidad="Es la más rápida del barrio: anticípala con la cámara."),
    Famoso("blanca", "La Blanca de Chucuchito", "Blanca", "socialité", 0, (250, 245, 220), (250, 250, 250),
           (200, 180, 200), ("pelo_largo", "cartera"), mujer=True, frases=("¿Y mi cartera?", "Ay, los futbolistas..."),
           habilidad="Siempre anda cerca de los futbolistas."),
    Famoso("focacha", "La Focacha Farfulla", "Focacha", "futbolista", 2, NEGRO_PELO, (240, 240, 240), (200, 20, 30),
           ("corte", "franja"), solo_noche=True, frases=("¡Arf, arf!", "¡A la juerga!"),
           habilidad="Solo sale de noche, a la juerga."),
    Famoso("aladino", "Cristian Caverna", "Caverna", "futbolista y cantante", 2, NEGRO_PELO, (130, 60, 200),
           (40, 40, 60), ("corte", "lampara"), "lopera", frases=("¡Ábrete, sésamo!", "♪ Cumbia ♪"),
           habilidad="Se aparece «por arte de magia» en otro lugar."),
    Famoso("carlota", "Carlota", "Carlota", "conductora", 1, (50, 25, 15), (0, 190, 200), (30, 30, 50),
           ("pelo_largo", "micro"), mujer=True, frases=("¡Ese Cristian me las paga!", "¡Al aire en 3, 2, 1!"),
           habilidad="Ex de Cristian Domingo: si los pescas juntos, ¡reconciliación!"),
    Famoso("cheila", "Cheila Riojas", "Cheila", "modelo y conductora", 0, RUBIO, (255, 255, 255), (255, 46, 136),
           ("pelo_largo", "celular"), mujer=True, frases=("¡Selfie!", "¡Hola, mi gente bella!", "¿Salgo bien?"),
           habilidad="Siempre se está tomando selfies: se queda quieta un rato."),
    Famoso("lopera", "Pamela Lopera", "Lopera", "tiktoker", 1, (60, 30, 20), (255, 120, 180), (40, 30, 60),
           ("pelo_largo", "celular"), "aladino", True, frases=("¡Estoy en vivo!", "¡Denle like!"),
           habilidad="Transmite en vivo: su chisme arranca con 2 vecinos contagiados."),
    Famoso("senito", "La Señito Valcalcetín", "Señito", "diva de la tele", 0, (250, 230, 150), (240, 220, 255),
           (240, 220, 255), ("pelo_largo", "brillos"), mujer=True, frases=("¡Hola, mi gente!", "¡Qué lindo!"),
           habilidad="La intocable: con titular BOMBA el riesgo es doble."),
    Famoso("heart", "Mario Heart", "Mario", "piloto", 1, (50, 35, 25), (240, 240, 240), (30, 30, 30),
           ("casco", "corazon"), vel=52, frases=("¡Brrrum!", "¡Pole position!")),
    Famoso("susy", "Susy Diez", "Susy", "excongresista", 1, (90, 30, 20), (255, 60, 140), (255, 60, 140),
           ("pelo_largo", "banda"), mujer=True,
           frases=("¡Vote por mí, que soy la diez!", "¡Yo no fui, fue mi otro yo!", "¡Tengo cuerpo de miss!"),
           habilidad="Suelta frases absurdas; siempre da algo de rating."),
)}

# Personajes que no salen en ampays: hacen algo en el mapa
ESPECIALES = {f.id: f for f in (
    Famoso("garreca", "El Tigre Garreca", "Tigre", "exentrenador", 0, (230, 230, 230), (60, 60, 70), (60, 60, 70),
           ("bigote",), frases=("¡Tres personas hacen un tigre!",),
           habilidad="Aparece cuando se arma un corrillo."),
    Famoso("bozo", "Laura Bozo", "Laura", "conductora", 0, (200, 120, 40), (200, 40, 40), (40, 40, 40),
           ("esponjado", "micro"), mujer=True, vel=30, frases=("¡QUE PASE EL DESGRACIADO!", "¡Basta, basta!"),
           habilidad="Grita y espanta a las parejas que se están saludando."),
    Famoso("chabeca", "La Chola Chabeca", "Chabeca", "animadora", 1, NEGRO_PELO, (255, 140, 0), (200, 30, 120),
           ("trenzas", "pollera"), mujer=True, vel=24, frases=("¡Concurso, concurso!", "¡Acérquense, caseritos!"),
           habilidad="Arma un concurso y junta a la gente: ideal para corrillos."),
    Famoso("peluchon", "Peluchón", "Peluchón", "conductor rival", 0, (40, 30, 20), (40, 40, 90), (40, 40, 90),
           ("brillo", "camara"), vel=40, frases=("¡Exclusiva nuestra!",),
           habilidad="Con Yiyí, el programa rival: si llegan antes a una cita, te roban la exclusiva."),
    Famoso("yiyi", "Yiyí", "Yiyí", "conductora rival", 0, (90, 50, 30), (240, 240, 240), (40, 40, 90),
           ("pelo_largo", "micro"), mujer=True, vel=40, frases=("¡Lo vimos primero!",)),
    Famoso("rulitos", "Yanet la Rulitos", "Rulitos", "chismosa VIP", 1, (30, 20, 20), (255, 230, 0), (60, 30, 80),
           ("rulos",), mujer=True, vel=26, frases=("¡Ay, no sabes!", "¡Me contaron!", "¡Chismeee!"),
           habilidad="La chismosa más contagiosa del barrio."),
)}

PERSONAJES = {**FAMOSOS, **ESPECIALES}
CORTOS = {f.id: f.corto for f in PERSONAJES.values()}

# El romance secreto que SÍ existe: se ven cada noche (la Beba Sideral sabe dónde)
ROMANCE_SECRETO = ("gato", "yamila")
FAMOSOS_POR_MAPA = 6            # incluye siempre al romance secreto

FRASES_BEBA = [
    "Esta noche el amor brillará en el {lugar}...",
    "Los astros dicen: {lugar}. Ni más ni menos.",
    "Veo, veo... dos corazones en el {lugar}.",
]

FRASES_COMBI = ["¡Al fondo hay sitio!", "¡Baja, baja, baja!", "¡Habla, sube!", "¡Todo Arequipa, todo Arequipa!"]
FRASES_CARRITO = {
    "emoliente": ["¡Emoliente, caserito!", "¡Con linaza y uña de gato!", "¡Calientito pa' la garganta!"],
    "anticuchos": ["¡Anticuchos, anticuchos!", "¡Con su papita y su choclo!", "¡Pruebe, casero!"],
    "helados": ["¡Heladooos!", "¡Lúcuma, fresa, chocolate!", "¡Pa'l calor, caserita!"],
    "salchipapas": ["¡Salchipapa, salchipapa!", "¡Con todas las cremas!", "¡Pancho, pancho!"],
}
FRASES_EMOLIENTE = FRASES_CARRITO["emoliente"]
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
