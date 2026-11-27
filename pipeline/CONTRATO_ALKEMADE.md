# Contrato Alkemade: nombres que comparten sets, acciones, objetos, efectos, motor y guion

Se suma al contrato v7 (`CONTRATO_V7.md`), que sigue vigente: unidades (1 = 1/16 m, Y arriba, persona de 28), firma de acciones y forma de los sets. Aquí van solo los nombres nuevos. Son obligatorios: se pueden agregar más, pero no renombrar.

Regla visual: cada toma enseña a personas haciendo lo que se narra. Estilo voxel propio: cajas con textura de píxeles, nada de assets de Minecraft. **Prohibidos los símbolos nazis** (esvásticas, águilas, insignias SS): uniformes alemanes gris verdoso sin insignias, Gestapo con abrigo largo oscuro y sombrero.

Plan narrativo: `pipeline/guiones/historia-alkemade_PLAN.md`.

## Quién toca qué archivo (para no pisarse)
| Bloque | Archivos que puede modificar | Archivos de solo lectura |
|---|---|---|
| A. Sets | **nuevo** `blender/scripts/sets_alk.py` | todo lo demás (puede importar helpers de `sets.py`, `sets_v7.py`, `voxel_lib.py`) |
| B. Gente y objetos | `blender/scripts/gente.py` (solo `persona`: ropa nueva), `blender/scripts/gente_v7.py` (acciones nuevas en `ACCIONES`), `blender/scripts/construir_props.py`, `blender/props/catalogo.json`, `blender/PROPS.blend` (regenerado) | sets, motor |
| C. Motor, efectos y montaje | `pipeline/animar_historia.py`, `pipeline/montar.py`, `pipeline/plan_render.py`, **nuevo** `blender/scripts/efectos.py` | sets, gente, props |

