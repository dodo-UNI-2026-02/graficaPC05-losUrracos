"""Constantes del juego: pantalla, tiempos y balance. Todo lo ajustable está aquí."""

# Pantalla: se dibuja en una superficie pequeña y se escala (pixel art)
ANCHO, ALTO = 640, 360
ESCALA = 2                      # ventana de 1280x720
ALTO_CALLE = 300                # debajo va la franja del HUD
FPS = 60

# Partida
DIAS = 3                        # un mapa distinto por día
DURACION_DIA = 46.0             # segundos de calle por día
FOTOS_POR_DIA = 3
META_RATING = 50.0              # puntos para ganar al final del último día
MAX_DENUNCIAS = 2               # 2 cartas notariales = carceleta (con solo 3 emisiones tiene que poder pasar)
RIESGO_DENUNCIA = 100           # cuando la barra de riesgo llega aquí cae una carta notarial

# Hora del día: t va de 0 (tarde) a 1 (noche cerrada)
INICIO_NOCHE = 0.5

# Visor (ancho, alto) por nivel de zoom (rueda del mouse)
ZOOMS = [(124, 84), (100, 68), (78, 52)]

# Titulares: multiplicador de rating y riesgo según la evidencia de la foto
TONOS = {
    #            mult   riesgo si la evidencia es sólida / floja
    "suave":   (1.0,   0, 20),
    "picante": (1.5,   0, 50),
    "bomba":   (2.2,  30, 100),   # una bomba sin pruebas = carta notarial al toque
}

# Rumores ("tres personas hacen un tigre"): TV + diario + calle
CONTAGIADOS_PARA_CALLE = 8
RADIO_CONTAGIO = 20
RADIO_CONTAGIO_CHISMOSA = 34
RADIO_CONTAGIO_VIP = 46          # la Rulitos
PROB_CONTAGIO = 0.9             # por segundo, si están cerca
BONO_PROFECIA = 2.0             # rating extra cuando el chisme se vuelve verdad

# Rating
RATING_ABURRIDO = -2.0          # foto aburrida o día sin foto
UMBRAL_ABURRIDO = 12            # jugosidad por debajo de esto aburre

# Temas del curso dentro del juego
SIMILITUD_REPETIDA = 0.85       # Sem03: intersección de histogramas con la foto de ayer a partir de la cual "ya lo vimos"
MULT_REPETIDA = 0.5             # la foto repetida rinde la mitad
MULT_RETOQUE_NOCHE = 1.15       # Sem01: ecualizar una foto nocturna la hace más vendible
RADIO_CORRILLO = 26             # Sem04: dos chismosos a menos de esto están "conectados"
TAMANO_CORRILLO = 3             # tres personas hacen un tigre: un corrillo de 3 o más...
BONO_CORRILLO = 2               # ...cuenta como 2 contagiados extra para la CALLE
CALIDAD_WHATSAPP = 25           # Sem05: calidad JPEG del primer reenvío (baja en cada reenvío)
MULT_ROBADA = 0.5               # foto de una cita que el programa rival ya pasó
