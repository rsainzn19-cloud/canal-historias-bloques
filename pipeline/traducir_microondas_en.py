"""Genera guiones/historia-microondas-en.json desde la versión en español: misma escena y tomas, narración y textos en inglés.
Cada línea lleva el texto en inglés y el índice de palabra donde empieza cada toma ("desde")."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(os.path.join(HERE, "guiones", "historia-microondas.json"), encoding="utf-8"))

LINEAS = [
    ("A chocolate bar melted in Percy Spencer's pocket... and that's how the microwave was born.", [0, 3, 8]),
    ("This is the story of Percy Spencer.", [0, 5]),
    ("He was born in eighteen ninety-four, in a tiny town in Maine.", [0, 6]),
    ("His father died when he was a baby, and at twelve he left school to work in a textile mill.", [0, 8, 11, 14, 17]),
    ("At sixteen, he offered to wire a paper mill for electricity, without knowing anything about electricity.", [0, 2, 6, 11, 14]),
    ("Then he joined the Navy as a radio operator, and on his shifts he taught himself trigonometry and calculus.", [0, 3, 5, 9, 13]),
    ("After the war, he joined Raytheon, a company that built radar equipment.", [0, 3, 6]),
    ("In World War Two, he figured out how to mass-produce magnetrons, the heart of radar.", [0, 4, 8, 11]),
    ("And the Navy gave him an award for it.", [0, 3, 5]),
    ("One day, standing next to a running magnetron, he felt something strange in his pocket.", [0, 5, 8]),
    ("His chocolate bar was melting.", [0, 3]),
    ("As the story goes, he didn't get mad: he went to get some corn.", [0, 8]),
    ("He put it in front of the magnetron, and the kernels popped all over the lab, like little white clouds.", [0, 9, 12, 16]),
    ("Then he tried an egg inside a kettle.", [0, 5]),
    ("A skeptical coworker leaned in to see what was going on...", [0, 3]),
    ("and the egg exploded in his face.", [0]),
    ("Why does this happen? Microwaves make the water inside food vibrate.", [0, 4, 6]),
    ("That vibration turns into heat.", [0]),
    ("And in the egg, the water turns to steam, it has nowhere to go... and boom!", [0, 9, 14]),
    ("In nineteen forty-five, Raytheon patented the idea.", [0, 3]),
    ("Two years later, it was selling the first microwave oven.", [0, 3]),
    ("It was almost six feet tall, weighed about seven hundred and fifty pounds, and was cooled with water.", [0, 6, 13]),
    ("It took about twenty years before one fit in a normal kitchen.", [0, 5]),
    ("Spencer ended up with more than a hundred patents.", [0]),
    ("And how much did they pay him for the microwave?", [0]),
    ("Raytheon's usual bonus: two dollars.", [0, 3]),
]
TEXTOS = {
    "¿QUÉ?": "WHAT?", "ASÍ NACIÓ\nEL MICROONDAS": "HOW THE\nMICROWAVE WAS BORN", "MAINE, EE. UU.": "MAINE, USA",
    "12 AÑOS": "AGE 12", "ADIÓS ESCUELA": "BYE, SCHOOL", "FÁBRICA DE TELAS": "TEXTILE MILL", "16 AÑOS": "AGE 16",
    "ELECTRICIDAD": "ELECTRICITY", "Sin saber nada": "Knew nothing", "LA MARINA": "THE NAVY", "OPERADOR DE RADIO": "RADIO OPERATOR",
    "TRIGONOMETRÍA\nY CÁLCULO": "TRIGONOMETRY\n& CALCULUS", "SEGUNDA\nGUERRA MUNDIAL": "WORLD\nWAR II", "EN MASA": "MASS PRODUCED",
    "MAGNETRÓN": "MAGNETRON", "Premio de la Marina": "Navy award", "MAÍZ": "CORN", "NUBECITAS\nBLANCAS": "LITTLE WHITE\nCLOUDS",
    "UN HUEVO": "AN EGG", "El colega escéptico": "The skeptical coworker", "¡PUM!": "BOOM!", "¿POR QUÉ?": "WHY?",
    "MICROONDAS": "MICROWAVES", "AGUA": "WATER", "VIBRACIÓN = CALOR": "VIBRATION = HEAT", "AGUA → VAPOR": "WATER → STEAM",
    "SIN SALIDA": "NO WAY OUT", "PATENTE": "PATENT", "1,8 METROS": "6 FEET", "300 KILOS": "750 POUNDS", "¿CON AGUA?": "WATER-COOLED?",
    "20 AÑOS DESPUÉS": "20 YEARS LATER", "EN TU COCINA": "IN YOUR KITCHEN", "100+ PATENTES": "100+ PATENTS", "Dos dólares": "Two dollars",
}
assert len(LINEAS) == len(g["lineas"])
for l, (txt, desde) in zip(g["lineas"], LINEAS):
    assert len(desde) == len(l["tomas"]), (txt, desde, len(l["tomas"]))
    n = len(txt.split()); assert all(0 <= d < n for d in desde) and desde == sorted(desde), txt
    l["texto"] = txt
    for t, d in zip(l["tomas"], desde):
        if d: t["desde"] = d
        else: t.pop("desde", None)
        for k in ("texto", "etiqueta"):
            if t.get(k): t[k] = TEXTOS.get(t[k], t[k])
g["id"] = "historia-microondas-en"; g["idioma"] = "en"
g["titulo_youtube"] = "A melted chocolate bar invented the microwave"
json.dump(g, open(os.path.join(HERE, "guiones", "historia-microondas-en.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok", sum(len(t.split()) for t, _ in LINEAS), "palabras")
