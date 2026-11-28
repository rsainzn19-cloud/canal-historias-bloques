# NEXO en Blender

Blender 5.2.3 LTS · Eevee · 1080×1920 (Shorts) · 30 fps · color "Khronos PBR Neutral".

## Archivos
| Archivo | Qué es |
|---|---|
| `NEXO.blend` | Modelo, rig, trajes, set, luces y cámara vertical (sin animación) |
| `NEXO_demo.blend` | Igual, con la demo de 4 s ya animada |
| `renders/NEXO_demo.mp4` | La demo renderizada (540×960) |
| `texturas/visor_estados.png` | Hoja con los 28 estados del visor y su número |
| `scripts/generar_visor.py` | Genera el atlas del visor (con Python normal y PIL) |
| `scripts/construir_nexo.py` | Reconstruye `NEXO.blend` desde cero |
| `scripts/nexo_anim.py` | Funciones de animación: expresión, toma, mirada, parpadeo, hablar, salto, traje |
| `scripts/demo_animacion.py` | Ejemplo de uso de `nexo_anim` |
| `scripts/render_prueba.py` | Renders fijos de expresiones y trajes |

## Controles (objeto `NEXO_rig`, panel de propiedades personalizadas)
- **expresion** (0-27): el número del estado en `visor_estados.png`. Se anima con keyframes constantes.
- **traje** (0-7): 0 sin traje, 1 traje y corbata, 2 impermeable, 3 chef, 4 laboratorio, 5 deportes, 6 detective, 7 astronauta.
- **antena** (0-10): brillo de la luz ON AIR.

## Huesos
`raiz` → `cuerpo` → `cabeza` → `antena`, más `brazo.L/R` y `pierna.L/R`. Las piezas son rígidas (cajas emparentadas a huesos, sin pesos).
- `cabeza.x` + mira hacia abajo · `cabeza.y` gira · `cabeza.z` ladea
- `brazo.L.z` − y `brazo.R.z` + levantan hacia afuera · `brazo.*.x` − levanta hacia adelante
- `cuerpo.x` + se inclina hacia adelante

## Comandos
```
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python scripts\construir_nexo.py
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background NEXO.blend --python scripts\demo_animacion.py -- render
```
Renderizar la demo a 540×960 tarda unos 26 s para 120 frames (0.2 s por frame).

## Reglas de animación aplicadas (ver `canales/historia/BIBLIA.md` (§8))
Cara que cambia en 1 frame · anticipación de 3 frames y tirón · parpadeo de 2 frames · boca cada 2-4 frames · los ojos se mueven antes que la cabeza · pausas que siguen moviéndose.
