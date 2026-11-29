from OpenGL.GL import *

from FigurasDecoracion import matriz_colapsada, prisma, caja, sombra_circular


class Farola:
    """Luminaria de banqueta. El brazo apunta hacia +X local;
    rot_y gira la farola para que la lampara quede sobre la calle."""

    lista = 0

    def __init__(self, x, z, rot_y=0.0, y=-10.0):
        self.Position = [float(x), float(y), float(z)]
        self.rot_y = rot_y
        self.M_gl = matriz_colapsada(x, y, z, rot_y)

    @classmethod
    def compilar(cls):
        if cls.lista:
            return cls.lista
        cls.lista = glGenLists(1)
        glNewList(cls.lista, GL_COMPILE)
        sombra_circular(0.0, 0.0, 10.0, alfa=0.25)
        # Base y poste
        glColor3f(0.22, 0.25, 0.28)
        prisma(0, 0, 0, 5.5, 4.5, 7.0, 8)
        glColor3f(0.30, 0.34, 0.38)
        prisma(0, 7, 0, 2.6, 2.0, 112.0, 8)
        # Brazo
        caja(0.0, 114.0, -1.5, 26.0, 118.0, 1.5)
        # Cabeza de la lampara
        glColor3f(0.25, 0.27, 0.30)
        caja(18.0, 112.0, -6.0, 36.0, 119.0, 6.0)
        # Foco con un poco de emision para que se vea encendido
        glColor3f(1.0, 0.93, 0.70)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0.75, 0.68, 0.45, 1.0))
        caja(20.0, 109.5, -4.5, 34.0, 112.0, 4.5)
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0.0, 0.0, 0.0, 1.0))
        glEndList()
        return cls.lista

    def draw(self):
        lista = self.compilar()
        glPushMatrix()
        glMultMatrixf(self.M_gl)
        glCallList(lista)
        glPopMatrix()
