"""Filtros de imagen sobre las fotos, con numpy (lo de procesamiento de imágenes del curso).

Las funciones `*_arr` trabajan con arreglos (alto, ancho, 3) uint8 y no necesitan pygame (se pueden testear);
las otras convierten desde y hacia `pygame.Surface`.
"""
import numpy as np


def tv_arr(a, semilla=0):
    """Look de tele de señal abierta: grano, líneas de barrido, corrimiento de color y viñeta."""
    f = a.astype(np.float32)
    h, w, _ = f.shape
    f += np.random.default_rng(semilla).normal(0, 12, f.shape)
    f[::2] *= 0.8
    f[..., 0] = np.roll(f[..., 0], 1, axis=1)
    f[..., 2] = np.roll(f[..., 2], -1, axis=1)
    yy, xx = np.mgrid[0:h, 0:w]
    vin = 1 - 0.5 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    f *= np.clip(vin, 0.25, 1)[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)


def periodico_arr(a, semilla=0):
    """Diario chicha a color: colores chillones, pocas tintas, trama de imprenta, registro corrido y papel crema."""
    f = a.astype(np.float32)
    g = f @ np.array([0.299, 0.587, 0.114], np.float32)
    f = g[..., None] + (f - g[..., None]) * 1.5               # más saturado
    f = np.clip((f - 128) * 1.3 + 136, 0, 255)                 # más contraste
    niveles = 4                                                # pocas tintas por canal (posterizado)
    f = np.round(f / 255 * (niveles - 1)) / (niveles - 1) * 255
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w]
    f[(xx + yy) % 3 == 0] *= 0.82                              # trama diagonal de la imprenta
    f[:, 1:, 0] = f[:, :-1, 0].copy()                          # el rojo sale corrido 1 px (mal registro)
    f *= np.array([250, 240, 214], np.float32) / 255           # el papel no es blanco: es crema
    return np.clip(f, 0, 255).astype(np.uint8)


def gris_arr(a, contraste=1.2):
    """Escala de grises con un poco más de contraste (foto vieja de diario, sin tramado)."""
    g = a.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    g = np.clip((g - 128) * contraste + 128, 0, 255)
    return np.repeat(g[..., None], 3, axis=2).astype(np.uint8)


def noche_arr(a, cantidad):
    """Oscurece y azula la escena (cantidad 0..1)."""
    tinte = np.array([0.33, 0.36, 0.62], np.float32)
    mult = 1 - cantidad * (1 - tinte)
    return np.clip(a.astype(np.float32) * mult, 0, 255).astype(np.uint8)


def miniatura_arr(a, factor):
    """Agranda con vecino más cercano (pixel art)."""
    return np.repeat(np.repeat(a, factor, axis=0), factor, axis=1)


# --------------------------------------------------------------- Semana 3: similitud de histogramas
def histograma_arr(a, bins=8):
    """Histograma de color 3D (bins x bins x bins) normalizado: suma 1."""
    q = (a.astype(np.int32) * bins) // 256
    idx = (q[..., 0] * bins + q[..., 1]) * bins + q[..., 2]
    h = np.bincount(idx.ravel(), minlength=bins ** 3).astype(np.float64)
    return h / max(1.0, h.sum())


def similitud_hist(h1, h2):
    """Intersección de histogramas (Swain y Ballard): 1 = idénticos, 0 = nada en común."""
    return float(np.minimum(h1, h2).sum())


# --------------------------------------------------------------- Semanas 2 y 5: YCbCr y JPEG
def a_ycbcr(a):
    f = a.astype(np.float64)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    return np.stack([y, cb, cr], axis=-1)


def a_rgb(ycc):
    y, cb, cr = ycc[..., 0], ycc[..., 1] - 128, ycc[..., 2] - 128
    r = y + 1.402 * cr
    g = y - 0.344136 * cb - 0.714136 * cr
    b = y + 1.772 * cb
    return np.clip(np.stack([r, g, b], axis=-1), 0, 255).round().astype(np.uint8)


# Tabla de cuantización de luminancia del estándar JPEG (Anexo K)
Q_LUMA = np.array([
    [16, 11, 10, 16, 24, 40, 51, 61], [12, 12, 14, 19, 26, 58, 60, 55],
    [14, 13, 16, 24, 40, 57, 69, 56], [14, 17, 22, 29, 51, 87, 80, 62],
    [18, 22, 37, 56, 68, 109, 103, 77], [24, 35, 55, 64, 81, 104, 113, 92],
    [49, 64, 78, 87, 103, 121, 120, 101], [72, 92, 95, 98, 112, 100, 103, 99]], np.float64)
Q_CROMA = np.array([
    [17, 18, 24, 47, 99, 99, 99, 99], [18, 21, 26, 66, 99, 99, 99, 99],
    [24, 26, 56, 99, 99, 99, 99, 99], [47, 66, 99, 99, 99, 99, 99, 99]] + [[99] * 8] * 4, np.float64)


