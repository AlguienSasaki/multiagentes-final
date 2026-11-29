import math

from OpenGL.GL import *

from FigurasDecoracion import prisma, esfera_lowpoly

COLORES_FLORES = [(0.95, 0.35, 0.40), (0.98, 0.80, 0.25), (0.75, 0.45, 0.85)]


class Glorieta:
    """Decoracion de la isla central de la glorieta.
    No cambia la fuente ni su colision: solo agrega una base de piedra
    escalonada debajo del modelo (que flota un poco sobre el piso) y flores."""

    def __init__(self, cx, cz, y=-10.0, radio_isla=91.0, altura_fuente=8.0):
        self.cx = cx
        self.cz = cz
        self.y = y
        self.radio_isla = radio_isla
        self.altura_fuente = altura_fuente

    def draw(self):
        cx, cz, y = self.cx, self.cz, self.y
        r = self.radio_isla
        # Escalon exterior (cubre el anillo blanco de la isla)
        glColor3f(0.93, 0.92, 0.88)
        prisma(cx, y, cz, r, r - 1.5, 4.0, 32)
        # Anillo de pasto con flores
        glColor3f(0.36, 0.60, 0.28)
        prisma(cx, y + 4.0, cz, r - 3.0, r - 3.0, 1.0, 32)
        n = 36
        for i in range(n):
            a = 2.0 * math.pi * (i + 0.5) / n
            d = r - 8.5
            glColor3f(*COLORES_FLORES[i % 3])
            esfera_lowpoly(cx + d * math.cos(a), y + 7.0, cz + d * math.sin(a), 3.2, 2.6, 3.2, detalle=0)
        # Pedestal de piedra donde se apoya la fuente
        glColor3f(0.80, 0.77, 0.72)
        prisma(cx, y, cz, 77.0, 76.0, self.altura_fuente - y - 0.5, 32)
