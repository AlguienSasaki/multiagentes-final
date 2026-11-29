import math
import numpy as np
from OpenGL.GL import *


class Fuente:
    def __init__(self, obj_model, pos, scale=(1.0, 1.0, 1.0)):
        self.model = obj_model
        self.Position = [float(pos[0]), float(pos[1]), float(pos[2])]
        self.scale = scale

        self.dim_x = 0.18
        self.dim_z = 0.18
        self.half_x = (self.dim_x * self.scale[0]) / 2.0
        self.half_z = (self.dim_z * self.scale[2]) / 2.0

        sx, sy, sz = scale[0], scale[1], scale[2]
        M = np.array([
            [sx,  0.0, 0.0, self.Position[0] - 0.355 * sx],
            [0.0, sy,  0.0, self.Position[1]],
            [0.0, 0.0, sz,  self.Position[2] - 0.501 * sz],
            [0.0, 0.0, 0.0, 1.0],
        ], dtype=np.float32)
        self.M_gl = np.ascontiguousarray(M.T)

    def colisiona_con(self, x, z, radio):
        dx = x - self.Position[0]
        dz = z - self.Position[2]
        return (dx * dx + dz * dz) ** 0.5 < (self.half_x + radio)

    @staticmethod
    def _dibujar_nivel_agua(cx, y, cz, radio, lados=8):
        glBegin(GL_TRIANGLE_FAN)
        glNormal3f(0.0, 1.0, 0.0)
        glVertex3f(cx, y, cz)
        for i in range(lados + 1):
            # Rotacion de 22.5 grados (pi/8) para alinear los lados rectos del octagono
            ang = (2.0 * math.pi * i / lados) + (math.pi / lados)
            glVertex3f(cx + radio * math.cos(ang), y, cz + radio * math.sin(ang))
        glEnd()

    def draw(self):
        glPushMatrix()
        glMultMatrixf(self.M_gl)

        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
        glColor3f(1.0, 1.0, 1.0)
        self.model.render()

        # Superficie de agua azul en la pila inferior y los platos superiores
        glColor3f(0.10, 0.50, 0.95)
        self._dibujar_nivel_agua(0.355, 0.016, 0.501, radio=0.072, lados=8)   # Pila base
        self._dibujar_nivel_agua(0.355, 0.056, 0.501, radio=0.036, lados=16)  # Plato medio
        self._dibujar_nivel_agua(0.355, 0.088, 0.501, radio=0.024, lados=16)  # Plato superior

        glColor3f(1.0, 1.0, 1.0)
        glPopMatrix()
