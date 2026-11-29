import pygame
from pygame.locals import *
import time

# Cargamos las bibliotecas de OpenGL
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

import math
import os

# Se carga el archivo de la clase Cubo
import sys

# Las rutas de modelos y texturas son relativas a esta carpeta
os.chdir(os.path.dirname(os.path.abspath(__file__)))

sys.path.append("..")
from Edificio import Edificio
from Fuente import Fuente
from Semaforo import Semaforo

# Clases nuevas solo para la parte visual de la ciudad
from EdificioVisual import EdificioVisual, DISTRIBUCION_A, DISTRIBUCION_B
from Arbol import Arbol
from Farola import Farola
from Banca import Banca
from Jardinera import Jardinera
from Plaza import Plaza
from Glorieta import Glorieta
from Paisaje import Paisaje
from FigurasDecoracion import cargar_textura_repetida

# Sistema multiagentes (AgentPy): los agentes deciden como se mueven los carros
# y de que color esta cada semaforo; la parte grafica solo los dibuja
from modelo_multiagentes import ModeloTrafico, DT, ESCENARIOS, M
from CarroAgente import CarroAgente, ModeloColor

# Import obj loader
from objloader import *


# Dimension del plano, el cuadro gris
DimBoard = 1800  # 300
screen_width = 1280
screen_height = 720
# vc para el obser.
FOVY = 60.0
ZNEAR = 1
ZFAR = 6800
CENTER_X = DimBoard / 2.0
CENTER_Y = 0
CENTER_Z = DimBoard / 2.0
# Variables para definir la posicion del observador
# gluLookAt(EYE_X,EYE_Y,EYE_Z,CENTER_X,CENTER_Y,CENTER_Z,UP_X,UP_Y,UP_Z)
EYE_X = (
    CENTER_X + 250.0
)  # Lo mismo de antes, pero agregandole el valor de X, en este caso ambos valores so nlo mismo, pero es importante para mantener orden y por si en un futuor no lo son
EYE_Z = CENTER_Z + 250.0  # Lo mismo que en el de las X
EYE_Y = 150.0
UP_X = 0
UP_Y = 1
UP_Z = 0
# Variables para dibujar los ejes del sistema
X_MIN = -500
X_MAX = 500
Y_MIN = -500
Y_MAX = 500
Z_MIN = -500
Z_MAX = 500
# Dimension del plano

# Array para los objetos tipo carro
objetos = []
carros = {}             # id del AgenteVehiculo -> CarroAgente
edificios = []
fuente = []
semaforos = []
ncarros = 2
modelo_edificio = None

# Arrays para la decoracion (no participan en colisiones)
edificios_visuales = []
edificios_originales = []  # Edificio originales mezclados con los nuevos (solo visual)
arboles = []
farolas = []
bancas = []
jardineras = []
plazas = []
glorieta = None
paisaje = None
texturas = {}
lista_decoracion = 0
# Con la tecla V se pueden ver otra vez los modelos originales de edificio.obj
mostrar_edificios_originales = False
# Color de la neblina del horizonte (igual a la parte baja de cielo_panorama.png)
COLOR_NEBLINA = (0.780, 0.859, 0.910, 1.0)

# Estado de la simulacion multiagente
modelo = None
n_vehiculos = ESCENARIOS["moderado"]
politica = "adaptativa"
semilla = 2026
pausa = False
# Escala del carro: 6 hace que mida 4 m (LARGO del modelo, 15 unidades = 1 m)
ESCALA_CARRO = 6.0
# Colores de carroceria; cada carro toma uno segun el id de su agente
COLORES_CARRO = [
    (0.75, 0.10, 0.10), (0.10, 0.30, 0.75), (0.92, 0.92, 0.90), (0.95, 0.75, 0.10),
    (0.15, 0.55, 0.25), (0.12, 0.12, 0.14), (0.95, 0.45, 0.10), (0.62, 0.64, 0.68),
    (0.10, 0.55, 0.60), (0.50, 0.15, 0.45),
]
carrocerias = []        # una carroceria (ModeloColor) por color
# Interseccion y acceso del modelo que controla cada semaforo de config_semaforos
# (mismo orden). Cada T tiene el acceso del circuito y el de la calle interior;
# cada brazo de la glorieta solo controla su entrada.
control_semaforos = [
    ("GS", "entrada"), ("GN", "entrada"), ("GE", "entrada"), ("GO", "entrada"),
    ("TS", "calle"), ("TS", "circuito"),
    ("TN", "calle"), ("TN", "circuito"),
    ("TO", "calle"), ("TO", "circuito"),
    ("TE", "calle"), ("TE", "circuito"),
]

