"""Línea de tiempo única del EXPERIMENTO 'microondas al estilo Fun Fact' (imagen + sonido leen esto).

Experimento local del colaborador (2026-11-28): la historia de Percy Spencer contada con el
estilo 3D texturizado del canal Fun Fact (sin narrador, texto Anton, música en el beat).
No cambia nada de la biblia del canal de historia.

120 BPM, 4/4, 28 compases = 112 beats = 56,0 s. La menor, acordes Am F C G (uno por compás,
en ciclo): el compás 28 (G) resuelve en el Am del compás 1 = el punto de bucle.
Todas las posiciones están en beats desde 0 y caen en la rejilla de corcheas.
Cada cambio de escena cae en el primer beat de un compás (múltiplo de 4).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "canales", "ciencia", "codigo"))

from biblioteca.tiempo import Ritmo  # noqa: E402
from biblioteca.audio.perfiles import penta  # noqa: E402

NB = 112
R = Ritmo(bpm=120, compases=NB // 4, tpc=4, fps=30, tonalidad="La menor",
          acordes=["Am", "F", "C", "G"])

NOTA_ACORDE = {"Am": 76, "F": 77, "C": 79, "G": 74}

# ---------------- escenas (cortes en el primer beat de un compás) ----------------
# (beat_inicio, beat_fin, set, plano)
PLANOS = [
    (0, 8, "Laboratorio", "bolsillo"),        # gancho: el chocolate se derrite en el bolsillo
    (8, 20, "Pueblo", "molino"),              # de niño deja la escuela; aprende electricidad
    (20, 28, "Laboratorio", "general"),       # la Segunda Guerra: magnetrones en masa
    (28, 32, "Laboratorio", "magnetron"),     # junto a un magnetrón encendido
    (32, 40, "Laboratorio", "bolsillo"),      # su chocolate se derrite
    (40, 44, "Laboratorio", "palomitas"),     # prueba con maíz
    (44, 48, "Laboratorio", "tazon"),         # ¡pop, pop, pop!
    (48, 52, "Laboratorio", "tetera"),        # un huevo en una tetera
    (52, 56, "Laboratorio", "colega"),        # el colega escéptico se asoma
    (56, 60, "Laboratorio", "estallido"),     # ¡BUM!
    (60, 64, "Laboratorio", "cara"),          # huevo en la cara -> zoom al huevo
    (64, 80, "Ciencia", "moleculas"),         # por qué: las microondas agitan el agua
    (80, 92, "Laboratorio", "horno"),         # 1947: el primer horno, casi 6 pies, 750 lb
    (92, 96, "Laboratorio", "patentes"),      # más de 100 patentes
    (96, 100, "Laboratorio", "primer_plano"), # ¿su bono por el microondas?
    (100, 104, "Laboratorio", "billete"),     # $2
    (104, 112, "Laboratorio", "bolsillo"),    # vuelve el gancho -> bucle
]

# ---------------- momentos clave (beats) ----------------
GANCHO_1 = 106              # "A MELTED CHOCOLATE BAR..." (entra al final del bucle, se queda hasta 4)
GANCHO_1_FUERA = 4
GANCHO_2 = 4                # "...GAVE US THE MICROWAVE"
GANCHO_2_FUERA = 7.75
GOTEO_GANCHO = 106          # el chocolate gotea en corcheas desde 106 (cruza el bucle)
NOMBRE = 8                  # "PERCY SPENCER LEFT SCHOOL AT 12"
NOMBRE_FUERA = 13.75
NINO_CAMINA = (8.5, 12.5)
ELEC = 14                   # "...AND TAUGHT HIMSELF ELECTRICITY"
ELEC_FUERA = 19.75
VENTANAS = [14.5, 15, 15.5, 16, 16.5, 17]
RADAR = 20                  # "IN WWII HE BUILT MAGNETRONS"
RADAR_SUB = 22              # "THE HEART OF RADAR"
RADAR_FUERA = 27.75
EN_MASA = [20.5, 21, 21.5, 22, 22.5, 23]     # 3 magnetrones por corchea (uno por estante)
ENCIENDE = 28               # "ONE DAY, NEAR A RUNNING MAGNETRON..."
ENCIENDE_FUERA = 33.75
ONDAS = [29, 30, 31, 32, 33]
CHOCO = 34                  # "HIS CHOCOLATE BAR MELTED"
CHOCO_SUB = 35              # "(OR SO THE STORY GOES)"
CHOCO_FUERA = 39.75
GOTEO = 34
MAIZ = 40                   # "SO HE TRIED POPCORN"
MAIZ_FUERA = 43.75
POPS = [44 + k * 0.5 for k in range(8)]      # 8 palomitas, una por corchea
POPS_TXT = 44
POPS_FUERA = 47.75
HUEVO = 48                  # "NEXT: AN EGG IN A KETTLE"
HUEVO_FUERA = 51.75
COLEGA = 52                 # "A DOUBTING COLLEAGUE LEANED IN..."
COLEGA_FUERA = 55.75
COLEGA_CAMINA = (52, 54)
ASOMA = 54
BOOM = 56                   # "BOOM!" (pico musical)
BOOM_FUERA = 59.75
CARA = 60                   # "EGG ON HIS FACE"
CARA_FUERA = 63.5
ZOOM_CARA = (62, 64)
POR_QUE = 64                # "WHY? MICROWAVES SHAKE WATER"
POR_QUE_FUERA = 69.75
ONDAS_CIENCIA = [64.5, 66.5, 68.5]
SACUDE = [65 + k * 0.5 for k in range(10)]   # las moléculas giran de un lado a otro en corcheas
CALOR = 70                  # "SHAKING MAKES HEAT"
CALOR_FUERA = 73.75
VAPOR = 74                  # "IN AN EGG, STEAM CAN'T GET OUT..."
VAPOR_FUERA = 77.75
PRESION = [75, 76, 77]
ROMPE = 78                  # la cáscara revienta
SALE_CIENCIA = (78, 80)
HORNO = 80                  # "1947: THE FIRST MICROWAVE OVEN"
HORNO_FUERA = 85.75
MEDIDA = 86                 # tarjeta "NEARLY 6 FT TALL" + "750 LB"
REGLA = [86 + k * 0.5 for k in range(6)]     # 6 cubos de 1 pie, uno por corchea
PESO = 88.5                 # 750 LB: cuenta 250 -> 500 -> 750 en corcheas y se queda
MEDIDA_FUERA = 91.75
PATENTES = 92               # "HE EARNED 100+ PATENTS"
PATENTES_FUERA = 95.75
HOJAS = [92 + k * 0.5 for k in range(8)]
BONO = 96                   # "HIS BONUS FOR THE MICROWAVE?"
BONO_FUERA = 99.75
DOS = 100                   # "$2"
DOS_SUB = 101
DOS_FUERA = 105.75
MONEDAS = [100, 100.5]      # dos notas = dos dólares

# intensidad musical por compás (0..1): pico en el ¡BUM!, hueco antes del $2
INTENSIDAD = [0.85, 0.80, 0.55, 0.60, 0.62, 0.65, 0.68, 0.70, 0.72, 0.72,
              0.80, 0.85, 0.75, 0.40, 1.00, 1.00, 0.50, 0.55, 0.60, 0.65,
              0.80, 0.80, 0.78, 0.70, 0.20, 0.90, 0.85, 0.85]
assert len(INTENSIDAD) == R.compases

# melodía del pico (beat, midi, duración en beats), compases 15-16 (C, G), tras el ¡BUM!
MELODIA_PICO = [(56, 76, 0.5), (56.5, 79, 0.5), (57, 76, 0.5), (57.5, 72, 0.5), (58, 74, 1),
                (59, 76, 1), (60, 74, 0.5), (60.5, 71, 0.5), (61, 74, 0.5), (61.5, 79, 0.5),
                (62, 81, 2)]


def _pop(b, vel=0.45):
    R.evento(b, "pop", midi=NOTA_ACORDE[R.acorde(int(b // 4))], vel=vel)


def construir():
    """Sonificación: cada evento visual tiene su nota.
    Mapeos: cuenta -> número de notas (6 pies = 6 notas, $2 = 2 notas, patentes = arpegio que sube);
    calor -> el tono sube; el magnetrón encendido -> un barrido que sube; impactos -> percusión."""
    R.eventos.clear()
    R.evento(0, "golpe", fuerza=0.6)
    _pop(GANCHO_2)
    _pop(NOMBRE)
    _pop(ELEC)
    for k, b in enumerate(VENTANAS):            # se encienden las ventanas: notas que suben
        R.evento(b, "nota", midi=penta(2 + k), vel=0.42)
    _pop(RADAR); _pop(RADAR_SUB, 0.3)
    for k, b in enumerate(EN_MASA):             # producción en masa: una nota por tanda
        R.evento(b, "nota", midi=penta(4 + (k % 3)), vel=0.4)
    R.evento(ENCIENDE, "subida", beats=6, desde=55, hasta=79)   # el magnetrón zumba y sube
    _pop(ENCIENDE)
    for b in ONDAS:
        R.evento(b, "tic", vel=0.3)
    _pop(CHOCO)
    for k in range(6):                          # gotas de chocolate: notas que bajan
        R.evento(GOTEO + k * 0.5, "nota", midi=penta(3 - k), vel=0.38)
    _pop(CHOCO_SUB, 0.25)
    _pop(MAIZ)
    for k, b in enumerate(POPS):                # cada palomita = una nota aguda
        R.evento(b, "nota", midi=penta(7 + (k % 3)), vel=0.55)
    _pop(POPS_TXT, 0.35)
    _pop(HUEVO)
    R.evento(COLEGA, "subida", beats=4, desde=57, hasta=76)     # tensión: se asoma
    _pop(COLEGA, 0.3)
    R.evento(BOOM, "golpe", fuerza=1.0)
    R.evento(BOOM, "trueno", dur=2.0, fuerza=0.55)
    _pop(CARA, 0.4)
    R.evento(POR_QUE, "golpe", fuerza=0.35)
    _pop(POR_QUE)
    for b in ONDAS_CIENCIA:
        R.evento(b, "nota", midi=penta(9), vel=0.35)
    for k, b in enumerate(SACUDE):              # sacudida: un tic por corchea
        R.evento(b, "tic", vel=0.22 + 0.02 * k)
    _pop(CALOR)
    for k in range(5):                          # calor = el tono sube deprisa
        R.evento(CALOR + 0.5 + k * 0.5, "nota", midi=penta(4 + 2 * k), vel=0.36 + 0.04 * k)
    _pop(VAPOR)
    for k, b in enumerate(PRESION):
        R.evento(b, "golpe", fuerza=0.2 + 0.1 * k)
    R.evento(ROMPE, "golpe", fuerza=0.7)
    R.evento(HORNO, "golpe", fuerza=0.8)        # el horno aterriza
    _pop(HORNO)
    _pop(MEDIDA)
    for k, b in enumerate(REGLA):               # 6 pies = 6 notas que suben
        R.evento(b, "nota", midi=penta(2 + k), vel=0.45)
    for k in range(3):                          # cuenta de libras: 3 pasos
        R.evento(PESO + k * 0.5, "tic", vel=0.3)
    _pop(PESO, 0.35)
    _pop(PATENTES)
    for k, b in enumerate(HOJAS):               # 100+ patentes: arpegio que sube
        R.evento(b, "nota", midi=penta(3 + k), vel=0.38)
    _pop(BONO, 0.3)
    R.evento(BONO, "subida", beats=4, desde=57, hasta=72)
    R.evento(DOS, "golpe", fuerza=0.9)
    for k, b in enumerate(MONEDAS):             # $2 = dos notas
        R.evento(b, "nota", midi=penta(12 + 2 * k), vel=0.6)
    _pop(DOS_SUB, 0.3)
    _pop(GANCHO_1, 0.5)
    for k in range(4):                          # el gancho vuelve a gotear: notas que bajan
        R.evento(GOTEO_GANCHO + 1 + k * 0.5, "nota", midi=penta(3 - k), vel=0.32)
    return R


construir()
