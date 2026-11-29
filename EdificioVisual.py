import random

from OpenGL.GL import *

from FigurasDecoracion import caja, paredes_texturizadas, prisma

ALTO_PLANTA_BAJA = 64.0
ALTO_PISO = 56.0
ANCHO_MODULO = 50.0   # ancho de una ventana en unidades del mundo

# Distribuciones de los edificios dentro del terreno de cada Edificio original.
# (u0, v0, u1, v1) son fracciones del terreno (0 a 1) en X y Z.
# La torre mas alta queda en la esquina (1, 1), que despues se refleja
# para que siempre quede del lado de la glorieta.
DISTRIBUCION_A = [
    (0.00, 0.00, 0.30, 0.42, 3, "ladrillo", (0.92, 0.66, 0.52)),
    (0.34, 0.00, 0.62, 0.36, 4, "departamento", (0.98, 0.92, 0.78)),
    (0.66, 0.00, 1.00, 0.40, 5, "departamento", (0.96, 0.76, 0.70)),
    (0.00, 0.52, 0.26, 1.00, 2, "ladrillo", (0.94, 0.84, 0.64)),
    (0.30, 0.48, 0.60, 1.00, 6, "departamento", (0.78, 0.88, 0.76)),
    (0.66, 0.50, 1.00, 1.00, 9, "oficina", (0.80, 0.88, 0.98)),
]

DISTRIBUCION_B = [
    (0.00, 0.00, 0.40, 0.34, 4, "oficina", (0.88, 0.90, 0.92)),
    (0.44, 0.00, 0.70, 0.46, 3, "ladrillo", (0.98, 0.90, 0.76)),
    (0.74, 0.00, 1.00, 0.44, 5, "departamento", (0.76, 0.84, 0.94)),
    (0.00, 0.44, 0.22, 1.00, 5, "departamento", (0.96, 0.78, 0.70)),
    (0.26, 0.56, 0.56, 1.00, 2, "ladrillo", (0.90, 0.62, 0.50)),
    (0.62, 0.54, 1.00, 1.00, 11, "oficina", (0.76, 0.92, 0.90)),
]

COLORES_TOLDO = [(0.85, 0.30, 0.28), (0.25, 0.55, 0.70), (0.30, 0.62, 0.40), (0.95, 0.70, 0.25)]