# Variables para el control del observador
theta = 0.0
radius = 250
textura_piso = None
textura_cielo = None
quadric_cielo = None

# Para aspect ratio de la imagen del piso
ANCHO_X = DimBoard
LARGO_Z = DimBoard
pygame.init()
pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 4)

pygame.display.set_mode((screen_width, screen_height ), DOUBLEBUF | OPENGL)
glEnable(GL_MULTISAMPLE)


def cargar_textura(ruta_imagen):
    superficie = pygame.image.load(ruta_imagen)
    # El tercer parámetro (1) invierte verticalmente la imagen para coincidir con el eje Y de OpenGL
    datos_imagen = pygame.image.tostring(superficie, "RGBA", 1)
    ancho, alto = superficie.get_rect().size

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)

    # Filtros para que no se pixelee demasiado al acercar o alejar la cámara
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    # Evita que se repitan bordes extraños en las esquinas del mapa
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

    glTexImage2D(
        GL_TEXTURE_2D,
        0,
        GL_RGBA,
        ancho,
        alto,
        0,
        GL_RGBA,
        GL_UNSIGNED_BYTE,
        datos_imagen,
    )
    return tex_id, ancho, alto


def Axis():
    glLineWidth(3.0)
    # X axis in red
    glColor3f(1.0, 0.0, 0.0)
    glBegin(GL_LINES)
    glVertex3f(X_MIN, 0.0, 0.0)
    glVertex3f(X_MAX, 0.0, 0.0)
    glEnd()
    # Y axis in green
    glColor3f(0.0, 1.0, 0.0)
    glBegin(GL_LINES)
    glVertex3f(0.0, Y_MIN, 0.0)
    glVertex3f(0.0, Y_MAX, 0.0)
    glEnd()
    # Z axis in blue
    glColor3f(0.0, 0.0, 1.0)
    glBegin(GL_LINES)
    glVertex3f(0.0, 0.0, Z_MIN)
    glVertex3f(0.0, 0.0, Z_MAX)
    glEnd()
    glLineWidth(1.0)

def dibujar_piso():
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textura_piso)

    glColor3f(1.0, 1.0, 1.0)
    altura_piso = -10.0

    glBegin(GL_QUADS)
    glNormal3f(0.0, 1.0, 0.0)

    glTexCoord2f(0.0, 0.0)
    glVertex3d(0.0, altura_piso, 0.0)

    glTexCoord2f(0.0, 1.0)
    glVertex3d(0.0, altura_piso, LARGO_Z)

    glTexCoord2f(1.0, 1.0)
    glVertex3d(ANCHO_X, altura_piso, LARGO_Z)

    glTexCoord2f(1.0, 0.0)
    glVertex3d(ANCHO_X, altura_piso, 0.0)
    glEnd()

    glBindTexture(GL_TEXTURE_2D, 0)
    glDisable(GL_TEXTURE_2D)

def dibujar_cielo():
    glPushMatrix()
    glPushAttrib(GL_ENABLE_BIT | GL_DEPTH_BUFFER_BIT)

    glDisable(GL_LIGHTING)
    # El cielo no lleva neblina (GL_ENABLE_BIT la vuelve a activar al salir)
    glDisable(GL_FOG)
    glDepthMask(GL_FALSE)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, textura_cielo)
    glColor3f(1.0, 1.0, 1.0)

    # Centrar la esfera en la camara para que el horizonte nunca se acerque
    glTranslatef(EYE_X, EYE_Y, EYE_Z)
    # Rotar -90 en X para que los polos de la esfera queden arriba/abajo (eje Y) y no en Z
    glRotatef(-90.0, 1.0, 0.0, 0.0)

    gluSphere(quadric_cielo, 4500.0, 16, 12)

    glBindTexture(GL_TEXTURE_2D, 0)
    glDepthMask(GL_TRUE)
    glPopAttrib()
    glPopMatrix()

