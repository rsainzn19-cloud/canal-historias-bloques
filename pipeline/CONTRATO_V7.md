# Contrato v7: nombres que comparten sets, acciones, objetos y guion

Regla visual: cada toma enseña a personas haciendo lo que se narra. Estilo: mundo de bloques propio (nada de assets de Minecraft), cajas con textura de píxeles, mucho detalle de época y colores vivos.

Unidades de diseño: 1 = 1/16 m, Y arriba, Z hacia la cámara. Una persona mide 28. Mesas a altura 12. Cada set vive en su espacio local (centro cerca de x=0, z=0); el motor lo desplaza en X.

Los nombres de abajo son obligatorios. Se pueden agregar más puntos, planos u objetos, pero no renombrar.

## Sets (`blender/scripts/sets_v7.py`, dict `SETS = {nombre: funcion(col)}`)
Cada función devuelve `{"puntos": {n: (x,y,z)}, "planos": {n: (cam, objetivo)}, "objetos": {...}, "limites": (x0,x1,z0,z1)}`.

| Set | Puntos | Planos | Notas |
|---|---|---|---|
| `pueblo_maine` | `casa_puerta` (0,0,-6), `lapida` (34,0,14), `frente_lapida` (34,0,24), `camino` (-16,0,24) | `pueblo_aereo`, `casa`, `lapida` | Exterior nevado, 1894: casas de madera con humo, pinos, cerca, cielo de invierno (fondo pintado, sin vacío) |
| `salon_clases` | `pupitre_nino` (0,0,8), `maestro` (-20,0,-14), `puerta` (36,0,12), `libros_pupitre` (0,12,5) | `salon_general`, `salon_puerta` | Pupitres en filas, pizarrón, niños de relleno quietos opcionales como objetos simples |
| `fabrica_telas` | `telar_nino` (0,0,2), `capataz` (22,0,8), `maquina2` (-26,0,2) | `telas_general`, `telar_cerca` | Filas largas de telares, poleas, hilos, ventanas altas |
| `fabrica_papel` | `obreros` (-14,0,12), `dueno` (18,0,16), `pie_escalera` (24,0,-18), `foco` (24,38,-12), `cables` (24,30,-24) | `papel_general`, `escalera_abajo`, `foco_cerca` | Rollos de papel, máquina, escalera apoyada en la pared en `pie_escalera`. `objetos["foco_papel"]` = malla con material glow apagado (fuerza 0) |
| `oficina_marina` | `silla` (0,0,-12), `frente` (0,0,10), `documento` (0,12.5,-2) | `oficina_general`, `escritorio_cerca` | Reclutamiento 1912: escritorio, bandera, cartel "NAVY" dibujado con píxeles |
| `oficina_raytheon` | `silla` → se llama `jefe_silla` (0,0,-12), `visitante` (0,0,10), `doc_raytheon` (0,12.5,-2), `muro_certificados` (-30,20,-20) | `raytheon_oficina`, `raytheon_escritorio`, `muro` | Oficina 1945, madera, ventana; pared libre en `muro_certificados` |
| `barco_marina` | `cubierta_a` (-14,0,8), `cubierta_b` (14,0,16), `baranda` (0,0,-14) | `barco_general`, `barco_cubierta` | Exterior: cubierta, chimenea, mástil, cañón, mar animado con cajas o ruido, cielo |
| `camarote_radio` | `radio_silla` (-20,0,-10), `radio` (-20,12.5,-17), `litera` (24,0,4), `libros_litera` (34,8,0) | `radio_cerca`, `litera_cerca`, `camarote_general` | Interior de noche: equipo de radio con diales que brillan, literas, ojo de buey, lámpara cálida |
| `planta_raytheon` | `porton` (0,0,74), `adentro` (0,0,34), `banco` (-26,0,-4), `obrero_linea` (14,0,-8), `linea_ini` (-44,12,8), `linea_fin` (44,12,8) | `porton_ext`, `planta_general`, `banco_cerca`, `linea` | Letrero grande RAYTHEON en el portón, línea de montaje con banda, bancos con piezas. Límites z hasta 150 |
| `azotea_radar` | `tecnico_a` (-14,0,10), `tecnico_b` (14,0,14), `antena` (0,0,-8) | `azotea_general`, `antena_baja` | Exterior: azotea, cielo. `objetos["antena_radar"]` = Empty padre de la antena (el motor la gira en Z) |
| `ceremonia_marina` | `almirante` (-6,0,0), `condecorado` (6,0,0), `publico_i` (-30,0,30), `publico_d` (30,0,30) | `ceremonia_general`, `medalla_cerca`, `ceremonia_publico` | Tarima, banderas, sillas, marineros de relleno |
| `cocina_1967` | `barra` (0,12.5,-18), `mama` (10,0,-4), `nino` (-12,0,4), `calendario` (-30,28,-24) | `cocina67_general`, `barra_cerca` | Cocina familiar de los 60: colores pastel, azulejo, refrigerador redondeado |
| `corte_ciencia` | `centro` (0,0,0), `persona` (24,0,8), `persona_lejos` (40,0,16) | `corte_general`, `corte_cerca`, `corte_contra` | Escenario limpio tipo diagrama. `objetos["fondo_corte"]` = malla con material de `sets._fondo_mat`, compartido por piso y fondo, para que `sets.color_fondo` funcione |

