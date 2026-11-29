#Autor: Ivan Olmos Pineda

import pygame
from pygame.locals import *

# Cargamos las bibliotecas de OpenGL
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

# Import obj loader
from objloader import *

import numpy as np
import random
import math

class Carro:
    
    def __init__(self, dim, vel, Scale):
        self.DimBoard = dim
        #Se inicializa una posicion en el tablero
        #self.Position = np.array([0.0, 0.0, 0.0]) # inincializacion en el eje 0,0,0
        self.Position = np.array([dim/2.0, 0.0, dim/2.0])
        #Se inicializa un vector de direccion
        self.Direction = np.array([1.0, 0.0, 0.0])
        #Se normaliza el vector de direccion
        m = math.sqrt(self.Direction[0]*self.Direction[0] + self.Direction[2]*self.Direction[2])
        self.Direction[0] /= m
        self.Direction[2] /= m
        #Se almacena la magnitud de velocidad
        self.vel = vel
        #arreglo de cubos
        self.component = []
        #Variables de control globales del carro
        self.Avanza = False
        self.Rota = False
        self.Scale = Scale
        self.Body_Ry = 0.0
        #rotacion de llantas frontales
        self.Ll_F_Ry = 0.0
        
        self.cos_ang = 0.0
        self.sin_ang = 0.0
        self.cos_angF = 0.0
        self.sin_angF = 0.0
        #Matrices para optimizacion de operadores
        # La siguiente declaracion asume que en tiempo de ejecucion se transpone la matriz
        # para usarla como la requiere OpenGL
        # self.M_Carroceria = np.identity(4, dtype=np.float32)
        # Para optimizar, se declaran las matrices identidad traspuestas
        self.M_Base = np.identity(4, dtype=np.float32)
        self.M_Carroceria = np.identity(4, dtype=np.float32)
        # Matriz para las llantas traseras
        self.M_Llantas_traseras = np.identity(4, dtype=np.float32)
        # Matriz para la llanta frontal izquierda
        self.M_Llanta_F = np.identity(4, dtype=np.float32)
        # Matriz para la llanta frontal derecha
        #self.M_Llanta_FR = np.identity(4, dtype=np.float32).T

        # Se define el radio base del objeto llanta (depende del tamaño del objeto grafico)
        # (se debe modificar manualmente dependiendo de dicho tamaño)
        self.Llanta_radio_base = 1.0
        # Radio de la llanta considerando la escala del carro
        self.Llanta_radio = self.Llanta_radio_base * self.Scale
        # Traslacion base del origen a la posicon del eje trasero del carro
        # Este vector depende de la escala del carro
        self.LlantaT_dist = self.Scale * np.array([-2.3,-0.5,0])
        self.LlantaT_pos = np.copy(self.LlantaT_dist)
        # Para que las llantas tengan el efecto de girar hacia adelante
        # se debe calcular el angulo de rotacion de las mismas a partir de la formula
        # theta = (360 * d) / (2*pi*r), donde d es la distancia a recorrer y r el 
        # radio de la llanta
        # La distancia a recorrer depende de la velocidad (el vector de direccion es unitario)
        # como se desea que el carrito avance, la rotación es en contra de las manecillas del reloj
        # con respecto al eje Z, por lo tanto es una rotación negativa
        self.LlantaT_angZ_delta = math.radians((-1.0 * 360.0 * self.vel) / (2.0 * np.pi * self.Llanta_radio))
        # angulo de rotacion inicial para las llantas frontales y traseras
        self.LlantaT_angZ = 0.0
        # variables para llantas frontales
        self.LlantaFL_pos = self.Scale * np.array([3.5, -0.5, -1.5])
        self.LlantaFR_pos = self.Scale * np.array([3.5, -0.5, 1.5])
        # Distancia entre ejes
        self.L = abs(self.LlantaFL_pos[0] - self.LlantaT_pos[0])
        # Intervalo de tiempo por frame
        self.dt = 100

    def getComponents(self, comp):
        self.component = comp
        
    def setAvanza(self):
        self.Avanza = True
