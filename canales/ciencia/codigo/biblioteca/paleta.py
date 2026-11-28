"""Paleta del canal Fun Fact.

*** PALETA PROVISIONAL ***
La paleta firma del canal NO está decidida (BIBLIA.md §14). Esta es una paleta
de trabajo para el primer vídeo de prueba (rayo, 2026-11-28). Cuando el usuario
elija la paleta definitiva se cambian solo estos valores y todos los vídeos la
heredan. Regla de la biblia: 1 color de contorno, 1 papel, 5-6 acentos; nunca
improvisar colores fuera de esta lista.
"""

PROVISIONAL = True


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


# Contorno y papel
TINTA = _hex("#1D1A2F")      # contorno oscuro de todo, sombras planas
PAPEL = _hex("#F6F0E1")      # blanco roto

# Acentos (6)
MORADO = _hex("#5B4BA8")     # cielo de tormenta, viento
CIELO = _hex("#7FC8F8")      # hielo, aire frío
AMARILLO = _hex("#FFD23F")   # rayo, destello, sol
ROJO = _hex("#EE4B3B")       # carga positiva, calor
AZUL = _hex("#2F6FDE")       # carga negativa
VERDE = _hex("#43B86A")      # colina, árbol

ACENTOS = {"MORADO": MORADO, "CIELO": CIELO, "AMARILLO": AMARILLO,
           "ROJO": ROJO, "AZUL": AZUL, "VERDE": VERDE}


def mezcla(a, b, t):
    """Interpolación entre dos colores de la paleta (para cambios de color
    animados entre colores de la paleta, no para inventar colores nuevos)."""
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def a_rgb255(c):
    return tuple(int(round(v * 255)) for v in c)
