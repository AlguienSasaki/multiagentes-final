# Une un AgenteVehiculo (modelo_multiagentes.py) con un Carro (Carro.py).
# El agente decide donde esta el coche; aqui solo se copian sus datos a las
# variables que ya usa Carro.py para armar sus matrices colapsadas.
# Carro.py no se modifica y su update() (manejo con teclado) ya no se usa.

import math

from OpenGL.GL import *

from Carro import Carro
from FigurasDecoracion import caja

ALTURA_PISO = -10.0
ROJO_FRENO = (1.0, 0.05, 0.05)
ROJO_APAGADO = (0.45, 0.04, 0.04)
NARANJA = (1.0, 0.6, 0.0)


class ModeloColor:
    """Carroceria pintada de un color: se comporta como un OBJ (tiene render())."""

    def __init__(self, gl_list):
        self.gl_list = gl_list

    def render(self):
        glCallList(self.gl_list)


class CarroAgente:

    def __init__(self, agente, componentes, escala, dim_board):
        self.agente = agente
        self.escala = escala
        self.carro = Carro(dim_board, 1.0, escala)
        self.carro.getComponents(componentes)
        # Altura para que las llantas toquen el piso
        # (centro de la llanta en -0.5 y radio de 0.72 en unidades del modelo)
        self.carro.Position[1] = ALTURA_PISO + 1.22 * escala
        # Estado que se muestra con las luces
        self.frenando = False
        self.direccional = None      # "izq", "der" o None
        self.parpadeo = False
        self.sincronizar(1.0)

    def sincronizar(self, alpha):
        """Copia posicion, orientacion y llantas del agente.
        alpha (0 a 1) interpola entre el paso logico anterior y el actual para
        que el movimiento se vea suave aunque los FPS no coincidan con DT."""
        agente = self.agente
        x0, z0 = agente.pos_anterior
        x1, z1 = agente.posicion
        self.carro.Position[0] = x0 + (x1 - x0) * alpha
        self.carro.Position[2] = z0 + (z1 - z0) * alpha
        d = math.atan2(math.sin(agente.direccion - agente.dir_anterior),
                       math.cos(agente.direccion - agente.dir_anterior))
        rumbo = agente.dir_anterior + d * alpha
        # El modelo mira hacia +X; Ry con angulo positivo gira hacia -Z
        self.carro.Body_Ry = -math.degrees(rumbo)
        self.carro.Ll_F_Ry = agente.giro_llantas
        self.carro.LlantaT_angZ = agente.rotacion_llantas

        # Luces que muestran la maquina de estados del agente
        self.frenando = agente.estado in ("DESACELERAR", "ESPERAR")
        self.direccional = None
        if agente.cambio:
            # Lado del cambio de carril: desplazamiento proyectado sobre el eje
            # derecho del carro, que en el mundo es (-sin rumbo, cos rumbo)
            ox, oz = agente.cambio["offset"]
            lado = -ox * -math.sin(rumbo) + -oz * math.cos(rumbo)
            self.direccional = "der" if lado > 0 else "izq"
        elif agente.estado == "GIRAR" and abs(agente.giro_llantas) > 8.0:
            self.direccional = "izq" if agente.giro_llantas > 0 else "der"
        self.parpadeo = int(agente.model.tiempo * 3) % 2 == 0

    _lista_base_extra = 0

    @classmethod
    def _obtener_lista_extra(cls, escala):
        """Compila la sombra y los faros delanteros (que nunca cambian) en una sola Display List."""
        if cls._lista_base_extra:
            return cls._lista_base_extra

        cls._lista_base_extra = glGenLists(1)
        glNewList(cls._lista_base_extra, GL_COMPILE)

        # 1. Sombra
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)
        glColor4f(0.0, 0.0, 0.0, 0.35)
        y = -1.22 * escala + 0.5
        glBegin(GL_QUADS)
        glVertex3f(-4.8 * escala, y, -2.1 * escala)
        glVertex3f(-4.8 * escala, y, 2.1 * escala)
        glVertex3f(5.3 * escala, y, 2.1 * escala)
        glVertex3f(5.3 * escala, y, -2.1 * escala)
        glEnd()
        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)

        # 2. Faros delanteros (estaticos)
        glScalef(escala, escala, escala)
        glColor3f(1.0, 0.96, 0.75)
        for signo in (-1, 1):
            caja(4.93, -0.16, signo * 1.25, 5.03, 0.12, signo * 1.70)

        glEndList()
        return cls._lista_base_extra

    def draw(self):
        self.carro.draw()

        glPushMatrix()
        glMultMatrixf(self.carro.M_Base.T)
        glDisable(GL_LIGHTING)

        # Dibuja sombra + faros delanteros en una sola llamada compilada
        glCallList(self._obtener_lista_extra(self.escala))

        # Calaveras y direccionales dinamicas (ya estamos escalados por _obtener_lista_extra)
        glColor3f(*(ROJO_FRENO if self.frenando else ROJO_APAGADO))
        caja(-4.70, -0.35, -1.45, -4.62, -0.02, -0.85)
        caja(-4.70, -0.35, 0.85, -4.62, -0.02, 1.45)

        if self.direccional and self.parpadeo:
            signo = -1 if self.direccional == "izq" else 1
            glColor3f(*NARANJA)
            caja(-4.71, -0.35, signo * 1.48, -4.60, -0.02, signo * 1.80)
            caja(4.80, -0.40, signo * 1.55, 5.00, -0.20, signo * 1.85)

        glEnable(GL_LIGHTING)
        glColor3f(1.0, 1.0, 1.0)
        glPopMatrix()
