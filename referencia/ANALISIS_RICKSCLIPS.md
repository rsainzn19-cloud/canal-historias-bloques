# Análisis: cinematografía de @RicksClips3000 (Shorts)

Revisado 2026-11-08. Son los 10 Shorts con más vistas del canal (9 a 32 millones), excluyendo uno marcado `#movie`: 15,896 cuadros procesados uno por uno. Hojas por Short en `referencia/videos/ricks/<id>/hoja.jpg`; datos en `analisis.json`.

**Límites de la medición:** los cortes son estimados (detecto cuándo la imagen deja de parecerse a sí misma); en una muestra de 20 s coincidieron razonablemente con lo visto a ojo, pero sobran y faltan algunos. `RVnC1DSfK30` (11 s) es otro formato, de comedia, y no entra en los promedios. No puedo saber con qué herramientas hacen sus modelos o fondos.

## Datos (9 Shorts de historia)
| Medida | Ellos | Microondas v7 |
|---|---|---|
| Duración | 39-65 s (mayoría ~60-65) | 99.9 s |
| Duración media de toma | 1.5 s (mediana de medias) | 1.47 s |
| Toma típica (mediana) | ~0.8 s | no medida igual |
| Movimiento (cambio mediano) | 6.3 (3.4-9.5) | 5.09 |
| Voz | 3.4-3.8 palabras/s | ~3.1 |
| Tomas con acercamiento o alejamiento | ~72 % | casi todas |
| Tomas con giro de cámara (roll) | ~29 % | casi ninguna |
| Zoom típico por toma | 16-40 % | parecido |

## Lo que define su look
1. **Personaje simple, mundo riquísimo.** Muñeco de líneas con cabeza redonda y cara exagerada, sobre escenarios muy detallados. El detalle va en el mundo y el personaje es barato de animar.
2. **Color saturado por escena.** Paletas muy vivas y contrastadas: naranja contra azul, atardeceres, interiores de colores puros. Cada escena tiene su identidad de color. Nada de sepia.
3. **Lentes muy abiertas y objetos en primer plano.** Cañones, barriles, botones gigantes cerca de la cámara, con el personaje detrás. Mucha profundidad y contrapicados.
4. **Saltos de escala entre tomas.** De un detalle extremo a un plano enorme y de vuelta (reloj → persona → cuarto).
5. **El texto vive dentro del mundo.** Letreros, etiquetas y calendarios explican todo: "HOT SHOT", "POWDER", "CAREER DEVELOPMENT ROOM", "FIRE". Sobre la imagen solo va un subtítulo pequeño de 1-2 palabras.
6. **Tomas largas solo para revelar.** Casi todo dura menos de un segundo, y de vez en cuando una toma de 4-7 s hace un gran acercamiento.
7. **Roll sutil.** Una de cada tres tomas inclina o gira un poco la cámara.

## Guion
- Abre con una acción concreta y rara, sin presentación: "He put a bronze ball in a dragon's mouth…", "They buried a man alive with a bell…". También hipótesis directas: "If your ship got hit by a cannonball…".
- Puente constante en la segunda frase: "You see,".
- Termina en el remate, sin pedir suscripción.

## Qué aplicar (sin copiar su personaje ni su estilo)
| Prioridad | Cambio | Dónde |
|---|---|---|
| 1 | Quitar la sepia y dar a cada escena una paleta saturada propia | `montar.py`, sets, luz por toma |
| 2 | Lente abierta (18-24 mm) con objeto en primer plano en muchas tomas | planos del guion |
| 3 | Texto dentro del mundo: letreros y calendarios; menos texto grande encima | sets, `montar.py` |
| 4 | Roll de ±3-8° en 1 de cada 3 tomas | `aplicar_mov` / cámara |
| 5 | Alternar detalle extremo y plano enorme a propósito | guion |
| 6 | Bajar a ~62-70 s y voz a ~3.6 palabras/s (TikTok paga más de 1 minuto) | guionista |
| 7 | Gancho con acción concreta en primera frase y remate final sin despedida | `prompts/escribir_historia.md` |
