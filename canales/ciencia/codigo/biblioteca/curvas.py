"""Curvas de easing del canal. Regla de la biblia (§8): nunca lineal, nunca
temblón; ease-in-out con un ligero rebote (overshoot) en las llegadas."""
import math


def recorta(t):
    return 0.0 if t < 0 else 1.0 if t > 1 else t


def suave(t):
    """ease-in-out (smootherstep)."""
    t = recorta(t)
    return t * t * t * (t * (t * 6 - 15) + 10)


def entra(t):
    """ease-in cúbico (para salidas)."""
    t = recorta(t)
    return t * t * t


def sale(t):
    """ease-out cúbico."""
    t = recorta(t)
    return 1 - (1 - t) ** 3


def rebote(t, s=1.70158):
    """ease-out-back: llega con un ligero overshoot."""
    t = recorta(t)
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def pop(t):
    """Escala de entrada de texto: 0 -> 110 % -> 100 % (biblia §9).
    t en [0,1]: 0-0.6 sube a 1.10, 0.6-1 se asienta en 1.0."""
    t = recorta(t)
    if t < 0.6:
        return 1.10 * sale(t / 0.6)
    return 1.10 - 0.10 * suave((t - 0.6) / 0.4)


def tramo(x, a, b):
    """Progreso 0..1 de x entre a y b (sin easing)."""
    if b == a:
        return 1.0 if x >= b else 0.0
    return recorta((x - a) / (b - a))


def latido(fase_beat, fuerza=0.03):
    """Pulso en cada beat (2-4 % de escala, biblia §8). fase_beat = beats
    transcurridos (float). Sube al instante en el beat y decae suave."""
    f = fase_beat - math.floor(fase_beat)
    return 1.0 + fuerza * math.exp(-f * 7.0)


def lerp(a, b, t):
    return a + (b - a) * t
