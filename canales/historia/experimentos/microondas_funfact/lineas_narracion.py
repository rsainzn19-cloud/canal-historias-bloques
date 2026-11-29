"""Frases del narrador del vídeo del microondas (las usan narrado.py y voz_voxcpm.py).
Datos puros, sin dependencias: así se pueden leer desde cualquier entorno de Python.

Versión 2 (colaborador, 2026-11-28): el guion "narra" en vez de describir: le habla al espectador,
tiene reacciones y remates, ironía dramática ("Tiny, right?" antes de los 6 pies) y termina con una
pregunta para los comentarios que enlaza con el gancho al repetirse el bucle.
"""

# (beat de inicio, frase, beat límite: tiene que haber terminado antes)
# Todos los datos salen de hechos.md. La leyenda del chocolate sigue marcada como leyenda.
LINEAS = [
    (0.5, "Your microwave? Thank a melted chocolate bar.", 7.75),
    (8.5, "Meet Percy: school dropout at twelve.", 13.75),
    (14, "So he taught himself electricity. Yes, himself.", 19.75),
    (20.5, "Come World War Two, he's mass-producing radar's heart: magnetrons.", 28.4),
    (28.5, "Then one day, his pocket felt... odd.", 33.75),
    (34, "Chocolate: melted. At least, that's the legend.", 39.75),
    (40, "Naturally... he grabbed popcorn.", 43.75),
    (48, "Next up: an egg.", 51.95),
    (52, "A skeptical coworker leans in...", 55.75),
    (60, "Yep. Egg, meet face.", 63.75),
    (64, "So why? Microwaves make water molecules dance.", 69.95),
    (70, "That dancing? It's heat.", 73.75),
    (74, "Inside an egg? Steam's trapped.", 78),
    (80.5, "Nineteen forty-seven: the first one. Tiny, right?", 86),
    (86, "Nearly six feet tall.", 88.9),
    (89, "Seven hundred fifty pounds!", 92.5),
    (92.5, "Over a hundred patents!", 95.95),
    (96, "His reward for the microwave?", 99.75),
    (100, "Two dollars.", 102.25),
    (102.5, "Same as any patent. Seriously.", 106.75),
    (107, "Would you have taken that deal?", 111.75),
]
