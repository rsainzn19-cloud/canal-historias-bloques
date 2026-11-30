"""Tarjetas en ESPAÑOL para la versión narrada en español (narrado.py idioma:es).

Mismos beats que textos_narrado.py. Sin signos de apertura (¿ ¡): el colaborador los quitó (2026-11-29). Unidades métricas en la tarjeta de medidas (1,8 m y 340 kg).
"""
import textos as TX
import linea_tiempo as L
from biblioteca import curvas as C
from biblioteca import texto as T
from biblioteca.paleta import PAPEL

W = TX.W
Y = TX.Y_ARRIBA
e = TX.escala_texto

# (beat de entrada, beat de salida, texto, tamaño)
CLAVES = [
    (8.5, 13.75, "SIN ESCUELA A LOS [AMARILLO:12]", 130),
    (14.5, 19.75, "[AMARILLO:AUTODIDACTA]", 170),
    (20.5, 27.75, "[ROJO:MAGNETRONES]", 160),
    (28.5, 33.75, "UN DÍA...", 170),
    (34.5, 39.75, "[AMARILLO:DERRETIDO]", 180),
    (40.5, 43.75, "[AMARILLO:PALOMITAS]", 180),
    (48.5, 51.75, "UN [AMARILLO:HUEVO]", 190),
    (52.5, 55.75, "SE ASOMA...", 170),
    (60, 63.5, "HUEVO EN LA [AMARILLO:CARA]", 140),
    (65, 69.75, "EL [CIELO:AGUA] BAILA", 160),
    (70.5, 73.75, "[ROJO:CALOR]", 220),
    (74.5, 77.75, "VAPOR [ROJO:ATRAPADO]", 150),
    (80.5, 85.75, "[AMARILLO:1947]", 230),
    (92.5, 95.75, "[AMARILLO:100+] PATENTES", 140),
    (96.5, 99.75, "SU [VERDE:PREMIO?]", 170),
]


def _tarjeta_medida(ctx, B):
    yc = 360
    s = TX._tarjeta(ctx, B, L.MEDIDA, L.MEDIDA_FUERA, yc, 480)
    if s <= 0:
        return
    T.pon(ctx, "CASI", 60, W / 2, yc - 175 * s, s, color=PAPEL)
    T.pon(ctx, "[AMARILLO:1,8 M] DE ALTO", 120, W / 2, yc - 85 * s, s)
    s2 = e(B, L.PESO, L.MEDIDA_FUERA)
    if s2 > 0:
        kg = [115, 230, 340][min(2, int(max(0, B - L.PESO) * 2))]     # cuenta en corcheas: 115, 230, 340
        T.pon(ctx, f"[ROJO:{kg} KG]", 120, W / 2, yc + 55 * s, s2 * C.latido(B, 0.02))
        T.pon(ctx, "UNAS 750 LIBRAS", 52, W / 2, yc + 160 * s, e(B, L.PESO + 1, L.MEDIDA_FUERA))


def _tarjeta_dos(ctx, B):
    yc = 300
    s = TX._tarjeta(ctx, B, L.DOS, L.DOS_FUERA, yc, 400)
    if s <= 0:
        return
    T.pon(ctx, "[VERDE:$2]", 250, W / 2, yc - 40 * s, s * C.latido(B, 0.035))
    T.pon(ctx, "EL BONO DE SIEMPRE DE RAYTHEON POR PATENTE", 46, W / 2, yc + 140 * s, e(B, L.DOS_SUB, L.DOS_FUERA))


def textos(ctx, B):
    B = B % L.NB
    # gancho: entra al final del bucle y se queda hasta el beat 4 (se lee sin sonido)
    Bw = B + L.NB if B < L.GANCHO_1_FUERA + 0.25 else B
    T.pon(ctx, "UN CHOCOLATE\n[AMARILLO:DERRETIDO...]", 150, W / 2, Y, e(Bw, L.GANCHO_1, L.GANCHO_1_FUERA + L.NB))
    T.pon(ctx, "...NOS DIO EL\n[AMARILLO:MICROONDAS]", 150, W / 2, Y, e(B, L.GANCHO_2, L.GANCHO_2_FUERA))
    for b0, b1, txt, tam in CLAVES:
        T.pon(ctx, txt, tam, W / 2, Y, e(B, b0, b1))
    T.pon(ctx, "EL CORAZÓN DEL [CIELO:RADAR]", 72, W / 2, Y + 130, e(B, 23, 27.75))
    T.pon(ctx, "(O ESO DICE LA LEYENDA)", 58, W / 2, Y + 130, e(B, 36, 39.75))
    s = e(B, L.POPS_TXT, L.POPS_FUERA)
    T.pon(ctx, "[AMARILLO:POP!] [CIELO:POP!] [ROJO:POP!]", 140, W / 2, Y, s * C.latido(B * 2, 0.05))
    T.pon(ctx, "[AMARILLO:BUM!]", 280, W / 2, Y + 40, e(B, L.BOOM, L.BOOM_FUERA, dur_in=0.6) * C.latido(B, 0.035))
    _tarjeta_medida(ctx, B)
    _tarjeta_dos(ctx, B)
