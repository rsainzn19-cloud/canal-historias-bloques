"""Línea de tiempo única del vídeo 'rayo' (imagen + sonido leen esto).

120 BPM, 4/4, 24 compases = 96 beats = 48,0 s. La menor. Acordes Am F C G
(uno por compás, en ciclo): el compás 24 (G) resuelve en Am del compás 1 = el
punto de bucle.
A 120 BPM un segundo = 2 beats, así la cuenta "1, 2, 3" del trueno cae en el
pulso y el trueno llega a los 3 s reales (≈ 1 km).

Todas las posiciones están en beats desde 0 y caen en la rejilla de corcheas.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from biblioteca.tiempo import Ritmo  # noqa: E402
from biblioteca.audio.perfiles import penta  # noqa: E402

R = Ritmo(bpm=120, compases=24, tpc=4, fps=30, tonalidad="La menor",
          acordes=["Am", "F", "C", "G"])

# Notas del acorde (para los pops de texto: nota aguda del acorde del compás)
NOTA_ACORDE = {"Am": 76, "F": 77, "C": 79, "G": 74}

# ---------------- momentos clave (beats) ----------------
GOLPE_1 = 0          # rayo + gancho (en pantalla desde el final del bucle)
SUB_5X = 4           # "~5× ITS SURFACE" + sol
GANCHO_FUERA = 8
TITULO = 8
TITULO_FUERA = 14
ZOOM_ENTRA = (8, 16)          # zoom a través de la nube
INTERIOR = (16, 38)
FLECHAS = 16                  # aire que sube (se dibuja 16-18)
ETQ_AIRE = 17
CRISTALES = [20, 20.5, 21, 21.5]
GRAUPEL = [22, 22.5, 23, 23.5]
ETQ_HIELO = 20
ETQ_GRAUPEL = 22
CHOQUES = [24, 25, 26, 27]
ETQ_CHOCAN = 24
CARGA_MAS = [28, 29, 30, 31]
CARGA_MENOS = [28.5, 29.5, 30.5, 31.5]
ETQ_CARGA = 28
SUBE_HIELO = 32
BAJA_GRAUPEL = 34
FUERA_INT = 36
ZOOM_SALE = (38, 41)
SUELO_MAS = [40, 40.5, 41, 41.5]
ETQ_SUELO = 40
SUBIDA_1 = (42, 48)           # la carga crece: tono que sube
VOLTIOS = 44                  # tarjeta "UP TO 1 BILLION VOLTS" (cuenta 44-46)
LIDER = [48 + k * 0.5 for k in range(8)]   # líder escalonado, un paso por corchea
SERPENTINA = 51
GOLPE_2 = 52                  # golpe de retorno
PARPADEO = [53, 53.5]
TEMP = 54                     # "~50,000°F" (cuenta 54-56)
TEMP_C = 56
ZOOM_CANAL = (60, 64)
AIRE = (64, 80)
CALOR = [64, 64.5, 65, 65.5, 66]    # anillos de aire que se calientan
ETQ_CALOR = 64
ESTALLIDO = 68
ETQ_ESTALLA = 68
GIRO_1 = 72                   # "THAT BLAST IS"
GIRO_2 = 74                   # "THUNDER!"  (pico musical)
FUERA_AIRE = 78
EXT_FINAL = 80
DESTELLO = 80                 # rayo lejano + "SEE A FLASH? COUNT!"
CUENTA = [82, 84, 86]         # 1 s, 2 s, 3 s
TRUENO_LLEGA = 86
REGLA_KM = 88
REGLA_MILLA = 89
REGLA_FUERA = 92.5
RECARGA_MAS = [92, 93]
RECARGA_MENOS = [92.5, 93.5]
SUBIDA_2 = (92, 96)
GANCHO = 94                   # vuelve el gancho -> bucle

# intensidad musical por compás (0..1): pico en el giro, hueco en la cuenta
INTENSIDAD = [0.85, 0.75, 0.62, 0.62, 0.45, 0.50, 0.62, 0.65, 0.70, 0.70, 0.80, 0.85,
              0.25, 1.00, 0.85, 0.85, 0.82, 0.90, 1.00, 1.00, 0.20, 0.20, 0.45, 0.55]

# melodía del pico (beat, midi, duración en beats), compases 19-20 (C, G)
MELODIA_PICO = [(72, 76, 0.5), (72.5, 79, 0.5), (73, 76, 0.5), (73.5, 72, 0.5), (74, 74, 1),
                (75, 76, 1), (76, 74, 0.5), (76.5, 71, 0.5), (77, 74, 0.5), (77.5, 79, 0.5),
                (78, 81, 2)]


def _pop(b, vel=0.45):
    c = int(b // 4)
    R.evento(b, "pop", midi=NOTA_ACORDE[R.acorde(c)], vel=vel)


def construir():
    R.eventos.clear()
    # --- sonificación ---
    R.evento(GOLPE_1, "golpe", fuerza=1.0)
    _pop(SUB_5X); _pop(TITULO)
    R.evento(ETQ_AIRE, "nota", midi=penta(0), vel=0.35)
    for k, b in enumerate(CRISTALES):          # hielo: notas que suben (ligero, arriba)
        R.evento(b, "nota", midi=penta(2 + k), vel=0.45)
    for k, b in enumerate(GRAUPEL):            # graupel: notas que bajan (pesado, abajo)
        R.evento(b, "nota", midi=penta(-1 - k), vel=0.5)
    _pop(ETQ_HIELO); _pop(ETQ_GRAUPEL)
    for k, b in enumerate(CHOQUES):            # cada choque = un 'tink' agudo
        R.evento(b, "nota", midi=penta(7 + (k % 2)), vel=0.6)
    _pop(ETQ_CHOCAN, 0.35)
    for k, b in enumerate(CARGA_MAS):          # carga + = notas agudas que suben
        R.evento(b, "nota", midi=penta(5 + k), vel=0.5)
    for k, b in enumerate(CARGA_MENOS):        # carga − = notas graves que bajan
        R.evento(b, "nota", midi=penta(-2 - k), vel=0.55)
    _pop(ETQ_CARGA, 0.35)
    _pop(SUBE_HIELO); _pop(BAJA_GRAUPEL)
    for k, b in enumerate(SUELO_MAS):          # el suelo se carga: notas que suben
        R.evento(b, "nota", midi=penta(0 + k), vel=0.45)
    _pop(ETQ_SUELO, 0.35)
    R.evento(SUBIDA_1[0], "subida", beats=SUBIDA_1[1] - SUBIDA_1[0], desde=57, hasta=81)
    _pop(VOLTIOS)
    for k in range(5):                         # cuenta de voltios
        R.evento(VOLTIOS + k * 0.5, "tic", vel=0.25)
    _pop(LIDER[0], 0.3)
    for k, b in enumerate(LIDER):              # líder escalonado: notas que bajan
        R.evento(b, "nota", midi=penta(9 - k), vel=0.4 + 0.03 * k)
    R.evento(SERPENTINA, "nota", midi=penta(0), vel=0.4)
    R.evento(GOLPE_2, "golpe", fuerza=1.0)
    for b in PARPADEO:
        R.evento(b, "nota", midi=penta(10), vel=0.3)
    _pop(TEMP)
    for k in range(5):
        R.evento(TEMP + k * 0.5, "tic", vel=0.25)
    _pop(TEMP_C, 0.3)
    for k, b in enumerate(CALOR):              # calor = el tono sube deprisa
        R.evento(b, "nota", midi=penta(5 + 2 * k), vel=0.4 + 0.05 * k)
    _pop(ETQ_CALOR, 0.3)
    R.evento(ESTALLIDO, "golpe", fuerza=0.55)
    R.evento(GIRO_1, "trueno", dur=3.0, fuerza=0.7)
    _pop(GIRO_1)
    R.evento(GIRO_2, "golpe", fuerza=0.7)
    R.evento(DESTELLO, "nota", midi=penta(12), vel=0.45)   # la luz llega YA (agudo, sin golpe)
    _pop(DESTELLO, 0.3)
    for b in CUENTA:
        R.evento(b, "tic", vel=0.8)
    R.evento(TRUENO_LLEGA, "trueno", dur=4.0, fuerza=1.0)  # el sonido llega 3 s después
    _pop(REGLA_KM); _pop(REGLA_MILLA, 0.35)
    for k, b in enumerate(RECARGA_MAS):
        R.evento(b, "nota", midi=penta(3 + 2 * k), vel=0.4)
    for k, b in enumerate(RECARGA_MENOS):
        R.evento(b, "nota", midi=penta(-2 - k), vel=0.45)
    R.evento(SUBIDA_2[0], "subida", beats=SUBIDA_2[1] - SUBIDA_2[0], desde=57, hasta=76)
    _pop(GANCHO, 0.5)
    return R


construir()