def _matriz_dct(n=8):
    k = np.arange(n)
    c = np.sqrt(2 / n) * np.cos((2 * k[None, :] + 1) * k[:, None] * np.pi / (2 * n))
    c[0] /= np.sqrt(2)
    return c


DCT = _matriz_dct()


def tabla_calidad(q_base, calidad):
    """Escala la tabla como libjpeg: calidad 1 (horrible) .. 100 (casi sin pérdida)."""
    calidad = int(np.clip(calidad, 1, 100))
    s = 5000 / calidad if calidad < 50 else 200 - 2 * calidad
    return np.clip(np.floor((q_base * s + 50) / 100), 1, 255)


def _canal_jpeg(c, tabla):
    """DCT 8x8 -> cuantizar -> descuantizar -> DCT inversa, sobre un canal (ya con relleno a múltiplo de 8)."""
    h, w = c.shape
    bloques = (c - 128).reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3)
    coef = DCT @ bloques @ DCT.T
    coef = np.round(coef / tabla) * tabla
    rec = DCT.T @ coef @ DCT
    return rec.transpose(0, 2, 1, 3).reshape(h, w) + 128


def jpeg_arr(a, calidad=50, submuestreo=True):
    """Comprime y descomprime como JPEG (YCbCr, croma 4:2:0, DCT 8x8 y cuantización). Devuelve RGB uint8."""
    h, w, _ = a.shape
    H, W = -(-h // 16) * 16, -(-w // 16) * 16
    rel = np.pad(a, ((0, H - h), (0, W - w), (0, 0)), mode="edge")
    ycc = a_ycbcr(rel)
    y = _canal_jpeg(ycc[..., 0], tabla_calidad(Q_LUMA, calidad))
    cromas = []
    for i in (1, 2):
        c = ycc[..., i]
        if submuestreo:
            c = c.reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3))
            c = _canal_jpeg(c, tabla_calidad(Q_CROMA, calidad))
            c = np.repeat(np.repeat(c, 2, axis=0), 2, axis=1)
        else:
            c = _canal_jpeg(c, tabla_calidad(Q_CROMA, calidad))
        cromas.append(c)
    return a_rgb(np.stack([y, cromas[0], cromas[1]], axis=-1))[:h, :w]


def reenviar_arr(a, veces, calidad=35):
    """'Foto de foto' por WhatsApp: cada reenvío vuelve a comprimir, con un leve corrimiento de la rejilla."""
    out = a
    for i in range(int(veces)):
        d = i % 3                                       # recortes de borde: la rejilla 8x8 cambia de lugar
        out = jpeg_arr(np.pad(out, ((d, 0), (d, 0), (0, 0)), mode="edge"), max(5, calidad - 4 * i))[d:, d:]
    return out


# --------------------------------------------------------------- Semana 1: ecualización del histograma
def ecualizar_arr(a):
    """Ecualiza el histograma de la luminancia (Y de YCbCr) y conserva el color."""
    ycc = a_ycbcr(a)
    y = np.clip(ycc[..., 0], 0, 255).astype(np.uint8)
    hist = np.bincount(y.ravel(), minlength=256)
    cdf = hist.cumsum()
    cdf_min = cdf[cdf > 0][0]
    total = y.size
    if total == cdf_min:                               # imagen plana: no hay nada que ecualizar
        return a.copy()
    lut = np.clip(np.round((cdf - cdf_min) / (total - cdf_min) * 255), 0, 255)
    ycc[..., 0] = lut[y]
    return a_rgb(ycc)


def histograma_luma(a, bins=32):
    y = a_ycbcr(a)[..., 0]
    h, _ = np.histogram(y, bins=bins, range=(0, 256))
    return h / max(1, h.max())


# --------------------------------------------------------------- versiones para pygame
def _a_arr(surf):
    import pygame
    return pygame.surfarray.array3d(surf).swapaxes(0, 1)


def _a_surf(a):
    import pygame
    return pygame.surfarray.make_surface(np.ascontiguousarray(a.swapaxes(0, 1)))


def tv(surf, semilla=0):
    return _a_surf(tv_arr(_a_arr(surf), semilla))


def periodico(surf, semilla=0):
    return _a_surf(periodico_arr(_a_arr(surf), semilla))


def gris(surf, contraste=1.2):
    return _a_surf(gris_arr(_a_arr(surf), contraste))


def histograma(surf, bins=8):
    return histograma_arr(_a_arr(surf), bins)


def reenviar(surf, veces, calidad=35):
    return _a_surf(reenviar_arr(_a_arr(surf), veces, calidad))


def ecualizar(surf):
    return _a_surf(ecualizar_arr(_a_arr(surf)))


def arreglo(surf):
    return _a_arr(surf)
