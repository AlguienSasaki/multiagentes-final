from OpenGL.GL import *

from FigurasDecoracion import matriz_colapsada, prisma, esfera_lowpoly, sombra_circular

COLOR_TRONCO = (0.45, 0.31, 0.20)


class Arbol:
    """Arbol low-poly. Tipos: 'frondoso', 'pino', 'arbusto' y 'redondo'
    ('redondo' tiene muy pocas caras y se usa en los bosques del paisaje).
    La geometria se compila una sola vez por tipo (display list) y cada arbol
    solo guarda su matriz colapsada T * Ry * S y el color de su copa."""

    listas = {}  # tipo -> (lista_tronco, lista_copa)

    def __init__(self, x, y, z, escala=1.0, tipo="frondoso",
                 color_copa=(0.40, 0.66, 0.30), rot_y=0.0, sombra=True):
        self.Position = [float(x), float(y), float(z)]
        self.escala = escala
        self.tipo = tipo
        self.color_copa = color_copa
        self.sombra = sombra
        self.M_gl = matriz_colapsada(x, y, z, rot_y, escala, escala, escala)

    @classmethod
    def compilar(cls, tipo):
        if tipo in cls.listas:
            return cls.listas[tipo]
        tronco = glGenLists(1)
        copa = glGenLists(1)

        glNewList(tronco, GL_COMPILE)
        if tipo == "pino":
            prisma(0, 0, 0, 4.0, 3.0, 20.0, 6)
        elif tipo == "frondoso":
            prisma(0, 0, 0, 4.5, 3.0, 34.0, 6)
            prisma(0, 22, 0, 2.0, 1.2, 14.0, 5)  # rama
        elif tipo == "redondo":
            prisma(0, 0, 0, 4.0, 3.0, 30.0, 5)
        glEndList()

        glNewList(copa, GL_COMPILE)
        if tipo == "pino":
            prisma(0, 14, 0, 21.0, 0.0, 36.0, 7)
            prisma(0, 32, 0, 16.0, 0.0, 34.0, 7)
            prisma(0, 50, 0, 10.0, 0.0, 30.0, 7)
        elif tipo == "frondoso":
            esfera_lowpoly(0, 52, 0, 23.0, 20.0, 23.0)
            esfera_lowpoly(9, 40, 7, 15.0, 13.0, 15.0)
            esfera_lowpoly(-10, 42, -5, 14.0, 12.0, 14.0)
        elif tipo == "redondo":
            esfera_lowpoly(0, 50, 0, 24.0, 22.0, 24.0, detalle=0)
            esfera_lowpoly(6, 36, 4, 16.0, 13.0, 16.0, detalle=0)
        else:  # arbusto
            esfera_lowpoly(0, 8, 0, 13.0, 10.0, 13.0)
            esfera_lowpoly(8, 6, 3, 8.0, 7.0, 8.0)
        glEndList()

        cls.listas[tipo] = (tronco, copa)
        return cls.listas[tipo]

    def draw(self):
        tronco, copa = self.compilar(self.tipo)
        glPushMatrix()
        glMultMatrixf(self.M_gl)
        if self.sombra:
            radio = 30.0 if self.tipo != "arbusto" else 16.0
            sombra_circular(4.0, 4.0, radio)
        glColor3f(*COLOR_TRONCO)
        glCallList(tronco)
        glColor3f(*self.color_copa)
        glCallList(copa)
        glPopMatrix()
