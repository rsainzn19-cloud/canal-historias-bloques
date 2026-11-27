# Análisis: El Mexaverso (canal de un amigo del usuario)

Fuente: youtube.com/@ElMexaVerso, unos 3.8 mil suscriptores, 24 Shorts del tipo "¿Y si...?" sobre México.
Medidos: los 3 más vistos (96k, 86k y 51k vistas) y uno reciente con menos vistas (4.3k), a 30 fps (`mexaverso/analisis/`).

## Números
| Short | Vistas | Duración | Tomas | Toma media | Tomas < 1.5 s | Movimiento | Palabras/s |
|---|---|---|---|---|---|---|---|
| Meteorito de Chicxulub | 96k | 110 s | 85 | **1.29 s** | 72 % | 3.8 | 2.7 |
| En México todo pica | 86k | 103 s | 81 | **1.28 s** | 78 % | 4.1 | 2.8 |
| México gana el Mundial | 51k | 98 s | 47 | 2.08 s | 26 % | 1.9 | 2.6 |
| Apocalipsis zombie | 4.3k | 83 s | 35 | 2.38 s | 3 % | 1.7 | 2.8 |
| *Nuestro microondas v4* | — | 56 s | 21 | 2.6 s | — | 1.9 | 3.5 |

**Lo que más se nota: a más cortes, más vistas.** Los dos más vistos cambian de toma cada 1.3 s; los menos vistos, cada 2-2.4 s.

## Cómo están hechos
1. **Una toma por cada palabra importante.** Cada sustantivo, número o lugar que dice la voz tiene su propia imagen durante ~1 s: "maíz" → maíz, "frijol" → frijol, "jitomate" → jitomate, "aguacate" → aguacate. Nunca se oye una cosa y se ve otra.
2. **Textos en pantalla que explican**, en letras gruesas amarillas con borde oscuro:
   - números grandes ("HACE 66 MILLONES DE AÑOS", "10 KM", "40 PERSONAS", "3 DE CADA 4 ESPECIES")
   - etiquetas y chistes sobre los objetos ("PAQUETERÍA AÉREA", "SOLO RAPTORES", "¡HAY LUGAR ATRÁS!", "LA APAPACHADORA")
   - el título del episodio arriba: "EL UNIVERSO DONDE EL METEORITO FALLÓ".
3. **Una línea de tiempo en la parte de arriba** (−66 M · −10 mil · 1325 · 1950 · HOY) con un marcador que avanza: siempre sabes en qué época estás.
4. **Subtítulo de UNA palabra**, grande y al centro (blanco con borde; las palabras clave en amarillo), sincronizado con la voz.
5. **El color cuenta la historia:** "nuestro universo" (la historia real) va en sepia o desaturado con la etiqueta "NUESTRO UNIVERSO"; el universo alterno va saturado con la etiqueta rosa "★ ESTE UNIVERSO". Hay un icono de rebobinar ◀◀ cuando se vuelve al punto de quiebre.
6. **Estructura:** un gancho visual absurdo de 0 a 4 s ("este microbús… es un triceratops"), el presentador Don Chuy en su cuarto (unos 5 s), un portal en espiral rosa, la historia real, el punto de quiebre, una línea de tiempo hasta hoy y la vida cotidiana actual, llena de chistes muy locales (Oxxo, microbús, cablebús, Dr. Simi).
7. **Muchísimos lugares y objetos distintos**: calle, Oxxo, aeropuerto, taquería, fonda, cablebús, cráter, globo terráqueo. Casi nada se repite.
8. **Low poly colorido** (no vóxel); los personajes tienen proporciones normales y la cabeza un poco grande.
9. **Voz más pausada** (2.7 palabras/s) y **más largo** (unos 100 s).

## Qué cambia en lo nuestro
- **Tomas por palabra clave** en vez de por frase: unas 2-3 tomas por frase, ~1.2 s cada una.
- **Capa de textos en pantalla**: números grandes, etiquetas, título de la historia, línea de tiempo con el año y subtítulo de una palabra. Todo se agrega en el montaje, sin volver a renderizar.
- **Tomas de inserto baratas** para ilustrar cada palabra: un objeto o un número sobre un fondo de color, un mapa, un globo, un icono. Duran un segundo y no necesitan un set completo.
- **Grado de color por época** (sepia para "en esa época", color pleno para lo que pasó después).
- **Personas con proporción Minecraft** (pedido del usuario): cabeza = 1/4 del alto, en vez de la cabeza grande.
