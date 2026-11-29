# Genera las texturas nuevas de la ciudad dentro de la carpeta texturas/
# Solo se ejecuta una vez (las imagenes ya quedan guardadas en el repositorio):
#   python generar_texturas.py
# No modifica ninguna imagen original (piso.png, cielo.png, palette.png).

import os
import math
import random

import numpy as np
import pygame

CARPETA = "texturas"
random.seed(12)
np.random.seed(12)


def ruido_repetible(ancho, alto, celdas, semilla):
    """Ruido suave que se repite en los bordes (para texturas que se tilean)."""
    rng = np.random.RandomState(semilla)
    rejilla = rng.rand(celdas, celdas)
    xs = np.arange(ancho) * celdas / ancho
    ys = np.arange(alto) * celdas / alto
    x0 = np.floor(xs).astype(int)
    y0 = np.floor(ys).astype(int)
    fx = xs - x0
    fy = ys - y0
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    x1 = (x0 + 1) % celdas
    y1 = (y0 + 1) % celdas
    a = rejilla[np.ix_(y0, x0)]
    b = rejilla[np.ix_(y0, x1)]
    c = rejilla[np.ix_(y1, x0)]
    d = rejilla[np.ix_(y1, x1)]
    arriba = a + (b - a) * fx[None, :]
    abajo = c + (d - c) * fx[None, :]
    return arriba + (abajo - arriba) * fy[:, None]


def guardar(superficie, nombre):
    pygame.image.save(superficie, os.path.join(CARPETA, nombre))
    print("textura creada:", nombre)


def ventana_vidrio(sup, rect, claro=(150, 190, 222), oscuro=(70, 105, 140)):
    """Vidrio con degradado y un reflejo diagonal."""
    x, y, w, h = rect
    for i in range(h):
        t = i / max(1, h - 1)
        color = [int(claro[k] * (1 - t) + oscuro[k] * t) for k in range(3)]
        pygame.draw.line(sup, color, (x, y + i), (x + w - 1, y + i))
    reflejo = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.polygon(reflejo, (255, 255, 255, 55),
                        [(w * 0.15, 0), (w * 0.45, 0), (w * 0.05, h), (0, h), (0, h * 0.6)])
    sup.blit(reflejo, (x, y))


def fachada_oficina():
    # 4 modulos de ventana x 2 pisos; los marcos son blancos para poder teñirlos
    sup = pygame.Surface((256, 128))
    sup.fill((236, 238, 240))
    for piso in range(2):
        y0 = piso * 64
        pygame.draw.rect(sup, (196, 200, 206), (0, y0 + 54, 256, 10))  # losa entre pisos
        for m in range(4):
            x0 = m * 64
            ventana_vidrio(sup, (x0 + 5, y0 + 6, 54, 46))
            pygame.draw.line(sup, (225, 228, 232), (x0 + 32, y0 + 6), (x0 + 32, y0 + 51), 2)
    guardar(sup, "fachada_oficina.png")