#        
    def setRota(self, dir):
        max_giro = 35.0
        paso_giro = 2.0
        if dir == "L":
            self.Ll_F_Ry = min(self.Ll_F_Ry + paso_giro, max_giro)
        elif dir == "R":
            self.Ll_F_Ry = max(self.Ll_F_Ry - paso_giro, -max_giro)

    def hay_colision(self, next_x, next_z, edificios, fuente, semaforos):
        radio_carro = 3.5 * self.Scale

        if any(ed.colisiona_con(next_x, next_z, radio_carro) for ed in edificios):
            return True

        if any(sem.colisiona_con(next_x, next_z, radio_carro) for sem in semaforos):
            return True

        for f in fuente:
            dx = next_x - f.Position[0]
            dz = next_z - f.Position[2]
            if (dx * dx + dz * dz) ** 0.5 < (f.half_x + radio_carro):
                return True

        return False

    def update(self, edificios=[], fuente=[], semaforos=[]):
        if self.Avanza:
            if abs(self.Ll_F_Ry) > 0.1:
                vel_angular = (self.vel / self.L) * math.tan(
                    math.radians(self.Ll_F_Ry)
                )
                self.Body_Ry += math.degrees(vel_angular)

            rad_body = math.radians(self.Body_Ry)
            self.Direction[0] = math.cos(rad_body)
            self.Direction[2] = -math.sin(rad_body)

            next_x = self.Position[0] + self.Direction[0] * self.vel
            next_z = self.Position[2] + self.Direction[2] * self.vel

            if not self.hay_colision(next_x, next_z, edificios, fuente, semaforos):
                self.Position[0] = next_x
                self.Position[2] = next_z
                self.LlantaT_angZ += math.degrees(self.LlantaT_angZ_delta)

            self.Avanza = False
    def _actualizar_matriz_base(self):
        """Estado raiz e0: Colapsa T(Position) * Ry(Body_Ry)."""
        rad_b = math.radians(self.Body_Ry)
        cb, sb = math.cos(rad_b), math.sin(rad_b)

        M = self.M_Base
        M[0, 0] = cb
        M[0, 2] = sb
        M[0, 3] = self.Position[0]
        M[1, 3] = self.Position[1]
        M[2, 0] = -sb
        M[2, 2] = cb
        M[2, 3] = self.Position[2]
        return M

    def _actualizar_matriz_carroceria(self):
        """Rama 1 (Chasis): Matriz de escalado S(s, s, s) respecto a e0."""
        s = self.Scale
        M = self.M_Carroceria
        M[0, 0] = s
        M[1, 1] = s
        M[2, 2] = s
        return M

    def _actualizar_matriz_llantas_traseras(self):
        """Rama 2 (Eje trasero): Colapsa T(LlantaT_pos) * Rz(phi) * S(s, s, s)."""
        phi = math.radians(self.LlantaT_angZ)
        cp, sp = math.cos(phi), math.sin(phi)
        s = self.Scale

        M = self.M_Llantas_traseras
        M[0, 0] = s * cp
        M[0, 1] = -s * sp
        M[0, 3] = self.LlantaT_pos[0]
        M[1, 0] = s * sp
        M[1, 1] = s * cp
        M[1, 3] = self.LlantaT_pos[1]
        M[2, 2] = s
        M[2, 3] = self.LlantaT_pos[2]
        return M

    def _actualizar_matriz_llanta_delantera(self, T_llanta):
        """Ramas 3 y 4 (Llantas delanteras): Colapsa T(tx, ty, tz) * Ry(theta) * Rz(phi) * S(s, s, s)."""
        theta = math.radians(self.Ll_F_Ry)
        phi = math.radians(self.LlantaT_angZ)
        s = self.Scale
        tx, ty, tz = T_llanta[0], T_llanta[1], T_llanta[2]

        ct, st = math.cos(theta), math.sin(theta)
        cp, sp = math.cos(phi), math.sin(phi)

        M = self.M_Llanta_F
        M[0, 0] = s * ct * cp
        M[0, 1] = -s * ct * sp
        M[0, 2] = s * st
        M[0, 3] = tx

        M[1, 0] = s * sp
        M[1, 1] = s * cp
        M[1, 2] = 0.0
        M[1, 3] = ty

        M[2, 0] = -s * st * cp
        M[2, 1] = s * st * sp
        M[2, 2] = s * ct
        M[2, 3] = tz
        return M

    def llantaFrontal(self, T_llanta, id_llanta):
        glPushMatrix()
        glMultMatrixf(self._actualizar_matriz_llanta_delantera(T_llanta).T)
        self.component[id_llanta].render()
        glPopMatrix()

    def draw(self):
        if not self.component:
            return

        # e0: Transformacion global del vehiculo (posicion y orientacion)
        glPushMatrix()
        glMultMatrixf(self._actualizar_matriz_base().T)

        # Rama 1: Carroceria / chasis
        glPushMatrix()
        glMultMatrixf(self._actualizar_matriz_carroceria().T)
        self.component[0].render()
        glPopMatrix()

        # Rama 2: Llantas traseras
        glPushMatrix()
        glMultMatrixf(self._actualizar_matriz_llantas_traseras().T)
        self.component[3].render()
        glPopMatrix()

        # Ramas 3 y 4: Llantas delanteras (izquierda y derecha)
        self.llantaFrontal(self.LlantaFL_pos, 1)
        self.llantaFrontal(self.LlantaFR_pos, 2)

        glPopMatrix()
