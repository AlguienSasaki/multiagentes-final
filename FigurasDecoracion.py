# Figuras sencillas (estilo low-poly) que usan las clases de decoracion.
# Todas se dibujan con caras planas para que se note el sombreado por cara.

import math
import numpy as np
import pygame
from OpenGL.GL import *
from OpenGL.GLU import *


def cargar_textura_repetida(ruta_imagen):
    """Igual que cargar_textura de main.py, pero la imagen se repite (GL_REPEAT)
    y usa mipmaps para que no parpadee a lo lejos."""
    superficie = pygame.image.load(ruta_imagen)
    datos_imagen = pygame.image.tostring(superficie, "RGBA", 1)
    ancho, alto = superficie.get_rect().size

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    gluBuild2DMipmaps(GL_TEXTURE_2D, GL_RGBA, ancho, alto, GL_RGBA, GL_UNSIGNED_BYTE, datos_imagen)
    glBindTexture(GL_TEXTURE_2D, 0)
    return tex_id


def matriz_colapsada(x, y, z, rot_y=0.0, sx=1.0, sy=1.0, sz=1.0):
    """Matriz colapsada T(x, y, z) * Ry(rot_y) * S(sx, sy, sz), traspuesta para OpenGL.
    Es la misma forma que usa Semaforo.py."""
    rad = math.radians(rot_y)
    cr, sr = math.cos(rad), math.sin(rad)
    M = np.array([
        [sx * cr,  0.0, sz * sr, x],
        [0.0,      sy,  0.0,     y],
        [-sx * sr, 0.0, sz * cr, z],
        [0.0,      0.0, 0.0,     1.0],
    ], dtype=np.float32)
    return np.ascontiguousarray(M.T)


def normal_plana(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / m, ny / m, nz / m)


def triangulo(a, b, c):
    """Triangulo con normal plana (se llama dentro de glBegin(GL_TRIANGLES))."""
    glNormal3fv(normal_plana(a, b, c))
    glVertex3fv(a)
    glVertex3fv(b)
    glVertex3fv(c)


def caja(x0, y0, z0, x1, y1, z1):
    """Caja alineada a los ejes, sin textura."""
    glBegin(GL_QUADS)
    glNormal3f(0, 1, 0)
    glVertex3f(x0, y1, z0); glVertex3f(x0, y1, z1); glVertex3f(x1, y1, z1); glVertex3f(x1, y1, z0)
    glNormal3f(0, -1, 0)
    glVertex3f(x0, y0, z0); glVertex3f(x1, y0, z0); glVertex3f(x1, y0, z1); glVertex3f(x0, y0, z1)
    glNormal3f(0, 0, 1)
    glVertex3f(x0, y0, z1); glVertex3f(x1, y0, z1); glVertex3f(x1, y1, z1); glVertex3f(x0, y1, z1)
    glNormal3f(0, 0, -1)
    glVertex3f(x1, y0, z0); glVertex3f(x0, y0, z0); glVertex3f(x0, y1, z0); glVertex3f(x1, y1, z0)
    glNormal3f(1, 0, 0)
    glVertex3f(x1, y0, z1); glVertex3f(x1, y0, z0); glVertex3f(x1, y1, z0); glVertex3f(x1, y1, z1)
    glNormal3f(-1, 0, 0)
    glVertex3f(x0, y0, z0); glVertex3f(x0, y0, z1); glVertex3f(x0, y1, z1); glVertex3f(x0, y1, z0)
    glEnd()


def paredes_texturizadas(x0, y0, z0, x1, y1, z1, rep_x, rep_z, rep_y, v0=0.0):
    """Las 4 paredes de una caja con textura.
    rep_x / rep_z: cuantas veces se repite la textura a lo ancho de cada pared.
    rep_y: cuantas veces se repite a lo alto (v0 permite continuar la textura)."""
    v1 = v0 + rep_y
    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    glTexCoord2f(0, v0); glVertex3f(x0, y0, z1)
    glTexCoord2f(rep_x, v0); glVertex3f(x1, y0, z1)
    glTexCoord2f(rep_x, v1); glVertex3f(x1, y1, z1)
    glTexCoord2f(0, v1); glVertex3f(x0, y1, z1)
    glNormal3f(0, 0, -1)
    glTexCoord2f(0, v0); glVertex3f(x1, y0, z0)
    glTexCoord2f(rep_x, v0); glVertex3f(x0, y0, z0)
    glTexCoord2f(rep_x, v1); glVertex3f(x0, y1, z0)
    glTexCoord2f(0, v1); glVertex3f(x1, y1, z0)
    glNormal3f(1, 0, 0)
    glTexCoord2f(0, v0); glVertex3f(x1, y0, z1)
    glTexCoord2f(rep_z, v0); glVertex3f(x1, y0, z0)
    glTexCoord2f(rep_z, v1); glVertex3f(x1, y1, z0)
    glTexCoord2f(0, v1); glVertex3f(x1, y1, z1)
    glNormal3f(-1, 0, 0)
    glTexCoord2f(0, v0); glVertex3f(x0, y0, z0)
    glTexCoord2f(rep_z, v0); glVertex3f(x0, y0, z1)
    glTexCoord2f(rep_z, v1); glVertex3f(x0, y1, z1)
    glTexCoord2f(0, v1); glVertex3f(x0, y1, z0)
    glEnd()


