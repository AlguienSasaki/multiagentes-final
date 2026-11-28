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

        # Matriz colapsada T(pos) * S(scale) * T(-0.355, 0, -0.501)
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

    def draw(self):
        glPushMatrix()
        glMultMatrixf(self.M_gl)
        self.model.render()
        glPopMatrix()