def Init():
    global textura_piso, textura_cielo, quadric_cielo, ANCHO_X, LARGO_Z, CENTER_X, CENTER_Z, modelo_edificio, edificios, modelo_fuente, fuente

    # 1. PRIMERO crear la ventana y el contexto OpenGL
    screen = pygame.display.set_mode((screen_width, screen_height), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Simulación de tráfico multiagentes")

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    #gluPerspective(FOVY, screen_width / screen_height, ZNEAR, ZFAR) # el og
    gluPerspective(FOVY, (screen_width / screen_height), ZNEAR*2, ZFAR)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # 2. SEGUNDO cargar la textura y calcular las dimensiones reales del mapa
    textura_piso, img_ancho, img_alto = cargar_textura("piso.png")
    
    # Carcar texturas del piso 
    # Cielo panoramico: cielo.png en espejo (sin costura), montañas lejanas y neblina abajo
    textura_cielo, _, _ = cargar_textura("texturas/cielo_panorama.png")
    quadric_cielo = gluNewQuadric()
    gluQuadricTexture(quadric_cielo, GL_TRUE)
    gluQuadricNormals(quadric_cielo, GLU_SMOOTH)

    aspect_ratio = img_ancho / float(img_alto)
    LARGO_Z = DimBoard
    ANCHO_X = DimBoard * aspect_ratio

    CENTER_X = ANCHO_X / 2.0
    CENTER_Z = LARGO_Z / 2.0

    lookat()
    # Fondo del color de la neblina para que nunca se vea negro
    glClearColor(COLOR_NEBLINA[0], COLOR_NEBLINA[1], COLOR_NEBLINA[2], 1.0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glCullFace(GL_BACK)
    glPolygonMode(GL_FRONT_AND_BACK, GL_FILL)
    glShadeModel(GL_SMOOTH)

    # Luz direccional inclinada (como sol de media tarde) para que las caras de
    # los edificios tengan distinto sombreado; el piso queda casi igual de iluminado
    glLightfv(GL_LIGHT0, GL_POSITION, (0.45, 1.0, 0.30, 0.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.45, 0.45, 0.47, 1.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.62, 0.60, 0.56, 1.0))
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glEnable(GL_NORMALIZE)

    # Neblina lineal: solo afecta lo que esta lejos (el paisaje del fondo) y
    # termina justo en ZFAR, asi el borde del terreno se funde con el cielo
    glEnable(GL_FOG)
    glFogi(GL_FOG_MODE, GL_LINEAR)
    glFogfv(GL_FOG_COLOR, COLOR_NEBLINA)
    glFogf(GL_FOG_START, 3200.0)
    glFogf(GL_FOG_END, ZFAR)
    glHint(GL_FOG_HINT, GL_FASTEST)

    # 3. TERCERO cargar los modelos .obj (ya con contexto OpenGL y dimensiones listas)
    modelo_edificio = OBJ("models/edificio.obj", swapyz=False)
    modelo_edificio.generate()

    modelo_fuente= OBJ("models/fuente.obj", swapyz=False)
    modelo_fuente.generate()

    esc_x, esc_y, esc_z = 55.0, 14.0, 14.0
    medio_ancho = (18.0 * esc_x) / 2.0
    medio_largo = (38.0 * esc_z) / 2.0

    # Cargar modelos de semaforo (no llamar .generate() en modelo_barra)
    modelo_poste = OBJ("models/semaforo_poste.obj", swapyz=False)
    modelo_poste.generate()
    modelo_barra = OBJ("models/semaforo_barra.obj", swapyz=False)

    # Coordenadas de referencia de las calles perimetrales
    margen_x = 110.0   # Centro de las calles verticales izquierda y derecha
    margen_z = 115.0   # Centro de las calles horizontales superior e inferior
    offset_cruce = 105.0  # Separacion desde el centro de la interseccion hacia cada paso peatonal

    escala_avenida = (16.0, 16.0, 16.0)
    escala_carril = (11.5, 16.0, 16.0)

    config_semaforos = [
        # --- 1. ROTONDA CENTRAL (4 accesos) ---
        (CENTER_X, -10.0, CENTER_Z + 260.0, 0.0,  "VERDE", escala_avenida),  # Sur
        (CENTER_X, -10.0, CENTER_Z - 260.0, 0.0,  "VERDE", escala_avenida),  # Norte
        (CENTER_X + 260.0, -10.0, CENTER_Z, 90.0, "ROJO",  escala_avenida),  # Este
        (CENTER_X - 260.0, -10.0, CENTER_Z, 90.0, "ROJO",  escala_avenida),  # Oeste

        # --- 2. INTERSECCION T SUR (Abajo) ---
        (CENTER_X, -10.0, LARGO_Z - margen_z - offset_cruce, 0.0,  "VERDE", escala_avenida),  # Sobre avenida
        (CENTER_X + offset_cruce, -10.0, LARGO_Z - margen_z, 90.0, "ROJO",  escala_carril),   # Sobre borde Sur

        # --- 3. INTERSECCION T NORTE (Arriba) ---
        (CENTER_X, -10.0, margen_z + offset_cruce, 0.0,  "VERDE", escala_avenida),  # Sobre avenida
        (CENTER_X - offset_cruce, -10.0, margen_z, 90.0, "ROJO",  escala_carril),   # Sobre borde Norte

        # --- 4. INTERSECCION T OESTE (Izquierda) ---
        (margen_x + offset_cruce, -10.0, CENTER_Z, 90.0, "ROJO",  escala_avenida),  # Sobre avenida
        (margen_x + 15, -10.0, CENTER_Z + offset_cruce, 0.0,  "VERDE", escala_carril),   # Sobre borde Oeste

        # --- 5. INTERSECCION T ESTE (Derecha) ---
        (ANCHO_X - margen_x - offset_cruce + 15, -10.0, CENTER_Z, 90.0, "ROJO",  escala_avenida),  # Sobre avenida
        (ANCHO_X - margen_x - 17, -10.0, CENTER_Z - offset_cruce + 15, 0.0,  "VERDE", escala_carril),   # Sobre borde Este
    ]


    semaforos.clear()
    for sx, sy, sz, rot, est, esc in config_semaforos:
        semaforos.append(
            Semaforo(
                modelo_poste=modelo_poste,
                modelo_barra=modelo_barra,
                pos=(sx, sy, sz),
                scale=esc,
                rot_y=rot,
                estado_inicial=est,
                duraciones={"VERDE": 5.0, "AMARILLO": 1.5, "ROJO": 6.5},
                # El color ya no cambia por tiempo: lo decide su AgenteSemaforo
                auto_ciclo=False,
            )
        )

    escala_ed = (55.0, 14.0, 14.0)
    posiciones_edificios = [
        (ANCHO_X * 0.25 - 60, LARGO_Z * 0.25 + 45),
        (ANCHO_X * 0.75 + 60, LARGO_Z * 0.25 + 45),
        (ANCHO_X * 0.25 - 60, LARGO_Z * 0.75 - 45),
        (ANCHO_X * 0.75 + 60, LARGO_Z * 0.75 - 45),
    ]


    posicion_fuente= [
        (ANCHO_X * 0.5 , LARGO_Z * 0.5 ),
    ]

    edificios.clear()
    fuente.clear()
    for cx, cz in posiciones_edificios:
        edificios.append(Edificio(cx, -10.0, cz, escala_ed, modelo_edificio))
    
    escala_fuente = (800.0, 800.0, 800.0)
    for cx, cz in posicion_fuente:
        fuente.append(Fuente(modelo_fuente, (cx, 0.0, cz), scale=escala_fuente))

    objetos.append(OBJ("models/carroceria.obj", swapyz=True))
    objetos[0].generate()
    objetos.append(OBJ("models/llanta_FL.obj", swapyz=True))
    objetos[1].generate()
    objetos.append(OBJ("models/llanta_FR.obj", swapyz=True))
    objetos[2].generate()
    objetos.append(OBJ("models/llantas_traseras.obj", swapyz=True))
    objetos[3].generate()

    # Una carroceria por color (los materiales .001 y .012 son la pintura)
    carrocerias.clear()
    for color in COLORES_CARRO:
        objetos[0].mtl["Material.001"]["Kd"] = color
        objetos[0].mtl["Material.012"]["Kd"] = color
        objetos[0].generate()
        carrocerias.append(ModeloColor(objetos[0].gl_list))
    # textura_piso = cargar_textura('piso.png')

    # 4. CUARTO la decoracion de la ciudad (solo visual)
    crear_decoracion()

    # 5. QUINTO el modelo multiagente con sus carros
    crear_modelo()


def crear_modelo():
    """Crea (o reinicia) el modelo AgentPy y un CarroAgente por cada vehiculo."""
    global modelo, pausa
    modelo = ModeloTrafico({"n_vehiculos": n_vehiculos, "politica": politica})
    modelo.sim_setup(seed=semilla)          # sin 'steps': corre hasta cerrar la ventana
    carros.clear()
    for agente in modelo.vehiculos:
        carroceria = carrocerias[agente.id % len(carrocerias)]
        componentes = [carroceria, objetos[1], objetos[2], objetos[3]]
        carros[agente.id] = CarroAgente(agente, componentes, ESCALA_CARRO, DimBoard)
    actualizar_semaforos()
    pausa = False


def crear_decoracion():
    """Crea los objetos decorativos. Ninguno se agrega a las listas de colision
    (edificios, fuente, semaforos), asi que el movimiento de los carros no cambia."""
    global glorieta, paisaje, lista_decoracion

    texturas["oficina"] = cargar_textura_repetida("texturas/fachada_oficina.png")
    texturas["ladrillo"] = cargar_textura_repetida("texturas/fachada_ladrillo.png")
    texturas["departamento"] = cargar_textura_repetida("texturas/fachada_departamento.png")
    texturas["planta_baja"] = cargar_textura_repetida("texturas/planta_baja.png")
    texturas["adoquin"] = cargar_textura_repetida("texturas/adoquin.png")
    texturas["pasto"] = cargar_textura_repetida("texturas/pasto.png")

    # --- Edificios: misma posicion y caja de colision que los Edificio originales ---
    # (orden de edificios: arriba-izq, arriba-der, abajo-izq, abajo-der)
    config_visual = [
        (DISTRIBUCION_A, False, False),
        (DISTRIBUCION_B, True, False),
        (DISTRIBUCION_B, False, True),
        (DISTRIBUCION_A, True, True),
    ]
    edificios_visuales.clear()
    for i, (ed, (distribucion, espejo_x, espejo_z)) in enumerate(zip(edificios, config_visual)):
        edificios_visuales.append(EdificioVisual(ed, distribucion, texturas, espejo_x, espejo_z, semilla=i))

    # --- Edificios originales mezclados con los nuevos ---
    # En algunos lotes se usa la clase Edificio original (edificio.obj con su
    # textura y su matriz T * S) en lugar del edificio nuevo, para combinar ambos
    # estilos (7 de 24 lotes, ~29 %). Ocupan el mismo lugar, no se enciman, y no se
    # agregan a la lista 'edificios', asi que las colisiones no cambian.
    lotes_originales = [[2, 4], [3], [2, 3], [1, 4]]   # indices del lote en cada distribucion
    edificios_originales.clear()
    for ev, indices in zip(edificios_visuales, lotes_originales):
        for i in sorted(indices, reverse=True):
            x0, z0, x1, z1 = ev.bloques.pop(i)[:4]
            # El modelo mide 18 x 38 en su base; la altura usa la misma escala original (14)
            escala = ((x1 - x0) / 18.0, 14.0, (z1 - z0) / 38.0)
            edificios_originales.append(
                Edificio((x0 + x1) / 2.0, -10.0, (z0 + z1) / 2.0, escala, modelo_edificio))

    # --- Glorieta: base de piedra bajo la fuente y anillo de flores ---
    glorieta = Glorieta(CENTER_X, CENTER_Z)

    # --- Farolas sobre las banquetas: (x, z, rotacion para que el brazo quede sobre la calle) ---
    farolas.clear()
    acera_izq, acera_der = CENTER_X - 106.0, CENTER_X + 108.0     # banquetas de la avenida vertical
    acera_arriba, acera_abajo = CENTER_Z - 106.0, CENTER_Z + 100.0  # banquetas de la avenida horizontal
    for z in (330, 450, 560, 1240, 1360, 1480):
        farolas.append(Farola(acera_izq, z, 0.0))
        farolas.append(Farola(acera_der, z, 180.0))
    for x in (420, 640, 860, 1080, 2120, 2340, 2560, 2780):
        farolas.append(Farola(x, acera_arriba, 270.0))
        farolas.append(Farola(x, acera_abajo, 90.0))
    # Banquetas interiores del circuito exterior
    for z in (380, 640, 1180, 1440):
        farolas.append(Farola(210.0, z, 180.0))
        farolas.append(Farola(ANCHO_X - 206.0, z, 0.0))
    for x in (480, 860, 1240, 1960, 2340, 2720):
        farolas.append(Farola(x, 195.0, 90.0))
        farolas.append(Farola(x, LARGO_Z - 192.0, 270.0))
    # Esquinas de la glorieta, con la lampara viendo hacia la fuente
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        farolas.append(Farola(CENTER_X + 263.0 * math.cos(a), CENTER_Z + 263.0 * math.sin(a), 180.0 - ang))

    # --- Arboles de banqueta (entre farolas) ---
    arboles.clear()
    verdes = [(0.40, 0.66, 0.30), (0.46, 0.70, 0.32), (0.34, 0.60, 0.28), (0.52, 0.72, 0.30)]
    k = 0
    for x in (530, 750, 970, 2230, 2450, 2670):
        for z in (acera_arriba, acera_abajo):
            arboles.append(Arbol(x, -10.0, z, 0.85, "frondoso", verdes[k % 4], rot_y=k * 47))
            k += 1
    for z in (510, 1310):
        arboles.append(Arbol(210.0, -10.0, z, 0.8, "frondoso", verdes[k % 4], rot_y=k * 47)); k += 1
        arboles.append(Arbol(ANCHO_X - 206.0, -10.0, z, 0.8, "frondoso", verdes[k % 4], rot_y=k * 47)); k += 1
    for x in (670, 1050, 2150, 2530):
        arboles.append(Arbol(x, -10.0, 195.0, 0.8, "frondoso", verdes[k % 4], rot_y=k * 47)); k += 1
        arboles.append(Arbol(x, -10.0, LARGO_Z - 192.0, 0.8, "frondoso", verdes[k % 4], rot_y=k * 47)); k += 1

    # --- Parques junto a la avenida vertical (espacio libre entre edificios y banqueta) ---
    plazas.clear()
    bancas.clear()
    jardineras.clear()
    centros_parque = [(CENTER_X - 243.0, 420.0), (CENTER_X + 248.0, 420.0),
                      (CENTER_X - 243.0, 1380.0), (CENTER_X + 248.0, 1380.0)]
    for n, (px, pz) in enumerate(centros_parque):
        plazas.append(Plaza(px - 70.0, pz - 110.0, px + 70.0, pz + 110.0, texturas["adoquin"]))
        # Jardinera central con un arbol
        jardineras.append(Jardinera(px, pz, radio=24.0, arbusto=False, semilla=n))
        arboles.append(Arbol(px, -2.0, pz, 0.9, "frondoso", verdes[n % 4], rot_y=n * 90, sombra=False))
        # Jardineras pequeñas en los extremos de la plaza
        jardineras.append(Jardinera(px, pz - 88.0, radio=12.0, semilla=10 + n))
        jardineras.append(Jardinera(px, pz + 88.0, radio=12.0, semilla=20 + n))
        # Bancas viendo hacia la jardinera central
        for dz in (-45.0, 45.0):
            bancas.append(Banca(px - 48.0, pz + dz, 90.0))
            bancas.append(Banca(px + 48.0, pz + dz, 270.0))
        # Arboles en el pasto alrededor de la plaza
        for i, (dx, dz) in enumerate([(-95, -150), (95, -150), (-95, 0), (95, 0), (-95, 150), (95, 150)]):
            tipo = "pino" if (i + n) % 3 == 0 else "frondoso"
            arboles.append(Arbol(px + dx, -10.0, pz + dz, 1.0 + 0.1 * (i % 3), tipo, verdes[(i + n) % 4], rot_y=i * 61))

    # Jardines en las esquinas de la glorieta
    for n, ang in enumerate((45, 135, 225, 315)):
        a = math.radians(ang)
        jx, jz = CENTER_X + 345.0 * math.cos(a), CENTER_Z + 345.0 * math.sin(a)
        jardineras.append(Jardinera(jx, jz, radio=30.0, arbusto=False, semilla=30 + n))
        arboles.append(Arbol(jx, -2.0, jz, 1.15, "frondoso", verdes[(n + 1) % 4], rot_y=n * 75, sombra=False))
        for i in range(3):
            b = a + math.radians(90 + 120 * i)
            arboles.append(Arbol(jx + 48.0 * math.cos(b), -10.0, jz + 48.0 * math.sin(b), 0.9, "arbusto",
                                 verdes[(n + i) % 4]))

    # --- Paisaje de fondo: prado, lomas y bosques fuera del mapa ---
    paisaje = Paisaje(ANCHO_X, LARGO_Z, texturas["pasto"])

    # OpenGL no permite crear una display list dentro de otra, por eso cada
    # clase compila primero la suya y despues se arma la lista general
    for tipo in ("frondoso", "pino", "arbusto", "redondo"):
        Arbol.compilar(tipo)
    Farola.compilar()
    Banca.compilar()
    for j in jardineras:
        j.compilar()
    for ev in edificios_visuales:
        ev.compilar()
    paisaje.compilar()

    # Todo lo anterior es estatico, asi que se guarda en una sola display list
    lista_decoracion = glGenLists(1)
    glNewList(lista_decoracion, GL_COMPILE)
    paisaje.draw()
    glorieta.draw()
    for p in plazas:
        p.draw()
    for j in jardineras:
        j.draw()
    for b in bancas:
        b.draw()
    for f in farolas:
        f.draw()
    for a in arboles:
        a.draw()
    glColor3f(1.0, 1.0, 1.0)
    glEndList()


# Se mueve al observador circularmente al rededor del plano XZ a una altura fija (EYE_Y)


def lookat():
    global EYE_X, EYE_Z, radius
    rad = math.radians(theta)
    EYE_X = CENTER_X + radius * math.cos(rad)
    EYE_Z = CENTER_Z + radius * math.sin(rad)
    glLoadIdentity()
    gluLookAt(EYE_X, EYE_Y, EYE_Z, CENTER_X, CENTER_Y, CENTER_Z, UP_X, UP_Y, UP_Z)


def ajustar_zoom(delta):
    global radius, EYE_Y
    # Límites para no atravesar el centro ni alejarse más allá de ZFAR
    radius_min = 60.0
    radius_max = ZFAR / 2

    # Guardamos la proporción altura/distancia original (150 / 250 = 0.6)
    relacion_altura = 0.6

    radius = max(radius_min, min(radius_max, radius + delta))
    EYE_Y = radius * relacion_altura
    lookat()


def actualizar_semaforos():
    """Cada semaforo grafico toma el color que le da su AgenteSemaforo
    (TODO_ROJO se ve como ROJO)."""
    for sem, (nombre, acceso) in zip(semaforos, control_semaforos):
        luz = modelo.inter[nombre].semaforo.luz(acceso)
        if sem.estado != luz:
            sem.set_estado(luz)


def update():
    # Un paso logico del modelo (DT = 0.1 s): semaforos, solicitudes,
    # permisos de las intersecciones y movimiento de los vehiculos
    modelo.sim_step()
    actualizar_semaforos()


def actualizar_titulo():
    vel = sum(v.velocidad for v in modelo.vehiculos) / max(1, len(modelo.vehiculos)) / M
    cruces = sum(i.cruces for i in modelo.intersecciones)
    detenidos = sum(1 for v in modelo.vehiculos if v.estado == "ESPERAR")
    texto = (f"Tráfico | t={modelo.tiempo:5.0f} s | {len(modelo.vehiculos)} vehículos | "
             f"política {modelo.p.politica} | vel. media {vel:4.1f} m/s | detenidos {detenidos} | "
             f"cruces {cruces} | choques {modelo.contadores['colisiones']}")
    if pausa:
        texto += " | PAUSA"
    pygame.display.set_caption(texto)


def guardar_captura():
    """Guarda lo que se ve en la ventana como imagen PNG en capturas/."""
    os.makedirs("capturas", exist_ok=True)
    archivo = os.path.join("capturas", f"captura_{pygame.time.get_ticks()}.png")
    glPixelStorei(GL_PACK_ALIGNMENT, 1)
    datos = glReadPixels(0, 0, screen_width, screen_height, GL_RGB, GL_UNSIGNED_BYTE)
    imagen = pygame.image.frombuffer(datos, (screen_width, screen_height), "RGB")
    # OpenGL lee las filas de abajo hacia arriba
    pygame.image.save(pygame.transform.flip(imagen, False, True), archivo)
    print("Captura guardada en", archivo)


def procesar_tecla(tecla):
    """Teclas de un solo toque del simulador."""
    global pausa, n_vehiculos, politica, mostrar_edificios_originales
    if tecla == pygame.K_SPACE:
        pausa = not pausa
    elif tecla == pygame.K_r:
        crear_modelo()
    elif tecla in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
        n_vehiculos = min(60, n_vehiculos + 4)
        crear_modelo()
    elif tecla in (pygame.K_MINUS, pygame.K_KP_MINUS):
        n_vehiculos = max(1, n_vehiculos - 4)
        crear_modelo()
    elif tecla == pygame.K_1:
        n_vehiculos = ESCENARIOS["ligero"]
        crear_modelo()
    elif tecla == pygame.K_2:
        n_vehiculos = ESCENARIOS["moderado"]
        crear_modelo()
    elif tecla == pygame.K_3:
        n_vehiculos = ESCENARIOS["elevado"]
        crear_modelo()
    elif tecla == pygame.K_p:
        # Se cambia en vivo: los semaforos leen la politica en cada paso
        politica = "fija" if modelo.p.politica == "adaptativa" else "adaptativa"
        modelo.p.politica = politica
    elif tecla == pygame.K_v:
        # Alterna entre los edificios nuevos y el modelo original edificio.obj
        mostrar_edificios_originales = not mostrar_edificios_originales
    elif tecla == pygame.K_F12:
        guardar_captura()


def display(alpha):
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    dibujar_cielo()
    Axis()
    dibujar_piso()

    glCallList(lista_decoracion) # Todas las decoraciones en un alista

    glColor3f(1.0, 1.0, 1.0)
    # Los Edificio originales siguen en la lista 'edificios' para las colisiones.
    # Se dibuja su version nueva; con la tecla V se vuelve al modelo edificio.obj
    if mostrar_edificios_originales:
        for ed in edificios:
            ed.draw()
    else:
        for ev in edificios_visuales:
            ev.draw()
        for ed in edificios_originales:
            ed.draw()

    for f in fuente:
        f.draw()

    # Cada carro copia el estado de su agente; alpha interpola entre pasos logicos
    for agente in modelo.vehiculos:
        car = carros[agente.id]
        car.sincronizar(alpha)
        car.draw()

    for sem in semaforos:
        sem.draw()


done = False
Init()
reloj = pygame.time.Clock()
acumulado = 0.0
cuadros = 0
while not done:
    dt_real = min(reloj.tick(60) / 1000.0, 0.25)
    keys = pygame.key.get_pressed()
    # avanzar observador

    if keys[pygame.K_UP]:
        theta = (theta + 0.7) % 360
        lookat()
    if keys[pygame.K_RIGHT]:
        theta = (theta - 0.7) % 360
        lookat()

    # Control de órbita horizontal
    if keys[pygame.K_h]:
        theta = (theta + 0.7) % 360
        lookat()
    if keys[pygame.K_l]:
        theta = (theta - 0.7) % 360
        lookat()
    if keys[pygame.K_k]:
        ajustar_zoom(-5.0)  # Reduce el radio para acercar
        lookat()
    if keys[pygame.K_j]:
        ajustar_zoom(5.0)  # Aumenta el radio para alejar
        lookat()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                done = True
            else:
                procesar_tecla(event.key)

    # Paso logico fijo: el modelo avanza DT segundos por paso sin importar
    # los FPS; alpha sirve para interpolar el dibujo entre dos pasos


    # Dentro del bucle principal, mide cada etapa:
    t0 = time.perf_counter()
    if not pausa:
        acumulado += dt_real
        while acumulado >= DT:
            update()
            acumulado -= DT
    t1 = time.perf_counter()
    
    display(acumulado / DT)
    t2 = time.perf_counter()
    
    pygame.display.flip()
    t3 = time.perf_counter()
    
    if cuadros % 60 == 0:
        print(f"Logic: {(t1-t0)*1000:.1f}ms | Draw: {(t2-t1)*1000:.1f}ms | Flip: {(t3-t2)*1000:.1f}ms")
        actualizar_titulo()
    cuadros += 1

pygame.quit()
