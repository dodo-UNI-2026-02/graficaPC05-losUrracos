"""Constantes del juego: pantalla, tiempos y balance. Todo lo ajustable está aquí."""
import os

# Arte: "packs" = assets descargados sin modificar (assets/packs/), "codigo" = todo dibujado por código.
# Se elige con `python main.py --codigo` o con la variable de entorno AMPAY_ARTE.
ARTE = os.environ.get("AMPAY_ARTE", "packs")
# Tamaño del cuerpo de una persona (lo que cuenta para la foto y para poner globos y nombres encima)
CUERPO_W, CUERPO_H = (14, 34) if ARTE == "packs" else (12, 24)

# Pantalla: se dibuja en una superficie pequeña y se escala (pixel art)
ANCHO, ALTO = 640, 360
ESCALA = 2                      # ventana de 1280x720
ALTO_CALLE = 300                # debajo va la franja del HUD
FPS = 60

# Partida
DIAS = 3                        # un mapa distinto por día
DURACION_DIA = 46.0             # segundos de calle por día
FOTOS_POR_DIA = 3
META_RATING = 40.0              # puntos para ganar al final del último día
MAX_DENUNCIAS = 2               # 2 cartas notariales = carceleta
RIESGO_DENUNCIA = 100           # cuando la barra de riesgo llega aquí cae una carta notarial

# Hora del día: t va de 0 (tarde) a 1 (noche cerrada)
INICIO_NOCHE = 0.5

# Visor (ancho, alto) por nivel de zoom (rueda del mouse)
ZOOMS = [(124, 84), (100, 68), (78, 52)]

# Qué tanto pica cada chisme según lo que el famoso tiene al lado (0..1)
SITUACIONES = {
    "pareja": 0.9,              # otro famoso
    "chicas": 1.0,              # un famoso junto al grupito de chicas
    "musculosos": 1.0,          # una famosa junto al grupito de musculosos
    "carrito": 0.95,            # junto a un carrito ambulante
    "perro": 0.95,              # junto a Firulais
    "solo": 0.3,                # nada al lado
}
RADIO_SITUACION = 34            # qué tan cerca tiene que estar la cosa para que cuente

# Titulares: cuánto rating da y cuánto riesgo trae (tres seguidos INVENTADO = carceleta)
TONOS = {
    #            mult   riesgo
    "suave":   (1.0,    0),     # LA VERDAD
    "picante": (1.6,   30),     # EXAGERADO
    "bomba":   (2.3,   70),     # INVENTADO
}
NOMBRE_TONO = {"suave": "LA VERDAD", "picante": "EXAGERADO", "bomba": "INVENTADO"}

# Rating
RATING_ABURRIDO = -2.0          # foto aburrida o día sin foto
UMBRAL_ABURRIDO = 12            # jugosidad por debajo de esto aburre
MULT_ROBADA = 0.5               # Peluchón y Yiyí ya lo grabaron

# Temas del curso dentro del juego (solo visuales)
CALIDAD_WHATSAPP = 70           # Sem05: calidad JPEG del primer reenvío (baja 4 en cada reenvío)
