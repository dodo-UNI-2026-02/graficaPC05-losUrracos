"""Titulares de la tele, portadas de los diarios chicha y lo que el chisme le hace al famoso (el tigre)."""
import random

from .datos import DIARIO_CERO, FAMOSOS, LUGARES

# {a} = el famoso, {b} = el otro famoso, {c} = lo que vende el carrito, {lugar} = dónde
PLANTILLAS = {
    ("pareja", "suave"): ["{a} y {b} conversan en {lugar}", "{a} saluda a {b}", "{a} y {b}: ¿solo amigos?"],
    ("pareja", "picante"): ["¡{a} y {b} muy juntitos!", "¡{A} EN ATRACA CON {B}!", "¡Pescamos a {a} con {b}!"],
    ("pareja", "bomba"): ["¡{A} Y {B} SE CASAN EN SECRETO!", "¡{A} ESPERA GEMELOS CON {B}!",
                          "¡{A} DEJA TODO POR {B}!"],
    ("carrito", "suave"): ["{a} se toma un {c} como cualquier vecino", "{a} apoya al carrito de {c}"],
    ("carrito", "picante"): ["¡{A} LE HACE EL FEO AL {C}!", "¡{A} DICE QUE EL {C} ES COMIDA DE POBRES!"],
    ("carrito", "bomba"): ["¡{A} SE FUE SIN PAGAR EL {C}!", "¡{A} LE DEBE 3 MESES AL CASERO DEL {C}!"],
    ("perro", "suave"): ["A {a} le encantan los perritos", "{a} acaricia a Firulais"],
    ("perro", "picante"): ["¡{A} TIENE NUEVO ENGREÍDO!", "¡{A} ADOPTA PERRITO PARA LAS CÁMARAS!"],
    ("perro", "bomba"): ["¡{A} TIENE A SU PERRO MUERTO DE HAMBRE!", "¡{A} ABANDONA A SU PERRITO EN LA CALLE!"],
    ("chicas", "suave"): ["{a} saluda a unas fans en {lugar}", "{a} se toma fotos con unas fans"],
    ("chicas", "picante"): ["¡{A} RODEADO DE BELLEZAS!", "¡{A}, EL PICAFLOR DE {LUGAR}!"],
    ("chicas", "bomba"): ["¡{A} TIENE UN HARÉN EN {LUGAR}!", "¡{A} LE SACA LA VUELTA CON CINCO!"],
    ("musculosos", "suave"): ["{a} conversa con unos deportistas", "{a} pasea cerca del gimnasio"],
    ("musculosos", "picante"): ["¡{A} Y SUS MUSCULOSOS!", "¡{A} NO PIERDE EL TIEMPO EN {LUGAR}!"],
    ("musculosos", "bomba"): ["¡{A} DEJA A SU PAREJA POR UN FISICOCULTURISTA!", "¡{A} SE CASA CON SU ENTRENADOR!"],
    ("solo", "suave"): ["{a} pasea por {lugar}", "{a} camina tranquilo"],
    ("solo", "picante"): ["¡{A} SOLO Y TRISTE EN {LUGAR}!", "¡{A} DE JUERGA SIN AVISAR!"],
    ("solo", "bomba"): ["¡{A} SE RETIRA PARA VENDER CEVICHE!", "¡{A} ABDUCIDO EN {LUGAR}!"],
    ("aburrida", "suave"): ["Un día tranquilo en el barrio", "Las palomas de la plaza"],
    ("aburrida", "picante"): ["¡Señor misterioso camina por la vereda!"],
    ("aburrida", "bomba"): ["¡OVNI SOBRE LA CEVICHERÍA!"],
}

PORTADAS_CHICHA = {
    "pareja": ["¡LOS AMPAYARON!", "¡AMOR DE BARRIO!", "¡CHAPA TU CHOCLO!"],
    "carrito": ["¡QUÉ TAL PITUCO!", "¡NI EL EMOLIENTE SE SALVA!"],
    "perro": ["¡GUAU, QUÉ ROCHE!", "¡FIRULAIS HABLA!"],
    "chicas": ["¡EL PICAFLOR!", "¡QUÉ TAL GILERO!"],
    "musculosos": ["¡PURO MÚSCULO!", "¡SE FUE AL GYM!"],
    "solo": ["¡SOLITO SU ALMA!", "¡QUÉ PENA, PE!"],
    "aburrida": ["¡NO PASÓ NADA!", "¡PURO RELLENO!"],
}