Cerrar los interiores con `sets._cascaron` para que ningún ángulo vea vacío. En exteriores, poner fondo de cielo y suelo amplio. Limites holgados: las cámaras se alejan hasta 20 % más.

## Acciones (`blender/scripts/gente_v7.py`, dict `ACCIONES`)
Firma: `fn(r, f0, f1, **a)`. Deben usar `gente.mover` y `gente.sostener` (regla: siempre llave de sostén), respetar `f0..f1` y al terminar dejar la pose final estable o volver a neutro con `vuelve=True`.

`operar` (máquina, brazos alternos) · `teclear` (morse, mano R, cabeza atenta) · `leer` (brazos al frente, cabeza baja) · `firmar` (mano R escribe) · `sellar` (brazo sube y golpea, a mitad del tramo) · `levanta_mano` (R arriba, saluda) · `saludo` (saludo militar, mano a la frente) · `aplaude` (repetido) · `carga` (brazos al frente, se inclina, tambalea) · `come` (mano a la boca, repetido) · `abanica` (se abanica) · `sube_escalera` (a: `alto`; sube el objeto en Y, manos y pies alternan) · `baja` (regresa al suelo) · `entrega` (brazo R al frente y vuelve) · `recibe` (dos manos al frente) · `extiende_mano` (R al frente, esperando) · `arrulla` (brazos en cuna, balanceo) · `cabizbajo` (cabeza y hombros caídos) · `sienta` (cadera baja y piernas dobladas; a: `alto` de asiento, 7 por defecto) · `levanta` (vuelve a estar de pie) · `pone` (mano al frente hacia abajo, deja algo)

## Ropa (`gente.persona`, claves `cfg` nuevas)
`sombrero`: `marinero` (gorra blanca), `oficial` (gorra de plato azul con visera) · `uniforme`: `marinero`, `almirante` (azul con botones y charreteras dorados), `overol` (mezclilla) · `vestido`: true (falda, con color `camisa`) · `estilo_pelo`: `largo` (pelo más largo y cara con flequillo) · `audifonos`: true · `lentes`: true.

## Objetos (`blender/scripts/construir_props.py` + `PROPS.blend` + `catalogo.json`)
Tamaño real respecto a una persona de 28; origen en la base y centrado. Los de mano miden poco.

De mano: `pluma`, `sello_mano`, `libro_abierto`, `bebe` (bulto con cobija y cara visible), `papel_firmar`, `plato_sandwich`, `llave_inglesa`, `magnetron_mini`, `certificado`, `huevo_mano`, `bolsa_maiz`.
Grandes: `sandwich_corte` (alto ~22, cortado por la mitad y con capas visibles), `huevo_corte` (alto ~26, cáscara, clara, yema y cavidad visibles), `escritorio_patente` no hace falta. `lapida` (alto ~12).
Existentes que se reutilizan: `microondas_1967`, `microondas_antiguo`, `tetera`, `huevo`, `billetes`, `medalla`, `libros`, `bombilla`, `barra_chocolate`, `bolsa_palomitas`.

## Pruebas
Blender: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` con `--background --factory-startup --python`. Usar rutas absolutas. Importar `voxel_lib`, `gente` y `sets` agregando `D:\CanalNoticias\blender\scripts` a `sys.path`. Salidas de prueba en `D:\CanalNoticias\pipeline\salida\pruebas_v7\`.