Pruebas: Blender `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe --background --factory-startup --python …`; Python `python -I`. Salidas de prueba en `pipeline\salida\pruebas_alk\<bloque>\`. Nadie borra archivos ajenos.

## A. Sets (`sets_alk.py`, dict `SETS = {nombre: funcion(col)}`)
Misma forma que v7: `{"puntos", "planos", "objetos", "limites"}`. El motor los carga con `sets.SETS.update(sets_alk.SETS)`.

| Set | Puntos (mínimo) | Planos (mínimo) | Objetos | Notas |
|---|---|---|---|---|
| `cielo_noche` | `avion` (centro del bombardero), `torreta_ext` (torreta de cola, vista de fuera), `ala_der` (ala derecha, donde arde), `caza` (caza bajo el avión), `caida` (punto en el aire donde "cae" un actor, lejos del avión), `explosion_alto` (sobre `caida`, donde se ve explotar el avión a lo lejos) | `avion_general` (bombardero entero sobre nubes), `avion_desde_abajo` (contrapicado: se ve el caza subir), `ala_cerca`, `caida_general` (actor cayendo con nubes alrededor), `caida_arriba` (desde abajo del actor, el cielo y la explosión arriba) | `bombardero` (Empty padre del avión entero), `caza` (Empty padre del caza), `torreta_exterior` (Empty de la torreta en la cola, el motor la gira en Z), `nubes_caida` (Empty padre de una capa de nubes alrededor de `caida`; el motor la sube en Y para simular la caída) | Noche: cielo azul marino con estrellas pixeladas y luna (fondo pintado, sin vacío), mar de nubes abajo. Bombardero cuatrimotor de bloques ~ 220 de envergadura (estilizado), verde oscuro y negro, cabina y torretas de vidrio azulado. Caza bimotor gris más chico. |
| `torreta_cola` | `asiento` (donde se sienta el artillero, mirando a +Z), `ojos` (posición de su cara), `mira` (punto al frente afuera, adonde apunta), `puertas` (puertitas a su espalda), `caja_paracaidas` (punto de la caja dentro del fuselaje, tras las puertas), `salida` (punto afuera, detrás-abajo de la torreta, por donde cae) | `torreta_fuera` (desde afuera, se ve al artillero tras el vidrio), `torreta_dentro` (dentro, de frente a él), `puertas_cerca` (las puertas abiertas y la caja), `escotilla` (fuselaje: se ve entrar a alguien por la escotilla) | `torreta` (Empty padre de la torreta: vidrio, marco, 4 ametralladoras y asiento; el motor la gira en Z), `puertas` (Empty padre de las 2 puertitas: el motor las abre girándolas), `ametralladoras` (Empty de las 4), `fuselaje` | Fragmento de la cola del bombardero visto de cerca, con cielo de noche alrededor (no vacío). El interior del fuselaje (pasillo estrecho, cajas, cables) se ve tras las puertas. Cabe un actor sentado (`sienta` con `alto` ~7). |
| `bosque_nieve` | `aterriza` (donde cae: claro entre pinos jóvenes), `aterriza_cielo` (punto alto sobre `aterriza`, entre ramas), `camino` (sendero por donde llegan los campesinos), `arnes` (donde quedó el arnés), `restos` (restos del avión, en otro claro, a ~120 de `aterriza`), `restos_caja` (caja quemada entre los restos) | `bosque_general`, `aterriza_cerca` (él en la nieve, cámara baja), `estrellas` (desde el suelo mirando arriba: estrellas entre pinos), `ramas` (contrapicado de las ramas sobre `aterriza`), `camino_faroles`, `restos_general` | `ramas_rotas` (Empty padre de ramas sobre `aterriza` que el motor puede doblar), `nieve_hueco` (malla del hueco en la nieve; empieza escala 0) | Pinos jóvenes y abetos de bloques, nieve gruesa (alto ~3 en el claro, 0 en un descampado a 20 de distancia), troncos, de noche. Los restos: fuselaje partido, ala, humo; el mismo bombardero de `cielo_noche` en pedazos. |
| `hospital_meschede` | `cama` (paciente acostado, cabeza en -Z), `pie_cama` (frente a la cama), `interrogador_a`, `interrogador_b` (de pie, junto a la cama), `ventana` | `hospital_general`, `cama_cerca`, `interrogadores` | `cama` | Sala de hospital de 1944: paredes blancas y verde claro, cama de hierro, lámpara colgante, ventana con nieve. |
| `campo_prisioneros` | `oficial` (oficial alemán que lee, en tarima), `fila` (centro de los prisioneros formados), `mesa` (mesa donde firman), `firmante_1`, `firmante_2`, `firmante_3`, `alkemade` (frente a la mesa) | `campo_general`, `mesa_cerca`, `oficial_contra` | — | Dulag Luft: barracas de madera, cerca de alambre de púas con postes, torre de vigilancia, suelo con nieve sucia, día nublado. Prisioneros de relleno (simples, quietos) con chaquetas de aviador. |
| `fabrica_quimica` | `riel` (riel de acero colgado arriba que cae), `bajo_riel` (donde está el obrero debajo), `carcamo` (fosa con líquido), `tubo` (tubería que revienta), `barril_cal` (barril de cal, abierto), `companero` | `quimica_general`, `riel_contra`, `barril_cerca`, `tubo_cerca` | `riel` (Empty del riel de acero; el motor lo deja caer), `barril` | Planta química de los 50 en Loughborough: barriles, tanques, tuberías, letreros "ACID" y "DANGER" con letras de píxeles de `sets_v7.letras`, tonos verdosos y amarillos. |

## B. Ropa nueva (`gente.persona`, claves `cfg`)
- `uniforme`:
  - `aviador`: chaqueta de piel café con cuello de borrego claro y pantalón café.
  - `aleman`: gris verdoso, sin insignias.
  - `gestapo`: abrigo largo gris oscuro hasta la rodilla.
  - `prisionero`: chaqueta de aviador gastada.
  - `enfermera`: vestido blanco con delantal.
- `sombrero`:
  - `casco_aviador`: casco de cuero café con gafas arriba.
  - `fedora` (ya existe, para la Gestapo).
  - `gorra_alemana`: gorra gris de campaña sin insignia.
- `pelo_gris`: true (canas, para Alkemade viejo).

## B. Acciones nuevas (`gente_v7.ACCIONES`, firma `fn(r, f0, f1, **a)`)
- `cae`: caída libre. Cuerpo horizontal boca abajo, brazos y piernas abiertos, girando lento sobre sí mismo. Con `giro=grados` (total), `a_cabeza=True` empieza de cabeza.
- `voltereta_atras`: sentado → se deja caer de espaldas y sale girando hacia atrás y abajo. `salida=(dx, dy, dz)` en coordenadas locales del actor, desplazamiento total.
- `acostado`: queda acostado boca arriba. `alto` = altura de la superficie, 0 en el suelo y ~9 en una cama. Puede mover la cabeza.
- `despierta`: acostado, abre los ojos y se incorpora a medias, sentado en el suelo.
- `fuma`: lleva la mano R a la boca, la saca y repite (para el humo, el motor usa el efecto `humo`).
- `silba`: mano R a la boca con un objeto, mejillas, repetido.
- `dispara`: sentado, las dos manos en las manijas al frente, sacudidas rápidas (retroceso).
- `cargado`: lo llevan entre dos. El cuerpo se inclina y los pies no tocan el suelo. `entre=(actorA, actorB)` es opcional (solo para la pose).
- `descarga`: tiembla rígido con brazos abiertos (descarga eléctrica).
- `clavado`: salta de cabeza hacia adelante y abajo. `a=(dx, dy, dz)` es el destino relativo; termina con el cuerpo de cabeza (para meterse en el barril).
- `golpea_manga`: se sacude la manga (fuego) con la otra mano, repetido.
- `revisa`: se mira y se toca los brazos y las piernas, uno por uno.
- `niega`: niega con la cabeza.
- `rie`: ríe con los hombros (cara `risa`).

## B. Objetos nuevos (PROPS.blend + catalogo.json)
- **De mano:** `cigarro`, `cajetilla`, `silbato`, `farol` (con luz glow), `linterna`, `arnes` (arnés de paracaídas con correas y ganchos), `manija_paracaidas` (manija metálica con cable), `papel_certificado` (o reusar `certificado`), `paracaidas_paquete` (paquete de paracaídas).
- **Grandes:**
  - `caja_paracaidas` (caja metálica abierta con el paquete dentro) y `caja_paracaidas_quemada`.
  - `cama_hierro`, `barril_cal`, `viga_acero`, `tanque_quimico`.
  - `restos_ala` (ala rota humeante).
  - `bombardero_mini` (el bombardero en pequeño, para insertos y fondos).

## C. Motor (`animar_historia.py`)
- Importar `sets_alk`, igual que `sets_v7`, y agregar a `PALETA`:
  - `cielo_noche` ((.45,.55,1.0), 2.6, .3)
  - `torreta_cola` ((.5,.6,1.0), 3.0, .32)
  - `bosque_nieve` ((.55,.68,1.0), 3.2, .38)
  - `hospital_meschede` ((.9,.95,1.0), 5.5, .6)
  - `campo_prisioneros` ((.85,.88,.95), 5.5, .65)
  - `fabrica_quimica` ((.85,1.0,.7), 6.5, .6)
- **Plano `{"tipo": "primera_persona", "actor": X, "mira": punto|[x,y,z], "lente": 24}`:** cámara en los ojos del actor, mirando a `mira`. Oculta la cabeza, el sombrero y el pelo del actor solo durante esa toma, para que no tape. Las manos del actor deben verse si las tiene al frente.
- **Plano `{"tipo": "sigue", "actor": X, "dist": 30, "angulo": 0, "elev": 0}`:** cámara que sigue al actor cuadro a cuadro durante la toma (para la caída y la voltereta).
- **Efectos nuevos** (en `efectos.py`; el motor los llama desde `"efecto"`):
  - `fuego`: llamas de bloques animadas en `donde`, en bucle entre f0 y f1. Admite `escala` y `pegado_a` (nombre de objeto de `OBJ`).
  - `trazadoras`: ráfagas de líneas de luz de `desde` a `a`.
  - `humo`: columna de humo gris; si hay `quien`, sale de su boca.
  - `nieve_cae`: copos alrededor de `donde`.
  - `gas`: nube verde que crece.
  - `chorro`: chorro de líquido que sale de `donde` hacia `dir`.
  - `ramas`: ramas que se doblan y se rompen al paso de algo que cae de `aterriza_cielo` a `aterriza`.
  - `explosion_grande`: versión grande de `explotar`, con fuego y humo.
  - `nubes_suben`: anima `OBJ["nubes_caida"]` hacia arriba en bucle para dar sensación de caída.
- **Acciones de objetos:**
  - `{"gira_objeto": "torreta", "grados": 90}`: ya existe girar por vueltas; agregar grados.
  - `{"abre": "puertas", "grados": 100}`: gira el Empty en Z.
  - `{"cae_objeto": "riel", "alto": 14}`: el objeto cae y rebota.
  - `{"vuela": "bombardero", "dir": [1,0,0], "dist": 60}`: el objeto avanza.
- **Pantalla partida:** no hace falta. Son dos tomas rápidas.
- **Kit:** agregar `sets_alk.py` y `efectos.py` a `KIT` en `plan_render.py`.

## C. HUD (`montar.py`; `plan_render.NO_IMAGEN` agrega `"hud"`)
Por toma, la clave opcional es `"hud": {"altura": [5500, 0], "unidad": "m", "velocidad": "190 km/h", "estado": "SIN PARACAÍDAS"}`:
- **Altura:** contador grande que interpola de `altura[0]` a `altura[-1]` durante la toma, con un ícono de flecha hacia abajo.
- **Velocidad:** texto fijo debajo.
- **Estado:** cinta roja de una línea.
- **Estilo:** fuente de píxeles o la misma del subtítulo con contorno, arriba a la izquierda, sin tapar la cara (zona y ~ 220-420 de 1920).
- **Animación:** entra con "pop" y el número parpadea al llegar a 0.
- **Idioma:** los textos se escriben tal cual vienen del guion.

## Reparto previsto (lo pone el guion; aquí para que las pruebas usen lo mismo)
- `alkemade`: piel clara, pelo café corto, `uniforme: aviador`, `sombrero: casco_aviador`.
- `alkemade_viejo`: `pelo_gris`, overol, la misma cara.
- `piloto`: aviador.
- `campesino_a` y `campesino_b`: ropa de invierno café y verde, con `farol`.
- `gestapo_a` y `gestapo_b`: `uniforme: gestapo`, `sombrero: fedora`.
- `soldado_a` y `soldado_b`: `uniforme: aleman`, `sombrero: gorra_alemana`.
- `oficial_lw`: `uniforme: aleman` con gorra de plato gris sin insignia.
- `firmante_1` a `firmante_3`: `uniforme: prisionero`.
- `enfermera`.
- `companero`: overol.