class EdificioVisual:
    """Apariencia nueva de un Edificio original.
    El objeto Edificio (con su matriz y su caja de colision) no se modifica:
    aqui solo se lee su rectangulo (min_x, max_x, min_z, max_z) y se dibuja
    dentro de el un conjunto de edificios con fachadas texturizadas."""

    def __init__(self, edificio, distribucion, texturas, espejo_x=False, espejo_z=False,
                 semilla=0, y=-10.0, margen=4.0):
        self.edificio = edificio
        self.texturas = texturas
        self.y = y
        self.semilla = semilla
        self.lista = 0

        x0, x1 = edificio.min_x + margen, edificio.max_x - margen
        z0, z1 = edificio.min_z + margen, edificio.max_z - margen
        self.terreno = (edificio.min_x, edificio.min_z, edificio.max_x, edificio.max_z)

        # Pasamos las fracciones a coordenadas del mundo
        self.bloques = []
        for u0, v0, u1, v1, pisos, tipo, color in distribucion:
            if espejo_x:
                u0, u1 = 1.0 - u1, 1.0 - u0
            if espejo_z:
                v0, v1 = 1.0 - v1, 1.0 - v0
            bx0 = x0 + u0 * (x1 - x0)
            bx1 = x0 + u1 * (x1 - x0)
            bz0 = z0 + v0 * (z1 - z0)
            bz1 = z0 + v1 * (z1 - z0)
            self.bloques.append((bx0, bz0, bx1, bz1, pisos, tipo, color))

    def _dibujar_explanada(self):
        """Piso de adoquin en todo el terreno (patios y pasillos entre edificios)."""
        x0, z0, x1, z1 = self.terreno
        y1 = self.y + 1.5
        glColor3f(0.80, 0.78, 0.74)
        caja(x0, self.y, z0, x1, y1 - 0.01, z1)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.texturas["adoquin"])
        glColor3f(0.92, 0.90, 0.86)
        su, sv = (x1 - x0) / 70.0, (z1 - z0) / 70.0
        glBegin(GL_QUADS)
        glNormal3f(0, 1, 0)
        glTexCoord2f(0, 0); glVertex3f(x0, y1, z0)
        glTexCoord2f(0, sv); glVertex3f(x0, y1, z1)
        glTexCoord2f(su, sv); glVertex3f(x1, y1, z1)
        glTexCoord2f(su, 0); glVertex3f(x1, y1, z0)
        glEnd()
        glDisable(GL_TEXTURE_2D)

    def _dibujar_bloque(self, bloque, rng):
        x0, z0, x1, z1, pisos, tipo, color = bloque
        y0 = self.y + 1.5
        y_pb = y0 + ALTO_PLANTA_BAJA
        y_techo = y_pb + pisos * ALTO_PISO
        mod_x = max(1, round((x1 - x0) / ANCHO_MODULO))
        mod_z = max(1, round((z1 - z0) / ANCHO_MODULO))

        glEnable(GL_TEXTURE_2D)
        glColor3f(*color)
        # Planta baja: aparadores y puertas (la textura trae 4 modulos)
        glBindTexture(GL_TEXTURE_2D, self.texturas["planta_baja"])
        paredes_texturizadas(x0, y0, z0, x1, y_pb, z1, mod_x / 4.0, mod_z / 4.0, 1.0)
        # Pisos superiores: la textura trae 4 modulos x 2 pisos
        glBindTexture(GL_TEXTURE_2D, self.texturas[tipo])
        paredes_texturizadas(x0, y_pb, z0, x1, y_techo, z1, mod_x / 4.0, mod_z / 4.0, pisos / 2.0)
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)

        # Color un poco mas oscuro para cornisas y pretiles
        oscuro = (color[0] * 0.72, color[1] * 0.72, color[2] * 0.72)

        # Marquesina sobre la planta baja (toldo de color en los comercios)
        if tipo == "oficina":
            glColor3f(*oscuro)
        else:
            glColor3f(*rng.choice(COLORES_TOLDO))
        caja(x0 - 6.0, y_pb - 4.0, z0 - 6.0, x1 + 6.0, y_pb, z1 + 6.0)

        # Techo y pretil
        glColor3f(0.60, 0.61, 0.63)
        caja(x0, y_techo - 0.5, z0, x1, y_techo, z1)
        glColor3f(*oscuro)
        g = 4.0
        caja(x0 - 1.0, y_techo, z0 - 1.0, x1 + 1.0, y_techo + 8.0, z0 + g)
        caja(x0 - 1.0, y_techo, z1 - g, x1 + 1.0, y_techo + 8.0, z1 + 1.0)
        caja(x0 - 1.0, y_techo, z0, x0 + g, y_techo + 8.0, z1)
        caja(x1 - g, y_techo, z0, x1 + 1.0, y_techo + 8.0, z1)

        # Detalles del techo: aire acondicionado, tinaco y antena
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        ancho, largo = x1 - x0, z1 - z0
        glColor3f(0.82, 0.83, 0.85)
        for _ in range(rng.randint(1, 3)):
            ax = cx + rng.uniform(-0.3, 0.3) * ancho
            az = cz + rng.uniform(-0.3, 0.3) * largo
            caja(ax - 12, y_techo, az - 9, ax + 12, y_techo + 14, az + 9)
        if tipo == "departamento":
            tx, tz = x0 + ancho * 0.25, z0 + largo * 0.7
            glColor3f(0.35, 0.36, 0.38)
            caja(tx - 9, y_techo, tz - 9, tx + 9, y_techo + 10, tz + 9)
            glColor3f(0.20, 0.22, 0.25)
            prisma(tx, y_techo + 10, tz, 10.0, 10.0, 18.0, 10)
        if tipo == "oficina":
            # Caseta de elevadores y antena en las torres
            glColor3f(*oscuro)
            caja(cx - ancho * 0.18, y_techo, cz - largo * 0.18, cx + ancho * 0.18, y_techo + 30, cz + largo * 0.18)
            if pisos >= 8:
                glColor3f(0.75, 0.75, 0.78)
                prisma(cx, y_techo + 30, cz, 2.5, 1.0, 90.0, 6)
                glColor3f(0.95, 0.25, 0.20)
                glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0.6, 0.1, 0.1, 1.0))
                prisma(cx, y_techo + 120, cz, 3.0, 3.0, 4.0, 6)
                glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, (0.0, 0.0, 0.0, 1.0))

    def compilar(self):
        rng = random.Random(self.semilla)
        self.lista = glGenLists(1)
        glNewList(self.lista, GL_COMPILE)
        self._dibujar_explanada()
        for bloque in self.bloques:
            self._dibujar_bloque(bloque, rng)
        glColor3f(1.0, 1.0, 1.0)
        glEndList()

    def draw(self):
        if not self.lista:
            self.compilar()
        glCallList(self.lista)
