# Kit disponible para recrear historias

El guionista solo puede usar lo que figura aquí y en `props/catalogo.json`. Si falta algo, lo pide en `faltantes`.
Unidades: 1 = 1/16 m. Coordenadas: x derecha, y arriba, z hacia la cámara. Una persona mide ~24.5 de alto.

## Sets (lugares)
### laboratorio_1945
Laboratorio de los años 40: piso de baldosas, mesa con magnetrón, estante, ventana, calendario de 1945, pizarrón, archivero, puerta.
- puntos: `magnetron_frente` (2,0,1) · `junto_mesa` (-6,0,-4.5) · `boca` (-6.5,12,-12, sobre la mesa, frente al magnetrón) · `tubo` (-19,23,-12) · `calendario` (8,29,-34.6) · `documento` (17,12.1,-14, sobre la mesa de trabajo) · `mesa_derecha` (18,0,-7) · `centro` (2,0,0) · `radarange` (12,0,-4) · `frente_spencer` (1,0,8)
- planos con nombre: `lab_general`, `entrada`, `magnetron`, `mesa`, `radarange`
- objetos animables: `tubo` (efecto encender)

### cocina_1947
Cocina de restaurante: piso de ajedrez, azulejos, mostrador de acero, estufa, ollas, ventana de servicio y banderín rojo.
- puntos: `horno` (10,0,-18) · `horno_top` (10,30,-18) · `vendedor` (-3,0,-6) · `chef` (24,0,-4)
- planos: `cocina_general`

### campo_1932 (en construcción: Australia occidental, 1932)
Campo de trigo amarillo, cerca de madera, granja con techo de chapa, camino de tierra, eucaliptos y colinas secas.
- puntos: `granja` (35,0,-30) · `cerca` (0,0,-12) · `trigal` (-20,0,-30) · `camino` (0,0,12) · `camion_pos` (28,0,14) · `colina` (-10,0,-70) · `bandada` (-35,0,-25) · `lejos` (-80,0,-60) · `soldados` (14,0,6)
- planos: `campo_general`, `trigal`, `camino`

## Animales
- `emu`: actor con `"especie": "emu"` en el reparto (caras y acciones como una persona: camina, gira, mira, reaccion, cara). Corre rápido.
- Bandada: `{"bandada": "emus", "n": 8-40, "desde": punto, "a": punto, "modo": "corre|come|dispersa", "en": [a, b]}`

## Vehículos y piezas nuevas (en construcción)
- prop `camion_1932` (camioneta de los años 30) · prop `ametralladora` (ametralladora antigua sobre trípode) · prop `granos_trigo`
- Efectos nuevos: `polvo` (donde, [a, b], nube de tierra) · `disparo_fallido` (donde, [a, b]: polvo en el suelo sin pegarle a nadie) · `atasco` (donde: el arma se traba, humito y "clonc")
- Mover una pieza que ya apareció: `{"mueve": prop, "a": punto | [x, z], "en": [a, b]}` (por ejemplo, la camioneta). `aparece` acepta `"rot": grados`.
- Uniformes: `look` con `"uniforme": "australiano_1932"` (caqui) y `"sombrero": "slouch"` (sombrero de ala doblada)

## Personas (reparto)
`look`: piel, pelo (colores hex), estilo_pelo (`corto|raya|calvo`), camisa, corbata (hex u omitir), pantalon, zapatos, `bata` (true/false), `sombrero` (`fedora|chef`), `bigote` (true), `delantal` (true).
Caras: neutral, parpadeo, habla_1, habla_2, habla_3, sorpresa, feliz, asustado, curioso, molesto, mira_izq, mira_der, risa, pensando, cara_huevo, dormido.
Cada persona: `{"set": ..., "look": {...}, "pos": [x, z], "rot": grados (0 = mira a cámara), "cara": inicial, "bolsillo": prop}`.

## Acciones (en `escena.acciones`, `en`: fracción de la línea 0-1, o [inicio, fin] para las que duran)
- `{"quien", "hace": "camina", "a": punto | [x, z], "en": [a, b]}`
- `gira` (`grados`, `dur` frames opcional) · `cara` (`cara`) · `reaccion` (`cara`, `salto`, `brazos` radianes) · `mira` (`yaw`, `cara`)
- `asoma` · `brazos_abajo` · `cubrirse` · `senala` (`lado` L|R) · `presenta` (`lado`) · `habla` ([a, b])
- `{"aparece": prop, "donde": punto, "cae": true opcional}` · `{"desaparece": prop}`
- Efectos: `{"efecto": "encender", "objeto"}` · `derretir` (quien, [a, b]) · `palomitas` (donde, [a, b]) · `explotar` (donde) · `ondas` (donde, [a, b]) · `agua_vibra` (donde, [a, b]) · `sellar` (donde)

## Tomas (`escena.plano`), una por línea
- `{"nombre": plano_del_set, "mov": ...}`
- `{"tipo": "actor", "actor", "encuadre": "cara|bolsillo|cuerpo|pies", "angulo": grados}`
- `{"tipo": "detalle", "punto", "dist": 9-22, "angulo", "alto", "elev"}`: primer plano de un objeto
- `{"tipo": "contrapicado", "actor" | "punto", "dist", "angulo", "lente": 24}`: desde abajo (poder, tamaño)
- `{"tipo": "sobre_hombro", "desde": actor, "hacia": actor | punto}` (el actor "desde" debe mirar hacia "hacia")
- `mov`: `acerca|aleja|orbita|sube|baja|lateral|quieta` + `cantidad`; `lente` (mm), `f` (desenfoque: 1.4 a 2.8)
- Reglas: la cámara apunta a la CARA de los personajes (de frente o 3/4); si alguien está de espaldas, gíralo primero. No repitas el mismo tipo de toma dos veces seguidas. Alterna general, medio, detalle y contrapicado.