def fachada_ladrillo():
    sup = pygame.Surface((256, 128))
    sup.fill((232, 228, 224))
    # Juntas de ladrillo suaves
    for fila in range(0, 128, 8):
        pygame.draw.line(sup, (214, 208, 204), (0, fila), (255, fila))
        desfase = 0 if (fila // 8) % 2 == 0 else 8
        for col in range(desfase, 256, 16):
            pygame.draw.line(sup, (214, 208, 204), (col, fila), (col, fila + 7))
    for piso in range(2):
        y0 = piso * 64
        for m in range(4):
            x0 = m * 64
            pygame.draw.rect(sup, (250, 250, 250), (x0 + 14, y0 + 10, 36, 42))  # marco
            ventana_vidrio(sup, (x0 + 17, y0 + 13, 30, 36), (120, 150, 175), (55, 70, 90))
            if random.random() < 0.4:
                # cortina de color calido en algunas ventanas
                pygame.draw.rect(sup, random.choice([(225, 190, 130), (210, 120, 100), (240, 230, 200)]),
                                 (x0 + 17, y0 + 13, 30, 12))
            pygame.draw.line(sup, (250, 250, 250), (x0 + 32, y0 + 13), (x0 + 32, y0 + 48), 2)
            pygame.draw.rect(sup, (190, 186, 182), (x0 + 11, y0 + 52, 42, 4))  # repisa
    guardar(sup, "fachada_ladrillo.png")


def fachada_departamento():
    sup = pygame.Surface((256, 128))
    sup.fill((244, 243, 240))
    for piso in range(2):
        y0 = piso * 64
        pygame.draw.rect(sup, (226, 224, 220), (0, y0 + 58, 256, 6))
        for m in range(4):
            x0 = m * 64
            if m % 2 == 0:
                # puerta-ventana con balcon
                pygame.draw.rect(sup, (250, 250, 250), (x0 + 12, y0 + 6, 40, 50))
                ventana_vidrio(sup, (x0 + 15, y0 + 9, 34, 46), (140, 170, 195), (60, 80, 100))
                pygame.draw.rect(sup, (150, 150, 155), (x0 + 6, y0 + 50, 52, 6))  # losa del balcon
                for bx in range(x0 + 8, x0 + 58, 6):
                    pygame.draw.line(sup, (90, 92, 98), (bx, y0 + 36), (bx, y0 + 50))
                pygame.draw.line(sup, (90, 92, 98), (x0 + 6, y0 + 36), (x0 + 57, y0 + 36), 2)
            else:
                pygame.draw.rect(sup, (250, 250, 250), (x0 + 16, y0 + 12, 32, 34))
                ventana_vidrio(sup, (x0 + 19, y0 + 15, 26, 28), (140, 170, 195), (60, 80, 100))
                pygame.draw.rect(sup, (200, 198, 194), (x0 + 13, y0 + 46, 38, 4))
    guardar(sup, "fachada_departamento.png")


def planta_baja():
    # Planta baja con aparadores y una puerta en el segundo modulo
    sup = pygame.Surface((256, 64))
    sup.fill((240, 238, 234))
    pygame.draw.rect(sup, (120, 120, 124), (0, 0, 256, 10))   # franja de letrero
    pygame.draw.rect(sup, (205, 202, 198), (0, 58, 256, 6))   # zoclo
    for m in range(4):
        x0 = m * 64
        if m == 1:
            pygame.draw.rect(sup, (95, 70, 50), (x0 + 14, 16, 36, 42))       # marco de la puerta
            ventana_vidrio(sup, (x0 + 17, 19, 14, 39), (150, 175, 195), (70, 85, 100))
            ventana_vidrio(sup, (x0 + 33, 19, 14, 39), (150, 175, 195), (70, 85, 100))
            pygame.draw.rect(sup, (230, 200, 90), (x0 + 29, 36, 6, 3))        # jaladeras
        else:
            pygame.draw.rect(sup, (80, 82, 88), (x0 + 5, 15, 54, 40))
            ventana_vidrio(sup, (x0 + 8, 18, 48, 34), (175, 200, 220), (80, 100, 120))
    guardar(sup, "planta_baja.png")


def adoquin():
    sup = pygame.Surface((128, 128))
    sup.fill((175, 168, 160))
    for fila in range(4):
        desfase = 0 if fila % 2 == 0 else 16
        for col in range(-1, 4):
            tono = random.randint(196, 222)
            color = (tono, tono - 6, tono - 14)
            pygame.draw.rect(sup, color, (col * 32 + desfase + 2, fila * 32 + 2, 28, 28), border_radius=4)
    guardar(sup, "adoquin.png")


def pasto():
    # Textura clara con variaciones de brillo; el color verde lo pone cada vertice
    n = 0.6 * ruido_repetible(256, 256, 8, 1) + 0.4 * ruido_repetible(256, 256, 32, 2)
    fino = np.random.rand(256, 256)
    lum = 0.80 + 0.14 * n + 0.06 * fino
    arreglo = np.zeros((256, 256, 3), dtype=np.uint8)
    arreglo[..., 0] = np.clip(lum * 236, 0, 255)
    arreglo[..., 1] = np.clip(lum * 250, 0, 255)
    arreglo[..., 2] = np.clip(lum * 228, 0, 255)
    sup = pygame.surfarray.make_surface(arreglo.swapaxes(0, 1))
    guardar(sup, "pasto.png")


def cielo_panorama():
    """Panorama de 360 grados para la esfera del cielo.
    Mitad superior: cielo.png repetido en espejo (sin costura) + montañas lejanas.
    Mitad inferior: color de neblina, igual al color de la niebla de main.py."""
    ancho, alto = 2048, 1024
    horizonte = alto // 2
    neblina = (199, 219, 232)

    sup = pygame.Surface((ancho, alto))
    sup.fill(neblina)

    original = pygame.image.load("cielo.png")
    alto_cielo = horizonte - 40
    mitad = pygame.transform.smoothscale(original, (ancho // 2, alto_cielo))
    sup.blit(mitad, (0, 0))
    sup.blit(pygame.transform.flip(mitad, True, False), (ancho // 2, 0))

    # Degradado del cielo hacia la neblina cerca del horizonte
    franja = pygame.Surface((ancho, 1), pygame.SRCALPHA)
    for y in range(horizonte - 170, horizonte + 1):
        t = (y - (horizonte - 170)) / 170.0
        franja.fill((neblina[0], neblina[1], neblina[2], int(255 * min(1.0, t * t * 1.2))))
        sup.blit(franja, (0, y))

    # Dos capas de montañas lejanas (funciones periodicas para que no haya costura)
    def perfil(amplitud, base, fase):
        puntos = [(0, horizonte + 2)]
        for x in range(0, ancho + 1, 8):
            a = 2 * math.pi * x / ancho
            h = (math.sin(3 * a + fase) * 0.45 + math.sin(7 * a + 2 * fase) * 0.3 +
                 math.sin(13 * a + 3 * fase) * 0.15 + math.sin(29 * a + fase) * 0.1)
            puntos.append((x, horizonte - base - amplitud * (0.5 + 0.5 * h)))
        puntos.append((ancho, horizonte + 2))
        return puntos

    pygame.draw.polygon(sup, (163, 186, 205), perfil(70, 10, 0.8))
    pygame.draw.polygon(sup, (142, 170, 168), perfil(40, 2, 2.1))

    # La base de las montañas se pierde en la neblina
    for y in range(horizonte - 30, horizonte + 4):
        t = min(1.0, (y - (horizonte - 30)) / 30.0)
        franja.fill((neblina[0], neblina[1], neblina[2], int(255 * t)))
        sup.blit(franja, (0, y))
    guardar(sup, "cielo_panorama.png")


if __name__ == "__main__":
    pygame.init()
    os.makedirs(CARPETA, exist_ok=True)
    fachada_oficina()
    fachada_ladrillo()
    fachada_departamento()
    planta_baja()
    adoquin()
    pasto()
    cielo_panorama()
    pygame.quit()
