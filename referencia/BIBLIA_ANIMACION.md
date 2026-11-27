# Biblia de animación y expresiones

Fuente: la referencia completa (31 hojas de contacto, 756 planos), 11 momentos analizados cuadro a cuadro a 30 fps (`frames/expresiones/`) y una medición de movimiento sobre los 62 505 frames (`frames/motion.json`).
Complementa a [ANALISIS_ESTILO.md](ANALISIS_ESTILO.md), que cubre luz, color y cámara.

---

## 1. Timing medido

| Dato | Valor | Qué significa para nosotros |
|---|---|---|
| Velocidad real | **30 fps** (el 53 % de los frames a 60 fps son duplicados en pares) | Renderizar a 30 fps: es la mitad de trabajo que a 60 y se ve igual |
| Animación | Un dibujo nuevo por frame | Movimientos suaves, sin saltos |
| Pausas (holds) | 174 en total; mediana **0.45 s**; el 10 % dura más de 2 s | Después de cada reacción, congelar entre 0.3 y 0.6 s |
| Parpadeo | **2-3 frames** (0.07-0.1 s) | Cada 2-5 s, con intervalo al azar |
| Boca al hablar | Cambia cada **2-4 frames**; usa 3-4 formas | Basta con 4 formas de boca |
| Cambio de expresión | **1 frame**, sin dibujos intermedios | La cara cambia de golpe y el cuerpo hace la transición |
| Cortes | 1 cada 1.4 s de media; los picos coinciden con peleas y persecuciones | En un Short de 45 s, unos 25-35 planos |

## 2. Anatomía de una expresión en la referencia

Una cara son pocos píxeles sobre una cara del cubo:
- **Ojos:** un bloque blanco con pupila de 1×1 o 1×2. Para mostrar emoción se cambia el tamaño del blanco y la posición de la pupila.
- **Cejas:** una fila de píxeles oscuros encima de los ojos. Suben (sorpresa), se inclinan hacia el centro (enojo) o suben por el lado interior (preocupación).
- **Boca:** un rectángulo oscuro. Abierta lleva lengua roja abajo y a veces dientes arriba. Cerrada es una línea o directamente no hay boca.
- **Rubor:** dos píxeles rosados en las mejillas (ternura, vergüenza).

### Catálogo observado

| Expresión | Ojos | Cejas | Boca | Cabeza y cuerpo | Dónde verla |
|---|---|---|---|---|---|
| Neutral | Normales | Quietas | Línea o nada | Leve balanceo | Casi todos los planos |
| Hablando | Normales; la mirada cambia | Quietas | Rectángulo chico en 3 formas que se alternan | La cabeza gira despacio al hablar | 15:53-15:56 |
| Sorpresa / shock | Más blanco y pupila chica | Arriba | Abierta con lengua | La cabeza se va hacia atrás; la cámara empuja | 11:32.3, 16:24.7 |
| Grito / pánico | Muy abiertos | Arriba y juntas | Enorme | Retrocede, se cubre y tiembla | 9:39-9:41 |
| Mirada lateral | La pupila salta 1 px y vuelve | — | — | La cabeza sigue a la mirada unos frames después | 13:12-13:14 |
| Ternura | Normales | — | Pequeña | Rubor y cabeza inclinada | 11:56 |
| Determinación | Fijos | Bajas | Chica y cerrada | Plano fijo y contrapicado | 15:45 |
| Boca de objeto | — | — | La tapa de un cofre hace de boca gigante | Todo el cuerpo se dobla | 14:43 |
| Ojos que se encienden | Se prenden de golpe con brillo | — | — | Pausa y después el encendido | 14:44.6 |
| Glitch / cargado | Alterna entre textura completa y solo bordes brillantes cada 2-4 frames | — | — | Destellos de luz | 8:42 |

## 3. Reglas de actuación

1. **Pose a pose.** La cara cambia en 1 frame. El cuerpo hace la anticipación (2-3 frames hacia el lado contrario) y después la toma exagerada.
2. **Pausa en movimiento.** La expresión se queda fija entre 0.5 y 1 s mientras la cabeza sigue derivando un poco. Nunca hay quietud total (16:24.7-16:25.4).
3. **Los ojos guían.** La pupila salta primero y la cabeza la sigue 3-5 frames después.
4. **Estructura del gag:** acción, corte a primer plano en neutral, 0.3-0.4 s de espera, cambio a shock, el objeto pasa y corte a plano general (11:31.7-11:32.9).
5. **La cámara también actúa:** acercamiento rápido con leve temblor en el shock, contrapicado para el héroe y órbita lenta en las pausas (14:32).
6. **Cuerpos rígidos.** Nada se deforma. La exageración sale de rotar la cabeza (hasta unos 30°), saltar, levantar los brazos y los efectos.
7. **Efectos de apoyo:** flash blanco de 1-2 frames en los golpes (9:43.9, 11:18.4), partículas de cubitos, estelas blancas y espirales de viento.

## 4. Traducción a NEXO (visor LED)

| Elemento de la referencia | En NEXO |
|---|---|
| Ojos blancos con pupila | Bloques LED; el destello marca hacia dónde mira |
| Cejas de píxel | Barras LED encima de los ojos |
| Boca con lengua | Contorno o relleno LED; al hablar, una onda de audio |
| Rubor | Píxeles rosados en el visor |
| Color de piel o ropa | **Color del visor según la emoción** |
| Glitch del creeper cargado | Expresión "Glitch" para errores, bulos y noticias absurdas |
| Ojos del gólem que se encienden | Expresión "Encendido" para abrir cada Short |

Colores del visor: cian para lo neutral, naranja para el enojo, azul para la tristeza, rosa para el amor, rojo para las alertas y verde para el dinero.

**Las 15 expresiones de NEXO:** neutral, hablando, sorpresa, pánico, feliz, risa, escéptico, enojado, triste, amor, alerta, dinero, glitch, encendido y, como extra, la mirada lateral, que funciona sola en neutral y al hablar.

## 5. Vestuario de NEXO

La ropa cambia según el tema del Short. **La silueta base no cambia nunca:** cabeza cúbica, auriculares naranjas, antena ON AIR y visor.

| Traje | Tema |
|---|---|
| Traje y corbata | Política y economía |
| Impermeable y sombrero de lluvia | Clima |
| Gorro y delantal de chef | Comida |
| Bata y gafas de laboratorio | Ciencia y salud |
| Gorra y camiseta | Deportes |
| Sombrero y gabardina | Crimen y misterio |
| Casco y mochila de astronauta | Espacio |

Los demás personajes (Don Octavio, Rufo, Capi y Pingo) forman el **reparto**: aparecen como invitados, testigos o expertos según la noticia. El vestuario también abre una línea de producto: accesorios de peluche que se venden aparte.

## 6. Consecuencias para el pipeline
- Renderizar a 30 fps.
- Las expresiones son **imágenes del visor (26×16 px)**. En Blender, un solo material cambia de imagen según un número de expresión, y eso se puede automatizar desde el guion.
- Lip-sync: Rhubarb da la intensidad y se traduce a las 4 formas de onda.
- Cada Short debería tener entre 1 y 3 tomas de reacción (pausa más cambio de expresión) y un "Encendido" al principio como marca del canal.
