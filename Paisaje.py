import math
import random

from OpenGL.GL import *

from Arbol import Arbol
from FigurasDecoracion import normal_plana

# Verde del borde de piso.png dividido entre el brillo promedio de pasto.png,
# para que el terreno pegado a la ciudad tenga el mismo color que el mapa
VERDE_BORDE = (0.84, 0.94, 0.54)
VERDE_PRADO = (0.66, 0.84, 0.44)
VERDE_BOSQUE = (0.46, 0.66, 0.36)
VERDE_CERRO = (0.70, 0.74, 0.50)


def _mezcla(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


class Paisaje:
    """Terreno alrededor de la ciudad: un prado plano junto al mapa que poco a
    poco se convierte en lomas low-poly, con bosques de arboles.
    Se dibuja con display list porque nunca cambia."""

    def __init__(self, ancho_x, largo_z, textura_pasto, y=-10.0, paso=200.0, semilla=3):
        self.ancho = ancho_x
        self.largo = largo_z
        self.textura = textura_pasto
        self.y = y
        self.paso = paso
        self.lista = 0

        # Rejilla del terreno (multiplos de 'paso' para que coincida con el borde del mapa)
        self.xs = [i * paso for i in range(-32, 49)]   # -6400 a 9600
        self.zs = [j * paso for j in range(-32, 42)]   # -6400 a 8200

        self.arboles = []
        self._crear_bosque(semilla)

    def distancia_ciudad(self, x, z):
        dx = max(-x, 0.0, x - self.ancho)
        dz = max(-z, 0.0, z - self.largo)
        return math.hypot(dx, dz)

    @staticmethod
    def ondas(x, z):
        """Suma de senos: da lomas suaves y siempre las mismas (valor entre -1 y 1)."""
        n = (math.sin(x * 0.0021 + 0.7) * math.cos(z * 0.0026 + 1.9) +
             0.6 * math.sin((x + z) * 0.0043 + 2.3) +
             0.35 * math.cos(x * 0.0071 - z * 0.0059))
        return n / 1.95

    def altura(self, x, z):
        # Debajo del mapa el terreno queda hundido para no encimarse con el piso
        if 1.0 < x < self.ancho - 1.0 and 1.0 < z < self.largo - 1.0:
            return -4.0
        t = max(0.0, self.distancia_ciudad(x, z) - 200.0)
        suave = min(1.0, t / 1200.0)
        suave = suave * suave * (3.0 - 2.0 * suave)
        h = suave * min(t, 5000.0) * 0.075 * (0.55 + 0.6 * self.ondas(x, z))
        if t > 3000.0:
            # Cerros mas altos a lo lejos
            h += (t - 3000.0) * 0.12 * (0.5 + 0.5 * self.ondas(x * 0.7, z * 0.7))
        return max(0.0, h)

    def color(self, x, z, h):
        d = self.distancia_ciudad(x, z)
        t = min(1.0, max(0.0, (d - 150.0) / 900.0))
        n = 0.5 + 0.5 * self.ondas(x * 1.7 + 300.0, z * 1.7)
        lejos = _mezcla(VERDE_PRADO, VERDE_BOSQUE, n)
        lejos = _mezcla(lejos, VERDE_CERRO, min(1.0, h / 450.0))
        return _mezcla(VERDE_BORDE, lejos, t)

    def _crear_bosque(self, semilla):
        rng = random.Random(semilla)
        colores = [(0.36, 0.60, 0.28), (0.44, 0.68, 0.30), (0.30, 0.52, 0.30),
                   (0.52, 0.70, 0.30), (0.26, 0.48, 0.32)]
        intentos = 0
        while len(self.arboles) < 340 and intentos < 20000:
            intentos += 1
            x = rng.uniform(-3200.0, 6400.0)
            z = rng.uniform(-3000.0, 4800.0)
            d = self.distancia_ciudad(x, z)
            if d < 140.0 or d > 3200.0:
                continue
            # Los arboles se agrupan en bosquecillos donde las ondas son altas
            if self.ondas(x * 2.3 + 500.0, z * 2.3) < 0.05 and rng.random() > 0.08:
                continue
            h = self.altura(x, z)
            tipo = "pino" if (h > 120.0 or rng.random() < 0.45) else "redondo"
            self.arboles.append(Arbol(x, self.y + h - 2.0, z, rng.uniform(1.1, 1.9), tipo,
                                      rng.choice(colores), rng.uniform(0, 360), sombra=False))

    def compilar(self):
        alturas = [[self.altura(x, z) for z in self.zs] for x in self.xs]
        self.lista = glGenLists(1)
        glNewList(self.lista, GL_COMPILE)

        # El terreno se empuja un poco hacia atras para que el piso de la ciudad siempre gane
        glEnable(GL_POLYGON_OFFSET_FILL)
        glPolygonOffset(1.0, 2.0)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.textura)
        escala_tex = 1.0 / 160.0
        glBegin(GL_TRIANGLES)
        for i in range(len(self.xs) - 1):
            for j in range(len(self.zs) - 1):
                esquinas = []
                for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    x, z = self.xs[i + di], self.zs[j + dj]
                    h = alturas[i + di][j + dj]
                    esquinas.append((x, self.y + h, z, self.color(x, z, h)))
                # Dos triangulos por celda, cada uno con su normal plana (estilo low-poly)
                for a, b, c in ((esquinas[0], esquinas[2], esquinas[1]),
                                (esquinas[0], esquinas[3], esquinas[2])):
                    glNormal3fv(normal_plana(a[:3], b[:3], c[:3]))
                    for p in (a, b, c):
                        glColor3f(*p[3])
                        glTexCoord2f(p[0] * escala_tex, p[2] * escala_tex)
                        glVertex3f(p[0], p[1], p[2])
        glEnd()
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_POLYGON_OFFSET_FILL)

        for arbol in self.arboles:
            arbol.draw()
        glColor3f(1.0, 1.0, 1.0)
        glEndList()

    def draw(self):
        if not self.lista:
            self.compilar()
        glCallList(self.lista)