def prisma(cx, y0, cz, radio_inf, radio_sup, alto, lados=8, tapas=True):
    """Prisma / cilindro / cono low-poly sobre el eje Y."""
    y1 = y0 + alto
    abajo = []
    arriba = []
    for i in range(lados):
        a = 2.0 * math.pi * i / lados
        abajo.append((cx + radio_inf * math.cos(a), y0, cz + radio_inf * math.sin(a)))
        arriba.append((cx + radio_sup * math.cos(a), y1, cz + radio_sup * math.sin(a)))
    glBegin(GL_TRIANGLES)
    for i in range(lados):
        j = (i + 1) % lados
        if radio_sup > 0.0:
            triangulo(abajo[i], arriba[j], abajo[j])
            triangulo(abajo[i], arriba[i], arriba[j])
        else:
            triangulo(abajo[i], (cx, y1, cz), abajo[j])
    if tapas:
        for i in range(lados):
            j = (i + 1) % lados
            triangulo((cx, y0, cz), abajo[i], abajo[j])
            if radio_sup > 0.0:
                triangulo((cx, y1, cz), arriba[j], arriba[i])
    glEnd()


# Icosaedro de 20 caras (detalle 0) o subdividido una vez, 80 caras (detalle 1)
_ESFERAS = {}


def _crear_esfera(detalle):
    t = (1.0 + math.sqrt(5.0)) / 2.0
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
         (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    v = [tuple(c / math.sqrt(1 + t * t) for c in p) for p in v]
    caras = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4),
             (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
             (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    tris = []
    for a, b, c in caras:
        pa, pb, pc = v[a], v[b], v[c]
        if detalle == 0:
            tris.append((pa, pb, pc))
            continue
        mitad = []
        for p, q in ((pa, pb), (pb, pc), (pc, pa)):
            m = [(p[k] + q[k]) / 2.0 for k in range(3)]
            n = math.sqrt(sum(x * x for x in m))
            mitad.append(tuple(x / n for x in m))
        ab, bc, ca = mitad
        tris += [(pa, ab, ca), (pb, bc, ab), (pc, ca, bc), (ab, bc, ca)]
    # Ordenamos los vertices para que todas las normales apunten hacia afuera
    ordenados = []
    for a, b, c in tris:
        n = normal_plana(a, b, c)
        centro = [(a[k] + b[k] + c[k]) / 3.0 for k in range(3)]
        if n[0] * centro[0] + n[1] * centro[1] + n[2] * centro[2] < 0:
            b, c = c, b
        ordenados.append((a, b, c))
    return ordenados


def esfera_lowpoly(cx, cy, cz, rx, ry, rz, detalle=1):
    """Esfera facetada (sirve para copas de arboles, arbustos y flores)."""
    if detalle not in _ESFERAS:
        _ESFERAS[detalle] = _crear_esfera(detalle)
    glBegin(GL_TRIANGLES)
    for tri in _ESFERAS[detalle]:
        a, b, c = [(cx + p[0] * rx, cy + p[1] * ry, cz + p[2] * rz) for p in tri]
        triangulo(a, b, c)
    glEnd()


def sombra_circular(cx, cz, radio, y=0.6, alfa=0.22, lados=16):
    """Sombra suave en el piso (disco negro semitransparente)."""
    glPushAttrib(GL_ENABLE_BIT | GL_DEPTH_BUFFER_BIT | GL_CURRENT_BIT)
    glDisable(GL_LIGHTING)
    glDisable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDepthMask(GL_FALSE)
    glEnable(GL_POLYGON_OFFSET_FILL)
    glPolygonOffset(-1.0, -2.0)
    glBegin(GL_TRIANGLE_FAN)
    glColor4f(0.0, 0.0, 0.0, alfa)
    glVertex3f(cx, y, cz)
    glColor4f(0.0, 0.0, 0.0, 0.0)
    for i in range(lados + 1):
        a = 2.0 * math.pi * i / lados
        glVertex3f(cx + radio * math.cos(a), y, cz + radio * math.sin(a))
    glEnd()
    glPopAttrib()
