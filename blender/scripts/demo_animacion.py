"""Demo de 4 s (120 frames a 30 fps): encendido, mirada, parpadeo, habla, toma de sorpresa y feliz.
Uso: blender --background NEXO.blend --python demo_animacion.py -- [render]
"""
import bpy, sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import nexo_anim as na

sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 120

# 1-16  encendido (apagado -> línea -> ojos -> listo), cuerpo caído
na.expresion(1, "apagado"); na.antena(1, 0)
na.rot(1, "cabeza", x=.45, y=0, z=0); na.rot(1, "cuerpo", x=.06)
na.rot(1, "brazo.L", x=.15, z=-.02); na.rot(1, "brazo.R", x=.15, z=.02)
na.expresion(9, "enciende_linea"); na.expresion(13, "enciende_ojos")
na.rot(15, "cabeza", x=.45)
na.expresion(16, "enciende_listo"); na.antena(16, 2.5)
na.rot(19, "cabeza", x=-.16); na.rot(28, "cabeza", x=0)
na.rot(16, "cuerpo", x=.06); na.rot(22, "cuerpo", x=0)
na.rot(16, "brazo.L", x=.15, z=-.02); na.rot(16, "brazo.R", x=.15, z=.02)
na.rot(23, "brazo.L", x=0, z=-.08); na.rot(23, "brazo.R", x=0, z=.08)

# 30-49  neutral, mirada a un lado (cabeza sigue 4 frames después) y parpadeo de 2 frames
na.expresion(30, "neutral")
na.mirada(36, "izq"); na.mirada(44, "centro")
na.parpadeo(48)

# 50-80  habla: boca cada 2-4 frames, gesto con el brazo derecho y cabeceo leve
na.hablar(50, 80, seed=3)
na.rot(50, "brazo.R", x=0); na.rot(54, "brazo.R", x=-.7); na.rot(62, "brazo.R", x=-1.0); na.rot(70, "brazo.R", x=-.6); na.rot(82, "brazo.R", x=0)
for f, v in ((50, 0), (56, .05), (62, -.03), (68, .05), (74, -.02), (80, 0)): na.rot(f, "cabeza", x=v)

# 88-110  toma de sorpresa: anticipación, cambio de cara en 1 frame, tirón, salto y pausa en movimiento
na.toma(86, "sorpresa", cabeza_final=-.2, brazos=2.3)
na.salto(86, 0); na.salto(90, .0); na.salto(94, .18); na.salto(100, 0)
na.rot(95, "cabeza", z=0); na.rot(104, "cabeza", z=.05)   # pausa que sigue moviéndose

# 110-120  feliz
na.expresion(110, "feliz")
na.rot(110, "brazo.L", z=-2.3); na.rot(110, "brazo.R", z=2.3); na.rot(116, "brazo.L", z=-.3); na.rot(116, "brazo.R", z=.3)
na.rot(110, "cabeza", x=-.2, z=.05); na.rot(116, "cabeza", x=-.06, z=0)

na.constante()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath.replace("NEXO.blend", "NEXO_demo.blend"), compress=True)

if "render" in sys.argv:
    out = os.path.join(os.path.dirname(bpy.data.filepath), "renders", "demo", "f_")
    sc.render.filepath = out; sc.render.resolution_percentage = 50
    sc.render.image_settings.file_format = "PNG"
    if hasattr(sc.eevee, "taa_render_samples"): sc.eevee.taa_render_samples = 16
    bpy.ops.render.render(animation=True)
print("DEMO_OK")
