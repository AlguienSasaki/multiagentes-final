from OpenGL.GL import *

from FigurasDecoracion import caja


class Plaza:
    """Losa rectangular de adoquin para parques y explanadas (no tiene colision)."""

    def __init__(self, x0, z0, x1, z1, textura, color=(1.0, 1.0, 1.0), alto=2.0,
                 y=-9.0, tam_adoquin=70.0):
        self.x0, self.z0, self.x1, self.z1 = x0, z0, x1, z1
        self.y0 = y
        self.y1 = y + alto
        self.textura = textura
        self.color = color
        self.tam = tam_adoquin

    def draw(self):
        # Borde de la losa
        # Borde de la losa (deja 0.15 de margen debajo de la cara superior)
        glColor3f(0.78, 0.76, 0.72)
        caja(self.x0, self.y0, self.z0, self.x1, self.y1 - 0.15, self.z1)
        # Cara superior con la textura de adoquin repetida
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.textura)
        glColor3f(*self.color)
        su = (self.x1 - self.x0) / self.tam
        sv = (self.z1 - self.z0) / self.tam
        glBegin(GL_QUADS)
        glNormal3f(0, 1, 0)
        glTexCoord2f(0, 0); glVertex3f(self.x0, self.y1, self.z0)
        glTexCoord2f(0, sv); glVertex3f(self.x0, self.y1, self.z1)
        glTexCoord2f(su, sv); glVertex3f(self.x1, self.y1, self.z1)
        glTexCoord2f(su, 0); glVertex3f(self.x1, self.y1, self.z0)
        glEnd()
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
