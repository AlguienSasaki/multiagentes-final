from OpenGL.GL import *

from FigurasDecoracion import matriz_colapsada, caja, sombra_circular


class Banca:
    """Banca de parque. El asiento esta a lo largo de X local y mira hacia +Z local."""

    lista = 0

    def __init__(self, x, z, rot_y=0.0, y=-10.0):
        self.Position = [float(x), float(y), float(z)]
        self.M_gl = matriz_colapsada(x, y, z, rot_y)

    @classmethod
    def compilar(cls):
        if cls.lista:
            return cls.lista
        cls.lista = glGenLists(1)
        glNewList(cls.lista, GL_COMPILE)
        sombra_circular(0.0, 0.0, 24.0, alfa=0.18)
        # Patas de metal
        glColor3f(0.20, 0.21, 0.24)
        for px in (-17.0, 17.0):
            caja(px - 1.2, 0.0, -6.0, px + 1.2, 10.0, 6.0)
            caja(px - 1.2, 10.0, -7.5, px + 1.2, 24.0, -5.5)
        # Tablas del asiento y del respaldo
        glColor3f(0.66, 0.45, 0.26)
        for i in range(3):
            z0 = -5.5 + i * 4.0
            caja(-21.0, 10.0, z0, 21.0, 11.8, z0 + 3.2)
        for i in range(2):
            y0 = 15.0 + i * 5.0
            caja(-21.0, y0, -7.2, 21.0, y0 + 3.5, -5.8)
        glEndList()
        return cls.lista

    def draw(self):
        lista = self.compilar()
        glPushMatrix()
        glMultMatrixf(self.M_gl)
        glCallList(lista)
        glPopMatrix()
