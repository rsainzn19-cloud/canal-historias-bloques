"""Prueba de acciones y ropa v7.
  blender --background --factory-startup --python prueba_acciones_v7.py -- acciones [filtro,...]
  blender --background --factory-startup --python prueba_acciones_v7.py -- trajes
Salida: D:\\CanalNoticias\\pipeline\\salida\\pruebas_v7\\acciones\\frames\\<nombre>_<vista>_<n>.png (luego hojas.py arma las hojas)."""
import sys, os, math
sys.path.insert(0, r"D:\CanalNoticias\blender\scripts")
import bpy
import voxel_lib as vx
import gente, gente_v7
from voxel_lib import V, mat

OUT = r"D:\CanalNoticias\pipeline\salida\pruebas_v7\acciones\frames"; os.makedirs(OUT, exist_ok=True)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["acciones"]
modo = args[0]; filtro = args[1].split(",") if len(args) > 1 else None

TRAJES = {
    "marinero": dict(uniforme="marinero", sombrero="marinero", piel="#e8b48f", pelo="#6b4a2f"),
    "oficial": dict(uniforme="almirante", sombrero="oficial", pelo="#8a8a8a", bigote=True),
    "almirante": dict(uniforme="almirante", pelo="#c8c8c8", estilo_pelo="raya"),
    "overol": dict(uniforme="overol", camisa="#c9503c", pelo="#4a3020", piel="#c58c66"),
    "vestido": dict(vestido=True, camisa="#7b4fa6", estilo_pelo="largo", pelo="#3a2414"),
    "largo_rubio": dict(estilo_pelo="largo", pelo="#d9b45a", camisa="#3f7f6a"),
    "audifonos": dict(audifonos=True, lentes=True, camisa="#f4f1ea", corbata="#26305e", pelo="#2a1a10", sombrero=None),
    "lentes_fedora": dict(lentes=True, sombrero="fedora", camisa="#d9d2c0", corbata="#7a2a2a"),
    "marinero_largo": dict(uniforme="marinero", estilo_pelo="largo", sombrero="marinero", pelo="#7a3a1a"),
    "base": dict(),
}

def pintar_set(col):
    madera = mat("#6b4a2f", .05); oscuro = mat("#4a331f", .05)
    vx.box("mesa", 24, 1.2, 10, 0, 11.4, 8.5, madera, col)
    for sx in (-11, 11): vx.box(f"pata{sx}", 1.4, 10.8, 1.4, sx, 5.4, 12.5, oscuro, col)
    vx.box("silla_asiento", 9, 1, 9, 0, 6.5, -1, oscuro, col)
    vx.box("silla_resp", 9, 8, 1, 0, 11, -5, oscuro, col)

def escena(cfg, nombre="p", mesa=True):
    vx.escena_limpia("T"); vx._mats.clear(); col = vx.coll("Set")
    cam, tgt = vx.set_estandar(col, cam_pos=(10, 15, 36), cam_obj=(0, 14.5, 2), lens=40)
    cam.data.dof.use_dof = False
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"
    if hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"): sc.eevee.taa_render_samples = 6
    if mesa: pintar_set(col)
    r = gente.persona(nombre, cfg, col, 0, 0)
    return sc, cam, tgt, r

VISTAS = {"frente": ((10, 15, 36), (0, 14.5, 2)), "lado": ((46, 15, 5), (0, 14.5, 5)), "atras": ((-9, 15, -36), (0, 14.5, -2))}

def render(sc, cam, tgt, r, f, nombre, vista, idx):
    sc.frame_set(f); dz = r.location.z / vx.S
    cp, co = VISTAS[vista]
    cam.location = V(cp[0], cp[1] + dz, cp[2]); tgt.location = V(co[0], co[1] + dz, co[2])
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, f"{nombre}_{vista}_{idx}.png"); bpy.ops.render.render(write_still=True)

# nombre: (accion, kwargs, traje, sentado, setup)
ACC = {
    "operar": ("operar", {}, "overol", False), "teclear": ("teclear", {}, "audifonos", False),
    "teclear_sentado": ("teclear", {}, "audifonos", True), "leer": ("leer", {}, "lentes_fedora", False),
    "leer_sentado": ("leer", {}, "vestido", True), "firmar": ("firmar", {}, "oficial", False),
    "firmar_sentado": ("firmar", {}, "base", True), "sellar": ("sellar", {}, "almirante", False),
    "levanta_mano": ("levanta_mano", {}, "marinero", False), "saludo": ("saludo", {}, "marinero", False),
    "aplaude": ("aplaude", {}, "vestido", False), "carga": ("carga", {}, "overol", False),
    "come": ("come", {}, "largo_rubio", False), "abanica": ("abanica", {}, "vestido", False),
    "sube_escalera": ("sube_escalera", {"alto": 20}, "overol", False), "baja": ("baja", {}, "overol", False),
    "entrega": ("entrega", {}, "base", False), "recibe": ("recibe", {}, "marinero_largo", False),
    "extiende_mano": ("extiende_mano", {}, "oficial", False), "arrulla": ("arrulla", {}, "vestido", False),
    "cabizbajo": ("cabizbajo", {}, "marinero", False), "sienta": ("sienta", {}, "base", False),
    "levanta": ("levanta", {}, "base", True), "pone": ("pone", {}, "largo_rubio", False),
    "sienta_alto10": ("sienta", {"alto": 10}, "base", False),
}

if modo == "acciones":
    F0, F1 = 22, 82
    for nombre, (acc, kw, traje, sentado) in ACC.items():
        if filtro and nombre not in filtro: continue
        sc, cam, tgt, r = escena(TRAJES[traje], mesa=nombre not in ("sube_escalera", "baja"))
        if sentado:
            gente_v7.ACCIONES["sienta"](r, 1, 18); sc.frame_set(1)
        if nombre == "baja":
            r.location = V(0, 20, 0); r.keyframe_insert("location", frame=1)
        gente_v7.ACCIONES[acc](r, F0, F1, **kw)
        gente.vida(r, seed=3)
        fr = [F0, F0 + 12, F0 + 30, F0 + 46, F1]
        for vista in ("frente", "lado"):
            for i, f in enumerate(fr): render(sc, cam, tgt, r, f, nombre, vista, i)
        print("OK", nombre)
elif modo == "trajes":
    for nombre, cfg in TRAJES.items():
        if filtro and nombre not in filtro: continue
        sc, cam, tgt, r = escena(cfg, mesa=False)
        for i, vista in enumerate(("frente", "lado", "atras")): render(sc, cam, tgt, r, 1, "traje_" + nombre, vista, i)
        print("OK", nombre)
