"""Tarjetas de PALABRAS CLAVE para la prueba con narrador (narrado.py).

Con voz, el texto no repite la frase: 1-3 palabras que entran cuando se dicen. Se mantienen
completos el gancho (el primer frame se ve sin sonido) y las tarjetas de números (6 FT / 750 LB y $2).
"""
import textos as TX
import linea_tiempo as L
from biblioteca import curvas as C
from biblioteca import texto as T

W = TX.W
Y = TX.Y_ARRIBA
e = TX.escala_texto

# (beat de entrada, beat de salida, texto, tamaño)
CLAVES = [
    (8.5, 13.75, "SCHOOL AT [AMARILLO:12]", 150),
    (14.5, 19.75, "[AMARILLO:SELF-TAUGHT]", 170),
    (20.5, 27.75, "[ROJO:MAGNETRONS]", 170),
    (23, 27.75, None, 0),          # el subtítulo "THE HEART OF RADAR" (abajo)
    (28.5, 33.75, "ONE DAY...", 160),
    (34.5, 39.75, "[AMARILLO:MELTED]", 190),
    (40.5, 43.75, "[AMARILLO:POPCORN]", 190),
    (48.5, 51.75, "AN [AMARILLO:EGG]", 190),
    (52.5, 55.75, "LEANED IN...", 160),
    (60, 63.5, "EGG ON [AMARILLO:FACE]", 150),
    (65, 69.75, "[CIELO:WATER] DANCES", 160),
    (70.5, 73.75, "[ROJO:HEAT]", 220),
    (74.5, 77.75, "STEAM [ROJO:TRAPPED]", 150),
    (80.5, 85.75, "[AMARILLO:1947]", 230),
    (92.5, 95.75, "[AMARILLO:100+] PATENTS", 150),
    (96.5, 99.75, "HIS [VERDE:REWARD?]", 170),
]


def textos(ctx, B):
    B = B % L.NB
    # gancho: igual que la versión sin voz (se lee sin sonido)
    Bw = B + L.NB if B < L.GANCHO_1_FUERA + 0.25 else B
    T.pon(ctx, "A MELTED\n[AMARILLO:CHOCOLATE BAR]...", 150, W / 2, Y, e(Bw, L.GANCHO_1, L.GANCHO_1_FUERA + L.NB))
    T.pon(ctx, "...GAVE US THE\n[AMARILLO:MICROWAVE]", 150, W / 2, Y, e(B, L.GANCHO_2, L.GANCHO_2_FUERA))
    for b0, b1, txt, tam in CLAVES:
        if txt:
            T.pon(ctx, txt, tam, W / 2, Y, e(B, b0, b1))
    T.pon(ctx, "THE HEART OF [CIELO:RADAR]", 72, W / 2, Y + 130, e(B, 23, 27.75))
    T.pon(ctx, "(OR SO THE STORY GOES)", 58, W / 2, Y + 130, e(B, 36, 39.75))
    s = e(B, L.POPS_TXT, L.POPS_FUERA)
    T.pon(ctx, "[AMARILLO:POP!] [CIELO:POP!] [ROJO:POP!]", 150, W / 2, Y, s * C.latido(B * 2, 0.05))
    T.pon(ctx, "[AMARILLO:BOOM!]", 280, W / 2, Y + 40, e(B, L.BOOM, L.BOOM_FUERA, dur_in=0.6) * C.latido(B, 0.035))
    TX._tarjeta_medida(ctx, B)
    TX._tarjeta_dos(ctx, B)
