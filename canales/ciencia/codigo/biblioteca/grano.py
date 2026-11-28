"""Grano de papel sobre todo el frame (biblia §5: 2-4 % de opacidad).
Ruido fijo (no parpadea) con algo de fibra, generado una vez por semilla."""
import numpy as np
import cairo

_VIVOS = []


def superficie_grano(ancho=1080, alto=1920, opacidad=0.03, semilla=7):
    rng = np.random.default_rng(semilla)
    ruido = rng.random((alto, ancho)).astype(np.float32)
    # fibra: ruido estirado en horizontal, muy suave
    fibra = rng.random((alto // 6 + 1, ancho // 40 + 1)).astype(np.float32)
    fibra = np.kron(fibra, np.ones((6, 40), np.float32))[:alto, :ancho]
    v = 0.7 * ruido + 0.3 * fibra
    # mitad de los píxeles aclaran, mitad oscurecen -> dos capas
    oscuro = np.clip((0.5 - v) * 2, 0, 1) * opacidad
    claro = np.clip((v - 0.5) * 2, 0, 1) * opacidad * 0.8
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, ancho)
    buf = np.zeros((alto, stride // 4, 4), np.uint8)
    # premultiplicado: oscuro = negro con alfa; claro = blanco con alfa
    a = oscuro + claro
    blanco = claro * 255
    buf[:, :ancho, 0] = blanco.astype(np.uint8)
    buf[:, :ancho, 1] = blanco.astype(np.uint8)
    buf[:, :ancho, 2] = blanco.astype(np.uint8)
    buf[:, :ancho, 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    sup = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32,
                                             ancho, alto, stride)
    _VIVOS.append(buf)
    return sup
