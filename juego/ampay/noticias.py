"""Titulares de la tele y portadas de los diarios chicha, armados con plantillas."""
import random

from .datos import FAMOSOS, LUGARES

PLANTILLAS = {
    ("pareja", "suave"): [
        "{a} y {b} conversan en {lugar}",
        "{a} y {b}: ¿solo amigos?",
        "Coincidencia: {a} se cruza con {b}",
    ],
    ("pareja", "picante"): [
        "¡{a} y {b} muy juntitos en {lugar}!",
        "¡{A} EN ATRACA CON {B}!",
        "¡Pescamos a {a} con {b}!",
    ],
    ("pareja", "bomba"): [
        "¡{A} Y {B} SE CASAN EN SECRETO!",
        "¡{A} ESPERA GEMELOS CON {B}!",
        "¡{A} DEJA TODO POR {B}!",
    ],
    ("solo", "suave"): ["{a} pasea por {lugar}", "{a} compra emoliente"],
    ("solo", "picante"): ["¡{a} solo y triste en {lugar}!", "¡{A} DE JUERGA SIN AVISAR!"],
    ("solo", "bomba"): ["¡{A} SE RETIRA PARA VENDER CEVICHE!", "¡{A} ABDUCIDO EN {LUGAR}!"],
    ("beba", "suave"): ["La Beba Sideral comparte su sabiduría"],
    ("beba", "picante"): ["¡La Beba Sideral revela el futuro!"],
    ("beba", "bomba"): ["¡LA BEBA SIDERAL PREDICE EL FIN DEL MUNDO!"],
    ("aburrida", "suave"): ["Un día tranquilo en el barrio", "Las palomas de la plaza"],
    ("aburrida", "picante"): ["¡Señor misterioso camina por la vereda!"],
    ("aburrida", "bomba"): ["¡OVNI SOBRE LA CEVICHERÍA!"],
}

PORTADAS_CHICHA = {
    "infidelidad": ["¡LE SACÓ LA VUELTA!", "¡LO AMPAYARON!", "¡CACHUDO DEL AÑO!"],
    "romance": ["¡AMOR DE BARRIO!", "¡SE QUIEREN!", "¡CHAPA TU CHOCLO!"],
    "reconciliacion": ["¡VOLVIERON!", "¡DONDE HUBO FUEGO...!", "¡SEGUNDAS PARTES!"],
    "oficial": ["¡SIGUEN JUNTITOS!", "¡NADA NUEVO, CAUSA!"],
    "solo": ["¡SOLITO SU ALMA!", "¡QUÉ PENA, PE!"],
    "beba": ["¡SIDERAL!", "¡LO DIJO LA BEBA!"],
    "aburrida": ["¡NO PASÓ NADA!", "¡PURO RELLENO!"],
}

DIARIOS = ["UJÚ!", "TROMBA", "EL POPULACHO"]

REACCIONES = {
    "alta": ["¡AMPAAAY!", "¡Uyuyuy!", "¡Asu mare!", "¡Lo sabía!", "¡Qué tal roche!", "¡Habla, causa!"],
    "media": ["¡Ajá!", "¿En serio?", "Mmm...", "¡Chismeee!", "¡Ya era hora!"],
    "baja": ["*bostezo*", "Cambia de canal", "¿Y?", "Zzz...", "Ponle la novela"],
}


def _nombres(foto):
    fs = foto.famosos
    a = FAMOSOS[fs[0]].nombre if fs else "Alguien"
    b = FAMOSOS[fs[1]].nombre if len(fs) > 1 else ""
    lugar = LUGARES[foto.lugar].nombre if foto.lugar else "la calle"
    return dict(a=a, b=b, A=a.upper(), B=b.upper(), lugar=lugar, LUGAR=lugar.upper())


def titular(foto, tono, rng=random):
    tipo = foto.tipo if foto.tipo != "arruinada" else "aburrida"
    plantilla = rng.choice(PLANTILLAS[(tipo, tono)])
    return plantilla.format(**_nombres(foto))


def portada(foto, rng=random):
    """(diario, texto grande, bajada) para la portada del día siguiente."""
    clave = foto.escandalo if foto.tipo == "pareja" else (foto.tipo if foto.tipo != "arruinada" else "aburrida")
    n = _nombres(foto)
    if foto.tipo == "pareja":
        bajada = f"{n['a']} y {n['b']} pescados en {n['lugar']}"
    elif foto.tipo == "solo":
        bajada = f"{n['a']} anda solito por {n['lugar']}"
    elif foto.tipo == "beba":
        bajada = "La vidente del pueblo lo vio en las estrellas"
    else:
        bajada = "El urraco se durmió en su chamba"
    return rng.choice(DIARIOS), rng.choice(PORTADAS_CHICHA[clave]), bajada


def reacciones(ganancia, rng=random, n=6):
    nivel = "alta" if ganancia >= 6 else ("media" if ganancia >= 2 else "baja")
    return [rng.choice(REACCIONES[nivel]) for _ in range(n)]