# El tigre: lo que le pasa al famoso cuando la tele, el diario y la calle repiten tu chisme exagerado
TIGRE = {
    ("pareja", "picante"): "Su pareja ya no le cree nada.",
    ("pareja", "bomba"): "Su pareja terminó con la relación. Y todo era mentira.",
    ("carrito", "picante"): "El casero ya no le quiere vender.",
    ("carrito", "bomba"): "Le hicieron funa en TikTok y nadie le vende en el barrio.",
    ("perro", "picante"): "Ahora le piden fotos con perritos a todas horas.",
    ("perro", "bomba"): "Los animalistas protestan en la puerta de su casa.",
    ("chicas", "picante"): "Su pareja le revisa el celular.",
    ("chicas", "bomba"): "Su pareja lo botó de la casa.",
    ("musculosos", "picante"): "Su pareja ya no la deja ir al gimnasio.",
    ("musculosos", "bomba"): "Su pareja la dejó y ella lloró en vivo.",
    ("solo", "picante"): "Sus fans le mandan mensajes de pésame.",
    ("solo", "bomba"): "Tuvo que salir a desmentir que se retira.",
}

DIARIOS = [DIARIO_CERO.upper(), "TROMBA", "EL POPULACHO"]

REACCIONES = {
    "alta": ["¡AMPAAAY!", "¡Uyuyuy!", "¡Asu mare!", "¡Lo sabía!", "¡Qué tal roche!", "¡Habla, causa!"],
    "media": ["¡Ajá!", "¿En serio?", "Mmm...", "¡Chismeee!", "¡Ya era hora!"],
    "baja": ["*bostezo*", "Cambia de canal", "¿Y?", "Zzz...", "Ponle la novela"],
}


def _clave(foto):
    return foto.situacion if foto.tipo == "chisme" else "aburrida"


def _nombres(foto):
    fs = foto.famosos
    a = FAMOSOS[fs[0]].nombre if fs else "Alguien"
    b = FAMOSOS[fs[1]].nombre if len(fs) > 1 else ""
    c = foto.otro if foto.situacion == "carrito" and foto.otro else "emoliente"
    lugar = LUGARES[foto.lugar].nombre if foto.lugar else "la calle"
    return dict(a=a, b=b, c=c, A=a.upper(), B=b.upper(), C=c.upper(), lugar=lugar, LUGAR=lugar.upper())


def titular(foto, tono, rng=random):
    plantilla = rng.choice(PLANTILLAS[(_clave(foto), tono)])
    return plantilla.format(**_nombres(foto))


def portada(foto, rng=random):
    """(diario, texto grande, bajada) para la portada del día siguiente."""
    n = _nombres(foto)
    clave = _clave(foto)
    bajadas = {"pareja": f"{n['a']} y {n['b']} pescados en {n['lugar']}",
               "carrito": f"{n['a']} y el carrito de {n['c']}: el barrio opina",
               "perro": f"{n['a']} y Firulais: ¿qué hay detrás?",
               "chicas": f"{n['a']} muy bien acompañado en {n['lugar']}",
               "musculosos": f"{n['a']} muy bien acompañada en {n['lugar']}",
               "solo": f"{n['a']} anda solito por {n['lugar']}"}
    bajada = bajadas.get(clave, "El urraco se durmió en su chamba")
    return rng.choice(DIARIOS), rng.choice(PORTADAS_CHICHA[clave]), bajada


def tigre(foto, tono):
    """Lo que el chisme le hizo al famoso, o None si fue la verdad (o no había famoso)."""
    if foto is None or foto.tipo != "chisme" or tono == "suave":
        return None
    return TIGRE[(foto.situacion, tono)]


def reacciones(ganancia, rng=random, n=6):
    nivel = "alta" if ganancia >= 6 else ("media" if ganancia >= 2 else "baja")
    return [rng.choice(REACCIONES[nivel]) for _ in range(n)]
