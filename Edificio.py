import numpy as np
from OpenGL.GL import *


class Edificio:
    def __init__(self, x, y, z, scale, modelo, ancho_base=18.0, largo_base=38.0):
        self.x = x
        self.y = y
        self.z = z
        self.scale = scale
        self.modelo = modelo

        medio_ancho = (ancho_base * scale[0]) / 2.0
        medio_largo = (largo_base * scale[2]) / 2.0

        self.min_x = x - medio_ancho
        self.max_x = x + medio_ancho
        self.min_z = z - medio_largo
        self.max_z = z + medio_largo

        # Matriz colapsada T(x, y, z) * S(sx, sy, sz) traspuesta para OpenGL
        M = np.array([
            [scale[0], 0.0,      0.0,      x],
            [0.0,      scale[1], 0.0,      y],
            [0.0,      0.0,      scale[2], z],
            [0.0,      0.0,      0.0,      1.0],
        ], dtype=np.float32)
        self.M_gl = np.ascontiguousarray(M.T)

    def colisiona_con(self, x, z, radio):
        return (
            x + radio > self.min_x and
            x - radio < self.max_x and
            z + radio > self.min_z and
            z - radio < self.max_z
        )

    def draw(self):
        glPushMatrix()
        glMultMatrixf(self.M_gl)
        self.modelo.render()
        glPopMatrix()
