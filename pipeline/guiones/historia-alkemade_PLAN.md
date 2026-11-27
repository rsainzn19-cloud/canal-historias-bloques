# Alkemade: plan para aprobar (2026-11-19)

Fuentes leídas completas:
- RAF Museum, "The Indestructible Alkemade" (2014): https://www.rafmuseum.org.uk/blog/the-indestructible-alkemade/
- Bomber Command Museum of Canada: https://bombercommandmuseumarchives.ca/s,alkemade.html
- Wikipedia: https://en.wikipedia.org/wiki/Nicholas_Alkemade

Formato: historia real de ~95 s, 26 líneas, ~320 palabras. Cierra con la frase del título, como el Onoda de Aquish.

## Narración (español)
| # | Línea | Tomas (gente haciendo lo que se narra) |
|---|---|---|
| 0 | En 1944, un joven saltó de un avión en llamas sin paracaídas… desde cinco mil quinientos metros. | Bombardero en llamas de noche · silueta que cae de espaldas · **HUD de altura: 5,500 m** |
| 1 | Y sobrevivió. Esta es la historia de Nicholas Alkemade. | Él, sentado en la nieve, se sacude · etiqueta "Nicholas Alkemade" |
| 2 | Tenía veintiún años y era artillero de cola en un bombardero británico Lancaster. | Sube por la escotilla con casco y traje · se mete a la torreta |
| 3 | Su puesto era una burbuja de vidrio en la cola, tan apretada que no cabía con el paracaídas puesto. | Toma exterior de la torreta con él adentro, encogido · intenta acomodarse |
| 4 | Por eso lo guardaba atrás de él, dentro del avión. | Abre las puertitas y mete el paracaídas en su caja |
| 5 | La noche del veinticuatro de marzo volvían de bombardear Berlín… | Lancaster sobre las nubes · **primera persona**: sus manos en las 4 ametralladoras |
| 6 | …cuando un caza alemán los atacó desde abajo. | El caza sube por debajo · ráfagas de luz · él dispara (sacudida) |
| 7 | Las balas destrozaron el ala, el avión se incendió y el piloto gritó: ¡salten! | Ala que se rompe en bloques · fuego · piloto gritando por el radio |
| 8 | Alkemade abrió la puertita para sacar su paracaídas… y lo vio arder. | **Primera persona**: abre las puertas → la caja en llamas · su cara de horror |
| 9 | El fuego entró a la torreta y le empezó a quemar la ropa. | Llamas por las puertas · se golpea la manga |
| 10 | Tenía dos opciones: quemarse… o saltar sin paracaídas. | Pantalla dividida: fuego / vacío negro · él mira uno y otro |
| 11 | Eligió saltar. Giró la torreta y se dejó caer de espaldas a la noche. | Torreta gira · voltereta hacia atrás · **HUD: 5,500 m** |
| 12 | Caía de cabeza, a casi doscientos kilómetros por hora. | Caída con viento y nubes · **HUD bajando + "190 km/h"** |
| 13 | Arriba, su avión explotó. | Él cayendo en primer plano, explosión arriba |
| 14 | Y en algún momento, se desmayó. | Se le cierran los ojos · fundido a negro |
| 15 | Horas después, despertó en la nieve, mirando las estrellas. | Abre los ojos · estrellas entre pinos · **HUD: 0 m** |
| 16 | Unos pinos jóvenes lo habían frenado rama por rama, y cayó en casi medio metro de nieve. | Repetición: atraviesa ramas que se doblan · se hunde en la nieve |
| 17 | No tenía ni un hueso roto: solo quemaduras, cortadas y una rodilla torcida. | Se revisa brazos y piernas · se toca la rodilla y hace gesto de dolor |
| 18 | Lo primero que hizo fue… prender un cigarro. | Saca cajetilla, enciende, humo · sonrisa |
| 19 | Como no podía caminar, sopló su silbato hasta que unos campesinos lo encontraron. | Silba · faroles entre los árboles · lo cargan entre dos |
| 20 | En el hospital, la Gestapo lo interrogó, y cuando les contó la verdad… se rieron. | Cama de hospital · dos interrogadores de abrigo largo ríen |
| 21 | Creían que era un espía que había escondido su paracaídas. | Uno lo señala · él niega con la cabeza |
| 22 | Él les dijo: busquen mi arnés en el bosque. Todavía tiene los ganchos sin usar. | Soldados con linternas en el bosque de día · uno levanta el arnés |
| 23 | Y en los restos del avión encontraron la manija de su paracaídas, quemada en su caja. | Restos humeantes · alguien saca la manija · los interrogadores se miran serios |
| 24 | Le creyeron. Y le dieron un certificado que lo confirmaba, firmado por prisioneros británicos como testigos. | Campo de prisioneros: oficial lee frente a todos · tres prisioneros firman · él recibe el papel |
| 25 | Después de la guerra, en una fábrica de químicos, le cayó una viga de acero, recibió una descarga, respiró gas… | Fábrica: viga cae → bloque de polvo, él sale ileso · chispazo · nube verde |
| 26 | …y cuando le saltó ácido, se clavó de cabeza en un barril de cal. Sobrevivió a todo. | Chorro de la tubería · clavado en el barril · asoma la cabeza blanca |
| 27 | Y ese es el hombre que cayó cinco mil quinientos metros sin paracaídas… y vivió. | Viejo en la fábrica se cruza de brazos · corte a la caída · **HUD: 5,500 → 0** |

Datos dudosos que se dejaron fuera:
- Cuántos aviones había en el ataque (811 o 300).
- Si fue al centro del avión por el paracaídas (Wikipedia) o solo lo vio desde la torreta (museos). Se usa la versión de los museos.
- Que "despertó tres horas después": se dice "horas después".
- El certificado lo entregó un oficial alemán, pero las firmas visibles son de prisioneros británicos. Así se cuenta.
- Sin símbolos nazis: uniformes grises genéricos y abrigos largos.

## Lo que hay que construir
**Sets nuevos (6):**
1. `cielo_noche`: Lancaster de bloques en vuelo, caza bimotor, nubes, luna, fuego y explosión.
2. `torreta_cola`: torreta con 4 ametralladoras, marco de vidrio, puertitas y caja del paracaídas. Sirve para primera persona.
3. `bosque_nieve`: pinos jóvenes, nieve profunda, de noche y de día. Incluye un claro con restos del avión.
4. `hospital_meschede`: cama, lámpara, ventana.
5. `campo_prisioneros`: barracas, cerca de alambre, prisioneros formados.
6. `fabrica_quimica`: barriles, tubos, cárcamo, riel de acero colgado.

**Acciones nuevas:** `cae` (caída libre girando), `voltereta_atras`, `acostado`, `fuma`, `silba`, `dispara` (manos en las manijas, sacudida), `cargado_entre_dos`, `descarga` (temblor), `clavado`.

**Objetos nuevos:** Lancaster, caza, caja de paracaídas (y versión ardiendo), arnés, cigarro, silbato, farol, manija, barril de cal, viga, cama, ametralladoras.

**Efectos y montaje:**
- Fuego de bloques animado, explosión, trazadoras, nieve cayendo, nube de gas.
- **HUD de altura y velocidad**, nuevo en `montar.py`.
- **Planos en primera persona**, nuevos en el motor.

**Costo estimado:** es una fase grande, parecida a la v7 del microondas. Los 3 bloques (sets, acciones y objetos, motor y HUD) pueden ir en paralelo con subagentes. Después viene un borrador y el control.
