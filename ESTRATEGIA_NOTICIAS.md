# Estrategia editorial: NEXO, noticias curiosas y virales

Decidido el 2026-11-07: noticias curiosas y virales · español e inglés · el sistema busca solo · guiones con la suscripción de Claude Code del usuario.

## 1. Lo que enseña News Daddy (Dylan Page, 1.16 M de suscriptores)
Datos de sus **últimos 200 Shorts** (`referencia/newsdaddy/`):
- **Mediana de 50 mil vistas**, media de 232 mil y p90 de 282 mil. Unos pocos videos traen casi todo el alcance.
- **Los que explotan (1-7 M):** algo **visual y absurdo** que pasó (un barco choca contra el puente de Brooklyn, un hombre colgado de un helicóptero, otro viviendo bajo una casa, el "baño más aterrador"), **datos útiles inesperados** (qué hacer si te siguen en Japón) y personajes extraños (un santo de 110 años).
- **Los que fracasan (4-6 mil):** tragedias serias (tiroteos, tornados, abusos). No funcionan y además no encajan con un robot cómico.
- **Ritmo medido** en 7 de sus 8 Shorts más vistos (subtítulos automáticos): **48-79 s**, **2.9-3.7 palabras/s**.
- **Guion típico:**
  1. **Gancho en una frase:** "La razón por la que este hombre se colgó de un helicóptero es increíble", "Si alguna vez te siguen en Japón, haz esto".
  2. **Contexto:** quién, dónde y cuándo, con números concretos.
  3. **Escalada:** "y se pone peor...", "¿sabes qué es aún más loco?".
  4. **Remate:** un chiste que vuelve al inicio ("...o un hombre de 40 años jugando Fortnite"), un consejo para compartir o una pregunta al público ("¿qué opinan, se pasaron?").
  - También usa "You see" para pasar a la explicación, igual que el canal que midió Mr omi.
- **Títulos:** cortos, exagerados, con "..." o un emoji. Nunca explican el desenlace.

## 2. Línea editorial de NEXO
**Sí:** sucesos absurdos, inventos y tecnología rara, récords, animales, curiosidades de países, ciencia sorprendente, crímenes torpes sin violencia, "datos que te salvan", tendencias de internet.
**No:**
- muertes, tragedias, guerras, tiroteos, suicidios;
- política partidista y temas que dividen;
- burlarse de víctimas;
- **nombres de personas privadas** (se dice "un hombre de 40 años en Oregón", no su nombre);
- rumores sin confirmar.

**Por qué:** encaja con el humor de NEXO, YouTube limita los anuncios en eventos sensibles, una tragedia contada por un robot que hace chistes se ve mal, y estos temas además rinden poco.

**Ventaja de NEXO:** News Daddy usa clips reales (ajenos). Nosotros **recreamos el suceso en el mundo de bloques**: sin problemas de derechos y con imágenes que nadie más tiene. Un barco de bloques chocando con un puente de bloques es un plano en sí mismo.

## 3. Fórmula de guion de NEXO (45-60 s, ~3.5 palabras/s, unas 160-200 palabras)
| Tramo | Segundos | Qué pasa | Expresión típica |
|---|---|---|---|
| Encendido | 0-1 | El visor se enciende (marca del canal) | 24→27 |
| Gancho | 1-4 | El hecho absurdo en una sola frase | sorpresa / alerta |
| Contexto | 4-15 | Dónde, quién, cuándo y un número concreto | habla + mirada |
| Escalada | 15-35 | 2-3 detalles, cada uno más loco que el anterior ("y se pone peor") | escéptico → pánico |
| Explicación | 35-48 | **Frase firma** y el porqué, con una analogía | habla, visor de color |
| Remate | 48-58 | Chiste que vuelve al gancho, consejo o pregunta al público | risa / glitch |

- **Frase firma de NEXO (por decidir):** su equivalente al "You see". Opciones: "Procesando...", "Dato confirmado:", "Mis sensores dicen...", "Señal recibida:".
- **Datos con fuente al inicio de cada guion.** Ningún número sin fuente.
- La luz sigue al guion: cálida en el gancho y el contexto, azul en la explicación.

## 4. De dónde salen las noticias (probado el 2026-11-07, todas responden)
| Fuente | Tipo |
|---|---|
| UPI Odd News (RSS) | Noticias raras, en inglés |
| Sky News "Strange" (RSS) | Noticias raras, Reino Unido |
| Reddit r/nottheonion (RSS) | Lo absurdo pero real, con votos de la gente como señal de interés |
| Google News (búsquedas de "bizarre", "viral", "insólito"...) | Inglés y español, con filtro de último día |
| Google Trends (EE. UU., México y otros) | Qué está buscando la gente hoy |
| Guardian, NPR | Verificación con medios grandes |

**Cómo se elige la noticia del día:**
1. Un script de Python (sin IA) junta unos 200 titulares, agrupa los que hablan de lo mismo y les pone puntaje: en cuántos medios sale, votos en Reddit, si coincide con Google Trends y qué tan nuevo es.
2. Un subagente barato de Claude Code filtra los 20 mejores con la línea editorial y devuelve los 5 mejores con: por qué es viral, qué tan visual es para recrearlo en bloques y 2 fuentes.
3. Por ahora **tú confirmas** cuál se hace (1 minuto). Más adelante puede ser automático.

## 5. Dos idiomas
Primero se escribe el guion en **español** y después se **adapta** al inglés (no se traduce literal: los chistes y las referencias cambian). El render es el mismo: solo cambian la voz y los subtítulos; el lip-sync se recalcula con la otra voz. Son dos canales distintos, uno por idioma.

## 6. Flujo diario (objetivo)
1. 07:00, automático: buscar noticias y proponer 5 (script + subagente).
2. Eliges una.
3. El subagente escribe `guion.json` en ES y EN; Python lo valida.
4. **Revisas los hechos** (2 min).
5. Voz → tiempos por palabra → lip-sync → Blender → sonido → QA → dos MP4.
6. Subes los videos. El domingo se arma la recopilación con los Shorts de la semana.
