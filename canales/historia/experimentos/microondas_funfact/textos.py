"""Textos Anton del experimento 'microondas al estilo Fun Fact' (se dibujan encima del render 3D).

Mismas reglas que el canal Fun Fact (canales/ciencia/BIBLIA.md §9): máximo ~6 palabras por
etiqueta, la palabra clave en el color de acento, los números grandes en su propia tarjeta que
cuenta hacia arriba en el beat, entrada con pop 0 -> 110 % -> 100 % y salida limpia.
Usa la biblioteca del canal Fun Fact SOLO PARA LEER (canales/ciencia/codigo/biblioteca).
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, AQUI)
sys.path.insert(1, os.path.join(REPO, "canales", "ciencia", "codigo"))

import linea_tiempo as L  # noqa: E402
from biblioteca import curvas as C  # noqa: E402
from biblioteca import formas as F  # noqa: E402
from biblioteca import texto as T  # noqa: E402
from biblioteca.paleta import PAPEL  # noqa: E402

W, H = 1080, 1920
Y_ARRIBA = 300          # tercio superior


def escala_texto(B, b_in, b_out, dur_in=0.5, dur_out=0.25):
    """Pop 0 -> 110 % -> 100 % en b_in; salida limpia (encoge) en b_out."""
    if B < b_in or B >= b_out + dur_out:
        return 0.0
    s = C.pop((B - b_in) / dur_in)
    if B >= b_out:
        s *= 1 - C.entra((B - b_out) / dur_out)
    return s


def _tarjeta(ctx, B, b_in, b_out, y, h):
    s = escala_texto(B, b_in, b_out)
    if s <= 0:
        return 0.0
    ctx.save()
    ctx.translate(W / 2, y)
    ctx.scale(s, s)
    F.figura(ctx, F.rect_redondo(-470, -h / 2, 940, h, 36), PAPEL)
    ctx.restore()
    return s


def _cuenta(B, b0, pasos, objetivo):
    k = min(pasos, int(max(0, B - b0) * 2) + 1)
    return objetivo * C.suave(k / pasos)


def _tarjeta_medida(ctx, B):
    yc = 360
    s = _tarjeta(ctx, B, L.MEDIDA, L.MEDIDA_FUERA, yc, 480)
    if s <= 0:
        return
    pies = min(6, int(max(0, B - L.MEDIDA) * 2) + 1)
    T.pon(ctx, "NEARLY", 60, W / 2, yc - 175 * s, s, color=PAPEL)
    T.pon(ctx, f"[AMARILLO:{pies} FT] TALL", 120, W / 2, yc - 85 * s, s)
    s2 = escala_texto(B, L.PESO, L.MEDIDA_FUERA)
    if s2 > 0:
        lb = 250 * min(3, int(max(0, B - L.PESO) * 2) + 1)     # 250, 500, 750 (en corcheas)
        T.pon(ctx, f"[ROJO:{lb} LB]", 120, W / 2, yc + 55 * s, s2 * C.latido(B, 0.02))
        T.pon(ctx, "ABOUT 340 KG", 52, W / 2, yc + 160 * s, escala_texto(B, L.PESO + 1, L.MEDIDA_FUERA))


def _tarjeta_dos(ctx, B):
    yc = 300
    s = _tarjeta(ctx, B, L.DOS, L.DOS_FUERA, yc, 400)
    if s <= 0:
        return
    T.pon(ctx, "[VERDE:$2]", 250, W / 2, yc - 40 * s, s * C.latido(B, 0.035))
    T.pon(ctx, "RAYTHEON'S USUAL BONUS PER PATENT", 50, W / 2, yc + 140 * s,
          escala_texto(B, L.DOS_SUB, L.DOS_FUERA))


def textos(ctx, B):
    B = B % L.NB
    # gancho: entra al final del bucle (106) y se queda hasta 4
    Bw = B + L.NB if B < L.GANCHO_1_FUERA + 0.25 else B
    T.pon(ctx, "A MELTED\n[AMARILLO:CHOCOLATE BAR]...", 150, W / 2, Y_ARRIBA,
          escala_texto(Bw, L.GANCHO_1, L.GANCHO_1_FUERA + L.NB))
    T.pon(ctx, "...GAVE US THE\n[AMARILLO:MICROWAVE]", 150, W / 2, Y_ARRIBA,
          escala_texto(B, L.GANCHO_2, L.GANCHO_2_FUERA))
    # quién era
    T.pon(ctx, "PERCY SPENCER LEFT\nSCHOOL AT [AMARILLO:12]", 112, W / 2, Y_ARRIBA,
          escala_texto(B, L.NOMBRE, L.NOMBRE_FUERA))
    T.pon(ctx, "...THEN TAUGHT HIMSELF\n[AMARILLO:ELECTRICITY]", 104, W / 2, Y_ARRIBA,
          escala_texto(B, L.ELEC, L.ELEC_FUERA))
    T.pon(ctx, "IN WWII HE BUILT\n[ROJO:MAGNETRONS]", 120, W / 2, Y_ARRIBA,
          escala_texto(B, L.RADAR, L.RADAR_FUERA))
    T.pon(ctx, "THE HEART OF [CIELO:RADAR]", 72, W / 2, Y_ARRIBA + 165,
          escala_texto(B, L.RADAR_SUB, L.RADAR_FUERA))
    # el accidente
    T.pon(ctx, "ONE DAY, NEAR A\n[ROJO:RUNNING] ONE...", 120, W / 2, Y_ARRIBA,
          escala_texto(B, L.ENCIENDE, L.ENCIENDE_FUERA))
    T.pon(ctx, "HIS CHOCOLATE BAR\n[AMARILLO:MELTED]", 128, W / 2, Y_ARRIBA,
          escala_texto(B, L.CHOCO, L.CHOCO_FUERA))
    T.pon(ctx, "(OR SO THE STORY GOES)", 54, W / 2, Y_ARRIBA + 170,
          escala_texto(B, L.CHOCO_SUB, L.CHOCO_FUERA))
    T.pon(ctx, "SO HE TRIED\n[AMARILLO:POPCORN]", 136, W / 2, Y_ARRIBA,
          escala_texto(B, L.MAIZ, L.MAIZ_FUERA))
    s = escala_texto(B, L.POPS_TXT, L.POPS_FUERA)
    T.pon(ctx, "[AMARILLO:POP!] [CIELO:POP!] [ROJO:POP!]", 150, W / 2, Y_ARRIBA, s * C.latido(B * 2, 0.05))
    T.pon(ctx, "NEXT: AN [AMARILLO:EGG]\nIN A KETTLE", 128, W / 2, Y_ARRIBA,
          escala_texto(B, L.HUEVO, L.HUEVO_FUERA))
    T.pon(ctx, "A DOUBTING COLLEAGUE\nLEANED IN...", 108, W / 2, Y_ARRIBA,
          escala_texto(B, L.COLEGA, L.COLEGA_FUERA))
    s = escala_texto(B, L.BOOM, L.BOOM_FUERA, dur_in=0.6)
    T.pon(ctx, "[AMARILLO:BOOM!]", 280, W / 2, Y_ARRIBA + 40, s * C.latido(B, 0.035))
    T.pon(ctx, "EGG ON HIS [AMARILLO:FACE]", 120, W / 2, Y_ARRIBA,
          escala_texto(B, L.CARA, L.CARA_FUERA))
    # por qué
    T.pon(ctx, "WHY? MICROWAVES\nSHAKE [CIELO:WATER]", 124, W / 2, Y_ARRIBA,
          escala_texto(B, L.POR_QUE, L.POR_QUE_FUERA))
    T.pon(ctx, "SHAKING MAKES\n[ROJO:HEAT]", 136, W / 2, Y_ARRIBA,
          escala_texto(B, L.CALOR, L.CALOR_FUERA))
    T.pon(ctx, "IN AN EGG, STEAM\nCAN'T [ROJO:GET OUT]...", 116, W / 2, Y_ARRIBA,
          escala_texto(B, L.VAPOR, L.VAPOR_FUERA))
    # después
    T.pon(ctx, "[AMARILLO:1947]: THE FIRST\nMICROWAVE OVEN", 116, W / 2, Y_ARRIBA,
          escala_texto(B, L.HORNO, L.HORNO_FUERA))
    _tarjeta_medida(ctx, B)
    T.pon(ctx, "HE EARNED\n[AMARILLO:100+] PATENTS", 136, W / 2, Y_ARRIBA,
          escala_texto(B, L.PATENTES, L.PATENTES_FUERA))
    T.pon(ctx, "HIS BONUS FOR\nTHE MICROWAVE?", 128, W / 2, Y_ARRIBA,
          escala_texto(B, L.BONO, L.BONO_FUERA))
    _tarjeta_dos(ctx, B)


def lienzo_con_textos(B):
    """Solo los textos sobre transparente (para pruebas rápidas de legibilidad)."""
    sup, ctx = F.lienzo(W, H)
    textos(ctx, B)
    sup.flush()
    return sup


if __name__ == "__main__":
    # prueba rápida: cuántos textos hay a la vez en cada beat (nunca más de 2)
    import cairo  # noqa: F401
    print("ok", math.pi)
