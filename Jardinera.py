import math
import random

from OpenGL.GL import *

from FigurasDecoracion import matriz_colapsada, prisma, esfera_lowpoly

COLORES_FLORES = [(0.95, 0.35, 0.40), (0.98, 0.80, 0.25), (0.75, 0.45, 0.85), (0.98, 0.98, 0.95)]


class Jardinera:
    """Jardinera redonda de concreto con pasto, arbusto y flores de colores."""

    def __init__(self, x, z, radio=18.0, flores=True, arbusto=True, y=-10.0, semilla=0):
        self.Position = [float(x), float(y), float(z)]
        self.radio = radio
        self.flores = flores
        self.arbusto = arbusto
        self.semilla = semilla
        self.M_gl = matriz_colapsada(x, y, z)
        self.lista = 0

    def compilar(self):
        rng = random.Random(self.semilla)
        r = self.radio
        self.lista = glGenLists(1)
        glNewList(self.lista, GL_COMPILE)
        glColor3f(0.80, 0.78, 0.74)            # borde de concreto
        prisma(0, 0, 0, r, r, 8.0, 12)
        glColor3f(0.36, 0.58, 0.26)            # pasto
        prisma(0, 8.0, 0, r - 2.5, r - 2.5, 0.6, 12)
        if self.arbusto:
            glColor3f(0.30, 0.55, 0.28)
            esfera_lowpoly(0, 12.0, 0, r * 0.45, r * 0.38, r * 0.45)
        if self.flores:
            n = int(r * 0.8)
            for i in range(n):
                a = 2.0 * math.pi * i / n + rng.uniform(-0.1, 0.1)
                d = r * rng.uniform(0.62, 0.78)
                glColor3f(*rng.choice(COLORES_FLORES))
                esfera_lowpoly(d * math.cos(a), 10.0, d * math.sin(a), 2.6, 2.2, 2.6, detalle=0)
        glEndList()

    def draw(self):
        if not self.lista:
            self.compilar()
        glPushMatrix()
        glMultMatrixf(self.M_gl)
        glCallList(self.lista)
        glPopMatrix()
