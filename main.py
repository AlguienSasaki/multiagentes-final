import pygame
from pygame.locals import *

# Cargamos las bibliotecas de OpenGL
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

import math

# Se carga el archivo de la clase Cubo
import sys

sys.path.append("..")
from Carro import Carro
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

# Import obj loader
from objloader import *


# Dimension del plano, el cuadro gris
DimBoard = 1800  # 300
screen_width = 1050
screen_height = 600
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
carros = []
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

    gluSphere(quadric_cielo, 4500.0, 32, 24)

    glBindTexture(GL_TEXTURE_2D, 0)
    glDepthMask(GL_TRUE)
    glPopAttrib()
    glPopMatrix()

def Init():
    global textura_piso, textura_cielo, quadric_cielo, ANCHO_X, LARGO_Z, CENTER_X, CENTER_Z, modelo_edificio, edificios, modelo_fuente, fuente

    # 1. PRIMERO crear la ventana y el contexto OpenGL
    screen = pygame.display.set_mode((screen_width, screen_height), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("OpenGL: cubos")

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOVY, screen_width / screen_height, ZNEAR, ZFAR)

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
    glHint(GL_FOG_HINT, GL_NICEST)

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
                auto_ciclo=True,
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

    # Configuración inicial de cada carro: (pos_x, pos_z, rotacion_y)
    config_carros = [
        (CENTER_X + 35.0, CENTER_Z + 380.0, 90.0),   # Avenida Sur, carril derecho
        (CENTER_X - 35.0, CENTER_Z - 380.0, 270.0),  # Avenida Norte, carril izquierdo
        (CENTER_X + 380.0, CENTER_Z - 35.0, 180.0),  # Avenida Este
        (CENTER_X - 380.0, CENTER_Z + 35.0, 0.0),    # Avenida Oeste
    ]

    
    carros.clear()
    for cx, cz, rot in config_carros:
        nuevo_carro = Carro(DimBoard, 1.0, 10.0)
        nuevo_carro.Position[0] = cx
        nuevo_carro.Position[2] = cz
        nuevo_carro.Body_Ry = rot
        nuevo_carro.getComponents(objetos)
        carros.append(nuevo_carro)
    # textura_piso = cargar_textura('piso.png')

    # 4. CUARTO la decoracion de la ciudad (solo visual)
    crear_decoracion()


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


def update():
    for sem in semaforos:
        sem.update()

    for car in carros:
        car.update(edificios, fuente, semaforos)

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    dibujar_cielo()
    Axis()
    dibujar_piso()

    # Paisaje, glorieta, parques, farolas y arboles (display list estatica)
    glCallList(lista_decoracion)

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

    for car in carros:
        car.draw()

    for sem in semaforos:
        sem.draw()


done = False
Init()
while not done:
    keys = pygame.key.get_pressed()
    # avanzar observador

    if keys[pygame.K_UP]:
        theta = (theta + 0.7) % 360
        lookat()
    if keys[pygame.K_RIGHT]:
        theta = (theta - 0.7) % 360
        lookat()
    # solo se controla el ultimo carrito en el array
    if keys[pygame.K_w]:
        carros[-1].setAvanza()
    if keys[pygame.K_a]:
        carros[-1].setRota("L")
    if keys[pygame.K_d]:
        carros[-1].setRota("R")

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
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                done = True
            # Alterna entre los edificios nuevos y el modelo original edificio.obj
            if event.key == pygame.K_v:
                mostrar_edificios_originales = not mostrar_edificios_originales

    update()
    display()

    pygame.display.flip()
    pygame.time.wait(2)

pygame.quit()
