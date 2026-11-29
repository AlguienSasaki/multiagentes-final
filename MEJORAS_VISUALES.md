# Mejoras visuales de la ciudad

Todo lo nuevo es solo visual: ningún objeto decorativo entra en las listas de colisión
(`edificios`, `fuente`, `semaforos`), así que el movimiento de los carros, las colisiones y los
semáforos funcionan igual que antes. `Carro.py`, `Edificio.py`, `Fuente.py`, `Semaforo.py`,
`figuras.py`, `objloader.py` y los modelos originales no se modificaron.

## Cómo ejecutar

```
python main.py
```

Controles (los mismos de antes): flechas ↑/→ y H/L giran la cámara, K/J acercan/alejan,
W/A/D mueven el último carro, ESC sale. Nuevo: **V** alterna entre los edificios nuevos y el
modelo original `edificio.obj`.

Las texturas ya están en `texturas/`. Si se quieren regenerar: `python generar_texturas.py`.

## Archivos nuevos

| Archivo | Qué hace |
|---|---|
| `FigurasDecoracion.py` | Figuras low-poly (caja, prisma, esfera facetada, sombra) y `matriz_colapsada` T·Ry·S (misma forma que en `Semaforo.py`). |
| `EdificioVisual.py` | Dibuja varios edificios con fachadas texturizadas, puertas, toldos y detalles de techo **dentro** del rectángulo de colisión de cada `Edificio` original. |
| `Arbol.py` | Árbol frondoso, pino, arbusto y árbol "redondo" (de pocas caras, para el bosque). |
| `Farola.py` | Luminaria con foco encendido (emisión). |
| `Banca.py` | Banca de parque. |
| `Jardinera.py` | Jardinera de concreto con pasto, arbusto y flores. |
| `Plaza.py` | Losa de adoquín para los parques. |
| `Glorieta.py` | Pedestal escalonado bajo la fuente (antes flotaba sobre el piso) y anillo de flores. |
| `Paisaje.py` | Terreno alrededor del mapa: prado, lomas low-poly y bosques. |
| `generar_texturas.py` | Crea las imágenes de `texturas/`. |
| `texturas/` | Fachadas (oficina, ladrillo, departamento, planta baja), adoquín, pasto y cielo panorámico. |

## Cambios en `main.py`

1. Se importan las clases nuevas.
2. El cielo usa `texturas/cielo_panorama.png` (cielo.png en espejo, sin costura, con montañas
   lejanas y neblina en la mitad inferior). Dentro de `dibujar_cielo` se desactiva la niebla.
3. La luz es direccional e inclinada (tipo sol) para que cada cara se sombree distinto.
4. Neblina lineal de 3200 a `ZFAR`: solo afecta el paisaje lejano y une el terreno con el cielo.
5. `crear_decoracion()` crea los objetos nuevos y los guarda en una display list
   (son estáticos, así que se dibujan con una sola llamada y no afectan el rendimiento).
6. En `display()` se dibuja la lista de decoración y los edificios nuevos; los `Edificio`
   originales se siguen usando para las colisiones.
