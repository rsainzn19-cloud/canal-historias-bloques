"""Genera guiones/historia-alkemade.json (español) a partir de la narración y el plan de tomas.
Cada toma dice en qué palabra empieza ("en": palabra o índice) y se traduce a "desde".
Plan y fuentes: historia-alkemade_PLAN.md · nombres: CONTRATO_ALKEMADE.md.
Uso: python -I gen_alkemade.py
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))

FUENTES = ["https://www.rafmuseum.org.uk/blog/the-indestructible-alkemade/",
           "https://bombercommandmuseumarchives.ca/s,alkemade.html",
           "https://en.wikipedia.org/wiki/Nicholas_Alkemade"]
RAF, BCM, WIKI = FUENTES
HECHOS = [
    ("Nicholas Alkemade, 21 años, Flight Sergeant, artillero de cola del Lancaster DS664 del Escuadrón 115.", RAF),
    ("La noche del 24 al 25 de marzo de 1944 volvían de bombardear Berlín; un caza nocturno Ju 88 los atacó desde abajo.", RAF),
    ("La torreta era tan estrecha que el paracaídas se guardaba en el fuselaje, detrás de las puertas; lo vio en llamas.", BCM),
    ("Prefirió saltar a quemarse: giró la torreta y se dejó caer de espaldas desde unos 18,000 pies (5,500 m).", RAF),
    ("Caía de cabeza a unas 120 mph (~190 km/h); el avión explotó arriba; perdió el conocimiento.", BCM),
    ("Despertó en la nieve: pinos jóvenes y 18 pulgadas (46 cm) de nieve lo frenaron; quemaduras, cortadas y una rodilla torcida, sin huesos rotos.", RAF),
    ("Fumó un cigarro y sopló su silbato; civiles alemanes lo llevaron al hospital de Meschede.", BCM),
    ("La Gestapo no le creyó; encontraron el arnés con las correas sin usar y, en los restos, la manija del paracaídas en su caja.", RAF),
    ("En Dulag Luft le dieron un certificado; lo firmaron como testigos prisioneros británicos (F/L H.J. Moore y otros), 25/4/44.", RAF),
    ("Después de la guerra, en una planta química: descarga eléctrica y gas, ácido sulfúrico (se metió en un barril de cal) y un riel de acero que le cayó encima.", RAF),
    ("Murió en junio de 1987, a los 64 años.", WIKI),
]

def ac(quien, hace, en=0.0, **k): return dict(quien=quien, hace=hace, en=en, **k)
def fx(efecto, donde=None, en=(0.0, 1.0), **k):
    d = dict(efecto=efecto, en=list(en) if isinstance(en, tuple) else en, **k)
    if donde: d["donde"] = donde
    return d
def toma(en, plano, set_=None, acciones=(), **extra):
    t = dict(en=en, plano=plano, acciones=list(acciones), **extra)
    if set_: t["set"] = set_
    return t

# ---------------------------------------------------------------- narración y tomas
# (tramo, texto, [tomas]); "en" de cada toma = palabra (primera coincidencia después de la toma anterior) o índice
LINEAS = [
 ("gancho", "Un joven saltó de un avión en llamas sin paracaídas… desde cinco mil quinientos metros.", [
    toma(0, {"nombre": "avion_general", "mov": "acerca", "cantidad": .35}, "cielo_noche", [
        fx("fuego", "cielo_noche:ala_der", escala=1.6), fx("nubes_suben", en=(0, 1)),
        *[ac(q, "oculta", 0.0) for q in ("soldado_a", "soldado_b", "campesino_a", "campesino_b")]]),   # solo aparecen en sus tomas
    toma("saltó", {"tipo": "sigue", "actor": "alk_cae", "dist": 38, "angulo": 30, "elev": 6}, "cielo_noche", [
        ac("alk_cae", "cae", [0, 1], giro=200), fx("nubes_suben", en=(0, 1))], hud={"altura": [5500, 5200], "unidad": "m", "estado": "SIN PARACAÍDAS"}),
    toma("desde", {"nombre": "caida_arriba", "mov": "aleja", "cantidad": .3}, "cielo_noche", [
        ac("alk_cae", "cae", [0, 1], giro=120), fx("nubes_suben")], texto="5,500 M"),
 ]),
 ("gancho", "Y sobrevivió. Esta es la historia de Nicholas Alkemade.", [
    toma(0, {"tipo": "actor", "actor": "alk_bosque", "encuadre": "cuerpo", "angulo": 25, "mov": "acerca", "cantidad": .3}, "bosque_nieve", [
        ac("alk_bosque", "despierta", [0, .7]), ac("alk_bosque", "cara", .5, cara="sorpresa"), fx("nieve_cae", "bosque_nieve:aterriza")]),
    toma("Nicholas", {"tipo": "actor", "actor": "alk_bosque", "encuadre": "cara", "angulo": -10, "mov": "acerca", "cantidad": .35}, "bosque_nieve", [
        ac("alk_bosque", "cara", 0, cara="feliz"), fx("nieve_cae", "bosque_nieve:aterriza")], etiqueta="Nicholas Alkemade"),
 ]),
 ("contexto", "Tenía veintiún años y era artillero de cola en un bombardero británico Lancaster.", [
    toma(0, {"nombre": "escotilla", "mov": "acerca", "cantidad": .3}, "torreta_cola", [
        ac("alk_torreta", "camina", [0, .8], a="torreta_cola:asiento")], texto="21 AÑOS"),
    toma("artillero", {"nombre": "torreta_fuera", "mov": "orbita", "cantidad": 30}, "torreta_cola", [
        ac("alk_torreta", "sienta", [0, .3], alto=7), ac("alk_torreta", "dispara", [.4, .9])], texto="ARTILLERO DE COLA"),
    toma("bombardero", {"nombre": "avion_general", "mov": "lateral", "cantidad": 40}, "cielo_noche", [fx("nubes_suben")], texto="LANCASTER"),
 ]),
 ("contexto", "Iba en una burbuja de vidrio tan apretada que el paracaídas no cabía: lo guardaba atrás.", [
    toma(0, {"nombre": "torreta_fuera", "mov": "aleja", "cantidad": .35}, "torreta_cola", [ac("alk_torreta", "mira", .3, yaw=25)]),
    toma("tan", {"nombre": "torreta_fuera", "mov": "acerca", "cantidad": .1}, "torreta_cola", [
        ac("alk_torreta", "cara", 0, cara="molesto"), ac("alk_torreta", "mira", .3, yaw=-20)]),
    toma("lo", {"nombre": "torreta_dentro", "mov": "acerca", "cantidad": .12}, "torreta_cola", [
        {"abre": "puertas", "grados": 100, "en": [0, .3]}, {"aparece": "caja_paracaidas", "donde": "torreta_cola:caja_paracaidas", "entrada": "seco", "en": 0.0},
        {"abre": "puertas", "grados": -100, "en": [.75, 1]}, ac("alk_torreta", "mira", .1, yaw=70)]),
 ]),
 ("escalada", "En marzo de mil novecientos cuarenta y cuatro, volvían de bombardear Berlín…", [
    toma(0, {"nombre": "avion_general", "mov": "acerca", "cantidad": .3}, "cielo_noche", [fx("nubes_suben")], texto="24 DE MARZO, 1944"),
    toma("volvían", {"tipo": "primera_persona", "actor": "alk_torreta", "mira": "torreta_cola:mira", "lente": 24}, "torreta_cola", [
        ac("alk_torreta", "dispara", [0, .2])]),
 ]),
 ("escalada", "…cuando un caza alemán los atacó desde abajo.", [
    toma(0, {"nombre": "avion_desde_abajo", "mov": "acerca", "cantidad": .3}, "cielo_noche", [
        {"vuela": "caza", "dir": [0, 1, 0], "dist": 10, "en": [0, 1]}]),   # sin trazadoras aquí: cruzaban la cámara
    toma("atacó", {"tipo": "primera_persona", "actor": "alk_torreta", "mira": "torreta_cola:mira", "lente": 24}, "torreta_cola", [
        ac("alk_torreta", "dispara", [0, 1]),
        # salen de las bocas laterales (x=+-11.9, z=23), no de torreta_cola:ojos (el fogonazo tapaba la cámara en primera persona)
        fx("trazadoras", desde=[-11.9, 17.6, 23], a="torreta_cola:mira", en=(.1, .9)),
        fx("trazadoras", desde=[11.9, 17.6, 23], a="torreta_cola:mira", en=(.1, .9))]),
 ]),
 ("escalada", "Las balas destrozaron el ala, el avión se incendió, y el piloto gritó: ¡salten!", [
    toma(0, {"nombre": "avion_general", "mov": "acerca", "cantidad": .12}, "cielo_noche", [
        fx("explosion_grande", "cielo_noche:ala_der", en=.05, escala=2), fx("fuego", "cielo_noche:ala_der", escala=1.4, en=(.1, 1))]),
    toma("piloto", {"nombre": "piloto_cerca", "mov": "acerca", "cantidad": .15}, "torreta_cola", [
        ac("piloto", "habla", [0, 1]), ac("piloto", "cara", 0, cara="asustado")], texto="¡SALTEN!"),
 ]),
 ("escalada", "Alkemade abrió la puertita para sacar su paracaídas… y lo vio arder.", [
    toma(0, {"nombre": "torreta_dentro", "mov": "acerca", "cantidad": .12}, "torreta_cola", [
        {"abre": "puertas", "grados": 100, "en": [0, .4]}, {"aparece": "caja_paracaidas_quemada", "donde": "torreta_cola:caja_paracaidas", "entrada": "seco", "en": 0.0},
        fx("fuego", "torreta_cola:caja_paracaidas", escala=.8), ac("alk_torreta", "mira", .05, yaw=70), ac("alk_torreta", "cara", .5, cara="sorpresa")]),
    toma("vio", {"nombre": "torreta_fuera", "mov": "acerca", "cantidad": .12}, "torreta_cola", [
        ac("alk_torreta", "cara", .1, cara="sorpresa"), fx("fuego", "torreta_cola:caja_paracaidas", escala=.8)]),
 ]),
 ("escalada", "El fuego entró a la torreta y le empezó a quemar la ropa.", [
    toma(0, {"nombre": "torreta_dentro", "mov": "acerca", "cantidad": .35}, "torreta_cola", [
        fx("fuego", "torreta_cola:puertas", escala=1.0), ac("alk_torreta", "mira", .1, yaw=50), ac("alk_torreta", "cara", .1, cara="asustado")]),
 ]),
 ("escalada", "Tenía dos opciones: quemarse… o saltar sin paracaídas.", [
    toma(0, {"nombre": "torreta_dentro", "mov": "acerca", "cantidad": .12}, "torreta_cola", [fx("fuego", "torreta_cola:puertas", escala=1.3), ac("alk_torreta", "cara", 0, cara="asustado"), ac("alk_torreta", "mira", .1, yaw=-40)], texto="QUEMARSE"),
    toma("o", {"nombre": "torreta_fuera", "mov": "baja", "cantidad": 18}, "torreta_cola", [
        ac("alk_torreta", "mira", 0, yaw=-60, cara="pensando")], texto="O SALTAR"),
 ]),
 ("escalada", "Eligió saltar. Giró la torreta y se dejó caer de espaldas a la noche.", [
    toma(0, {"nombre": "torreta_fuera", "mov": "orbita", "cantidad": 40}, "torreta_cola", [
        {"gira_objeto": "torreta", "grados": 90, "en": [0, .5]}, {"quien": "alk_torreta", "hace": "gira", "grados": 90, "dur": 14, "en": 0.0}]),
    toma("se", {"nombre": "torreta_fuera", "mov": "quieta"}, "torreta_cola", [
        ac("alk_torreta", "voltereta_atras", [0, 1], salida=[0, -30, -20])], hud={"altura": [5500, 5480], "unidad": "m", "estado": "SIN PARACAÍDAS"}),
 ]),
 ("escalada", "Caía de cabeza, a casi doscientos kilómetros por hora.", [
    toma(0, {"tipo": "sigue", "actor": "alk_cae", "dist": 36, "angulo": -40, "elev": -4}, "cielo_noche", [
        ac("alk_cae", "cae", [0, 1], giro=180, a_cabeza=True), fx("nubes_suben"),
        fx("ruta", desde="cielo_noche:avion", a="cielo_noche:caida", en=(0, 1))],
        hud={"altura": [5400, 4000], "unidad": "m", "velocidad": "190 km/h", "estado": "SIN PARACAÍDAS"}),
 ]),
 ("escalada", "Arriba, su avión explotó… y él se desmayó.", [
    toma(0, {"nombre": "caida_arriba", "mov": "quieta"}, "cielo_noche", [
        ac("alk_cae", "cae", [0, 1], giro=60), fx("explosion_grande", "cielo_noche:explosion_alto", en=.15), fx("nubes_suben")],
        hud={"altura": [4000, 3000], "unidad": "m", "velocidad": "190 km/h"}),
    toma("él", {"nombre": "caida_general", "mov": "aleja", "cantidad": .12}, "cielo_noche", [
        ac("alk_cae", "cae", [0, 1], giro=40), ac("alk_cae", "cara", .4, cara="parpadeo"), fx("nubes_suben")],
        hud={"altura": [3000, 1200], "unidad": "m", "velocidad": "190 km/h"}),
 ]),
 ("explicacion", "Horas después, despertó en la nieve, mirando las estrellas.", [
    toma(0, {"nombre": "estrellas", "mov": "baja", "cantidad": 10}, "bosque_nieve", [fx("nieve_cae", "bosque_nieve:aterriza")], hud={"altura": [0, 0], "unidad": "m"}),
    toma("despertó", {"nombre": "aterriza_cerca", "mov": "acerca", "cantidad": .35}, "bosque_nieve", [
        ac("alk_bosque", "acostado", 0), ac("alk_bosque", "cara", .3, cara="sorpresa"), fx("nieve_cae", "bosque_nieve:aterriza")]),
 ]),
 ("explicacion", "Unos pinos lo frenaron rama por rama, y cayó en medio metro de nieve.", [
    toma(0, {"nombre": "bosque_general", "mov": "acerca", "cantidad": .12}, "bosque_nieve", [fx("ramas", "bosque_nieve:aterriza_cielo", en=(0, .9)),
        fx("ruta", desde="bosque_nieve:aterriza_cielo", a="bosque_nieve:aterriza", en=(0, 1))]),
    toma("cayó", {"nombre": "aterriza_cerca", "mov": "acerca", "cantidad": .12}, "bosque_nieve", [
        fx("polvo", "bosque_nieve:aterriza", en=(0, .4), color="#f4f8ff"), {"muestra_objeto": "nieve_hueco", "en": 0.05}], texto="46 CM DE NIEVE"),
 ]),
 ("explicacion", "No tenía ni un hueso roto: solo quemaduras, cortadas y una rodilla torcida.", [
    toma(0, {"nombre": "aterriza_cerca", "mov": "acerca", "cantidad": .12}, "bosque_nieve", [
        ac("alk_bosque", "revisa", [0, 1])], texto="0 HUESOS ROTOS"),
    toma("rodilla", {"nombre": "aterriza_cerca", "mov": "lateral", "cantidad": 6}, "bosque_nieve", [
        ac("alk_bosque", "cara", 0, cara="molesto")]),
 ]),
 ("explicacion", "Lo primero que hizo fue… prender un cigarro.", [
    toma(0, {"nombre": "aterriza_cerca", "mov": "aleja", "cantidad": .1}, "bosque_nieve", [
        ac("alk_bosque", "agarra", 0, prop="cajetilla", lado="R")]),
    toma("prender", {"nombre": "aterriza_cerca", "mov": "acerca", "cantidad": .15}, "bosque_nieve", [
        ac("alk_bosque", "suelta", 0, prop="cajetilla"), ac("alk_bosque", "agarra", 0, prop="cigarro", lado="R"), ac("alk_bosque", "fuma", [.1, 1]),
        ac("alk_bosque", "cara", .3, cara="feliz"), fx("humo", quien="alk_bosque", en=(.2, 1))]),
 ]),
 ("explicacion", "Como no podía caminar, sopló su silbato hasta que unos campesinos lo encontraron.", [
    toma(0, {"nombre": "aterriza_cerca", "mov": "lateral", "cantidad": 5}, "bosque_nieve", [
        ac("alk_bosque", "suelta", 0, prop="cigarro"), ac("alk_bosque", "agarra", 0, prop="silbato", lado="R"), ac("alk_bosque", "silba", [0, 1])]),
    toma("campesinos", {"nombre": "bosque_general", "mov": "acerca", "cantidad": .1}, "bosque_nieve", [
        ac("campesino_a", "muestra", 0.0), ac("campesino_b", "muestra", 0.0), ac("campesino_a", "camina", [0, .9], a=[-9, 9]), ac("campesino_b", "camina", [0, .9], a=[9, 9]),
        ac("campesino_a", "agarra", 0, prop="farol", lado="R"), ac("campesino_b", "agarra", 0, prop="farol", lado="L")]),
 ]),
 ("consecuencia", "En el hospital, la Gestapo lo interrogó… y se rio de su historia.", [
    toma(0, {"nombre": "hospital_general", "mov": "acerca", "cantidad": .3}, "hospital_meschede", [
        ac("alk_hospital", "acostado", 0, alto=9), ac("gestapo_a", "habla", [.2, 1])]),
    toma("se", {"nombre": "interrogadores", "mov": "acerca", "cantidad": .4}, "hospital_meschede", [
        ac("gestapo_a", "rie", [0, 1]), ac("gestapo_b", "rie", [.1, 1])]),
 ]),
 ("consecuencia", "Creían que era un espía que había escondido su paracaídas.", [
    toma(0, {"nombre": "interrogadores", "mov": "acerca", "cantidad": .1}, "hospital_meschede", [
        ac("gestapo_a", "senala", .1, lado="R"), ac("gestapo_a", "cara", 0, cara="molesto")], texto="¿ESPÍA?"),
    toma("escondido", {"nombre": "cama_cerca", "mov": "acerca", "cantidad": .12}, "hospital_meschede", [
        ac("alk_hospital", "niega", [0, .8])]),
 ]),
 ("consecuencia", "Él les dijo: busquen mi arnés en el bosque. Tiene los ganchos sin usar.", [
    toma(0, {"nombre": "cama_cerca", "mov": "acerca", "cantidad": .12}, "hospital_meschede", [
        ac("alk_hospital", "habla", [0, 1])]),
    toma("Tiene", {"tipo": "actor", "actor": "soldado_a", "encuadre": "cuerpo", "angulo": 30, "mov": "acerca", "cantidad": .12}, "bosque_nieve", [
        fx("flecha", "bosque_nieve:arnes", en=(0, .35)), ac("soldado_a", "muestra", 0.0), ac("soldado_b", "muestra", 0.0), ac("campesino_a", "oculta", 0.0), ac("campesino_b", "oculta", 0.0),
        ac("soldado_a", "agarra", .3, prop="arnes", lado="R"), ac("soldado_a", "levanta_mano", [.35, .9]), ac("soldado_b", "agarra", 0, prop="linterna", lado="R")]),
 ]),
 ("consecuencia", "Y en los restos del avión hallaron la manija del paracaídas, quemada en su caja.", [
    toma(0, {"nombre": "restos_general", "mov": "acerca", "cantidad": .3}, "bosque_nieve", [fx("humo", "bosque_nieve:restos")]),
    toma("manija", {"tipo": "actor", "actor": "soldado_b", "encuadre": "cuerpo", "angulo": 20, "mov": "acerca", "cantidad": .12}, "bosque_nieve", [
        fx("flecha", "bosque_nieve:restos_caja", en=(0, .3)),
        ac("soldado_b", "agarra", .2, prop="manija_paracaidas", lado="L"), ac("soldado_b", "recibe", [.2, .9])]),
 ]),
 ("consecuencia", "Le creyeron, y le dieron un certificado firmado por prisioneros británicos como testigos.", [
    toma(0, {"tipo": "actor", "actor": "oficial_lw", "encuadre": "cuerpo", "angulo": -35, "mov": "acerca", "cantidad": .12}, "campo_prisioneros", [
        ac("oficial_lw", "agarra", 0, prop="certificado", lado="R"), ac("oficial_lw", "leer", [0, 1])]),
    toma("firmado", {"tipo": "actor", "actor": "firmante_2", "encuadre": "cuerpo", "angulo": 180, "mov": "acerca", "cantidad": .1}, "campo_prisioneros", [
        ac("firmante_1", "firmar", [0, .4]), ac("firmante_2", "firmar", [.3, .7]), ac("firmante_3", "firmar", [.6, 1])], texto="CERTIFICADO"),
    toma("testigos", {"tipo": "actor", "actor": "alk_campo", "encuadre": "cara", "angulo": 10, "mov": "acerca", "cantidad": .35}, "campo_prisioneros", [
        ac("alk_campo", "agarra", 0, prop="certificado", lado="R"), ac("alk_campo", "cara", .2, cara="feliz")]),
 ]),
 ("remate", "Después de la guerra, en una fábrica de químicos, le cayó una viga, se electrocutó, respiró gas…", [
    toma(0, {"nombre": "quimica_general", "mov": "acerca", "cantidad": .3}, "fabrica_quimica", [ac("alk_viejo", "operar", [0, 1])]),
    toma("cayó", {"nombre": "riel_contra", "mov": "quieta"}, "fabrica_quimica", [
        {"cae_objeto": "riel", "alto": 38, "en": .1}, fx("polvo", "fabrica_quimica:bajo_riel", en=(.25, .7)), ac("alk_viejo", "reaccion", .3, cara="sorpresa")]),
    toma("electrocutó", {"tipo": "actor", "actor": "alk_viejo", "encuadre": "cuerpo", "angulo": 20, "mov": "acerca", "cantidad": .4}, "fabrica_quimica", [
        ac("alk_viejo", "descarga", [0, .7]), fx("chispazo", "fabrica_quimica:carcamo", en=.05)]),
    toma("respiró", {"tipo": "actor", "actor": "alk_viejo", "encuadre": "cara", "angulo": -20, "mov": "aleja", "cantidad": .3}, "fabrica_quimica", [
        fx("gas", "fabrica_quimica:carcamo"), ac("alk_viejo", "cara", 0, cara="asustado")]),
 ]),
 ("remate", "…y cuando le saltó ácido, se clavó en un barril de cal. Sobrevivió a todo.", [
    toma(0, {"nombre": "tubo_cerca", "mov": "acerca", "cantidad": .3}, "fabrica_quimica", [fx("chorro", "fabrica_quimica:tubo", dir=[1, -.4, 0], en=(0, 1))], texto="ÁCIDO"),
    toma("se", {"nombre": "barril_cerca", "mov": "quieta"}, "fabrica_quimica", [
        ac("alk_viejo", "clavado", [0, .6], a=[0, 6, 14]), fx("polvo", "fabrica_quimica:barril_cal", en=(.5, .9), color="#f4f4ee")]),
    toma("Sobrevivió", {"tipo": "actor", "actor": "companero", "encuadre": "cara", "angulo": 15, "mov": "acerca", "cantidad": .4}, "fabrica_quimica", [
        ac("companero", "aplaude", [0, 1]), ac("companero", "cara", 0, cara="risa")], texto="SOBREVIVIÓ A TODO"),
 ]),
 ("remate", "Y ese es el hombre que cayó cinco mil quinientos metros sin paracaídas… y vivió.", [
    toma(0, {"tipo": "sigue", "actor": "alk_cae", "dist": 58, "angulo": 200, "elev": 8}, "cielo_noche", [
        ac("alk_cae", "cae", [0, 1], giro=150), fx("nubes_suben")], hud={"altura": [5500, 0], "unidad": "m", "estado": "SIN PARACAÍDAS"}),
    toma("vivió", {"nombre": "aterriza_cerca", "mov": "acerca", "cantidad": .15}, "bosque_nieve", [
        ac("alk_bosque", "cara", 0, cara="feliz"), fx("humo", quien="alk_bosque")], texto="1922 – 1987"),
 ]),
 # pregunta final (referencia Aquish: terminar con una elección multiplica los comentarios) y vuelta al inicio: avión en llamas = primera toma
 ("remate", "¿Y tú… habrías saltado?", [
    toma(0, {"nombre": "torreta_fuera", "mov": "acerca", "cantidad": .3}, "torreta_cola", [
        fx("fuego", "torreta_cola:puertas", escala=1.3), ac("alk_torreta", "mira", 0, yaw=-60, cara="pensando")], texto="COMENTA:\n¿SALTAS O TE QUEDAS?"),
 ]),
]

# ---------------------------------------------------------------- reparto (posiciones relativas al set; se ajustan con los puntos reales de sets_alk)
AVIADOR = {"piel": "#ecc0a0", "pelo": "#5a3a22", "uniforme": "aviador", "sombrero": "casco_aviador"}
REPARTO = {
    "alk_cae":      dict(set="cielo_noche", look=AVIADOR, pos="caida", rot=0, cara="asustado"),
    "alk_torreta":  dict(set="torreta_cola", look=AVIADOR, pos="asiento", rot=0, cara="neutral"),
    "piloto":       dict(set="torreta_cola", look={"piel": "#e8b48f", "pelo": "#3a2a1a", "uniforme": "aviador", "sombrero": "casco_aviador", "bigote": True},
                         pos="piloto", rot=0, cara="asustado"),
    "alk_bosque":   dict(set="bosque_nieve", look=dict(AVIADOR, sombrero=None), pos="aterriza", rot=0, cara="neutral"),
    "campesino_a":  dict(set="bosque_nieve", look={"piel": "#e0ac84", "pelo": "#6a5a4a", "camisa": "#6e4a2c", "pantalon": "#3e4a36", "sombrero": "slouch"}, pos="camino", rot=0),
    "campesino_b":  dict(set="bosque_nieve", look={"piel": "#e8b48f", "pelo": "#bfb8aa", "camisa": "#4a5e3a", "pantalon": "#4a3a2a", "bigote": True}, pos="camino2", rot=0),
    "soldado_a":    dict(set="bosque_nieve", look={"piel": "#e8b48f", "pelo": "#5a4a3a", "uniforme": "aleman", "sombrero": "gorra_alemana"}, pos="soldado_arnes", rot=0),
    "soldado_b":    dict(set="bosque_nieve", look={"piel": "#e0ac84", "pelo": "#2a1d14", "uniforme": "aleman", "sombrero": "gorra_alemana"}, pos=[-74, -86], rot=-37),
    "alk_hospital": dict(set="hospital_meschede", look=dict(AVIADOR, sombrero=None, camisa="#f4f1ea", pantalon="#f4f1ea"), pos="cama", rot=0),
    "gestapo_a":    dict(set="hospital_meschede", look={"piel": "#e8b48f", "pelo": "#3a3a3a", "uniforme": "gestapo", "sombrero": "fedora"}, pos="interrogador_a", rot=0, cara="molesto"),
    "gestapo_b":    dict(set="hospital_meschede", look={"piel": "#f0c4a0", "pelo": "#8a6a4a", "uniforme": "gestapo", "sombrero": "fedora", "lentes": True}, pos="interrogador_b", rot=0, cara="molesto"),
    "oficial_lw":   dict(set="campo_prisioneros", look={"piel": "#e8b48f", "pelo": "#bfbfbf", "uniforme": "aleman", "sombrero": "gorra_plato_gris"}, pos="oficial", rot=0),
    "firmante_1":   dict(set="campo_prisioneros", look={"piel": "#e8b48f", "pelo": "#6a4a2a", "uniforme": "prisionero"}, pos="firmante_1", rot=0),
    "firmante_2":   dict(set="campo_prisioneros", look={"piel": "#c98e66", "pelo": "#2a1d14", "uniforme": "prisionero"}, pos="firmante_2", rot=0),
    "firmante_3":   dict(set="campo_prisioneros", look={"piel": "#f0c4a0", "pelo": "#c08a4a", "uniforme": "prisionero"}, pos="firmante_3", rot=0),
    "alk_campo":    dict(set="campo_prisioneros", look=dict(AVIADOR, sombrero=None, uniforme="prisionero"), pos="alkemade", rot=0),
    "alk_viejo":    dict(set="fabrica_quimica", look={"piel": "#ecc0a0", "pelo": "#5a3a22", "uniforme": "overol"}, pos="bajo_riel", rot=0),
    "companero":    dict(set="fabrica_quimica", look={"piel": "#c98e66", "pelo": "#2a1d14", "uniforme": "overol"}, pos="companero", rot=0),
}
PUNTOS = {}   # se llena con las coordenadas reales de sets_alk (ver puntos_alk.json)

def camara_tranquila(pl):
    """Tomas estilo Craftonomista (preferencia del usuario): cámara casi quieta, acercamientos suaves, sin órbitas ni
    empujón inicial. La primera persona y la cámara que sigue al que cae se dejan como están."""
    if not isinstance(pl, dict) or pl.get("tipo") in ("primera_persona", "sigue"): return pl
    pl = dict(pl); mov = pl.get("mov", "acerca")
    if mov == "orbita": pl["mov"], pl["cantidad"] = "acerca", .12
    elif mov in ("acerca", "aleja"): pl["cantidad"] = min(pl.get("cantidad", .15), .15)
    elif mov == "lateral": pl["cantidad"] = min(pl.get("cantidad", 8), 8)
    elif mov in ("sube", "baja"): pl["cantidad"] = min(pl.get("cantidad", 6), 6)
    pl["empujon"] = False
    return pl

def construir():
    pj = os.path.join(HERE, "puntos_alk.json")
    pts = json.load(open(pj, encoding="utf-8")) if os.path.exists(pj) else {}
    lineas = []
    for tramo, texto, tomas in LINEAS:
        pal = texto.split(); limpia = [re.sub(r"[^\wáéíóúñü]", "", p.lower()) for p in pal]; prev = -1; ts = []
        for t in tomas:
            t = dict(t); en = t.pop("en")
            if isinstance(en, int): d = en
            else: d = next(k for k in range(prev + 1, len(pal)) if limpia[k] == en.lower())
            if d: t["desde"] = d
            t["plano"] = camara_tranquila(t["plano"])
            prev = d; ts.append(t)
        lineas.append({"tramo": tramo, "lugar": "historia", "personaje": "narrador", "texto": texto, "tomas": ts})
    reparto = {}
    for n, d in REPARTO.items():
        d = dict(d); p = d["pos"]
        # "pos" como nombre de punto del set: el motor lo resuelve (con su altura)
        d["look"] = {k: v for k, v in d["look"].items() if v is not None}
        reparto[n] = d
    sets_ = []
    for l in lineas:
        for t in l["tomas"]:
            if t.get("set") and t["set"] not in sets_: sets_.append(t["set"])
    return {"id": "historia-alkemade", "formato": "historia", "idioma": "es",
            "titulo_youtube": "Cayó 5,500 metros sin paracaídas… y vivió",
            "titulo_pantalla": "", "fuentes": FUENTES, "hechos": [{"dato": a, "fuente": b} for a, b in HECHOS],
            "sets": sets_, "reparto": reparto, "lineas": lineas, "version": "v1", "paleta": True,
            "velocidad_voz": .77}   # a .86 la voz duraba 110 s; meta ~98 s

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    g = construir()
    json.dump(g, open(os.path.join(HERE, "historia-alkemade.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", len(g["lineas"]), "líneas", sum(len(l["tomas"]) for l in g["lineas"]), "tomas", sum(len(l["texto"].split()) for l in g["lineas"]), "palabras")
