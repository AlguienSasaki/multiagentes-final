# Simulación de tráfico con sistemas multiagentes

Simulación 3D de la ciudad diseñada en la actividad M4 (circuito exterior, calles interiores de doble
sentido y glorieta central). Los vehículos, semáforos e intersecciones son agentes de **AgentPy**
(`modelo_multiagentes.py`); la ciudad se dibuja con **Pygame + PyOpenGL** (`main.py`). El notebook
`Simulacion.ipynb` ejecuta el mismo modelo sin ventana para comparar dos políticas de semáforos
(fija y adaptativa).

- 8 intersecciones con semáforo: 4 en T (calle interior con el circuito) y 4 accesos a la glorieta.
  Se dibujan con 12 arcos de semáforo (cada T tiene el acceso del circuito y el de la calle).
- Vehículos autónomos: siguen su ruta, mantienen distancia de seguridad, piden permiso para cruzar,
  giran y cambian de carril en el circuito exterior (dos carriles del mismo sentido).
- Cada arco de semáforo muestra el color que decide su `AgenteSemaforo` (verde, amarillo o rojo;
  el "todo rojo" se ve en rojo). Los coches se detienen en rojo y avanzan en verde.
- Las calaveras se encienden cuando el coche frena o espera y las direccionales parpadean al girar o
  cambiar de carril (muestran la máquina de estados del vehículo).
- Ciudad: edificios con fachadas texturizadas, parques, farolas, árboles, glorieta con fuente,
  paisaje de fondo con lomas, bosques y cielo panorámico (sin fondos negros ni de color sólido).

## Requisitos

- Windows 10/11.
- **Python 3.13** (versión probada). Descárgalo de https://www.python.org/downloads/ y marca
  "Add python.exe to PATH". Comprueba con:

  ```powershell
  py -3.13 --version
  ```

- Librerías (versiones exactas en `requirements.txt`): AgentPy 0.1.5, NumPy, SciPy, SALib, NetworkX,
  Joblib, Pandas, Matplotlib, Pygame, PyOpenGL, Jupyter Notebook, ipykernel y nbconvert.

## Instalación desde cero

1. Abre PowerShell dentro de la carpeta `Simulacion_Trafico`
   (en el Explorador: clic derecho dentro de la carpeta → "Abrir en Terminal").

2. Crea el entorno virtual (si no existe la carpeta `.venv`):

   ```powershell
   py -3.13 -m venv .venv
   ```

3. Actívalo:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   Si PowerShell no permite ejecutar scripts, ejecuta esto (solo afecta a esa ventana) y vuelve a activar:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   ```

4. Instala las dependencias:

   ```powershell
   python -m pip install --upgrade pip
   ```

   ```powershell
   python -m pip install -r requirements.txt
   ```

## Ejecutar la simulación gráfica

```powershell
python main.py
```

Empieza sola con 20 vehículos y control adaptativo. La cámara inicia junto a la fuente; aléjala con
**J** para ver toda la ciudad. El título de la ventana muestra el tiempo simulado, vehículos,
política, velocidad media, detenidos, cruces y choques detectados.

| Tecla | Acción |
|---|---|
| ↑ / → , H / L | Girar la cámara alrededor de la ciudad |
| K / J | Acercar / alejar |
| ESPACIO | Pausar / continuar |
| R | Reiniciar (misma semilla) |
| + / - | Agregar / quitar 4 vehículos (reinicia) |
| 1 / 2 / 3 | Tráfico ligero (8) / moderado (20) / elevado (40) |
| P | Cambiar la política de semáforos en vivo |
| V | Ver los edificios nuevos o el modelo original `edificio.obj` |
| F12 | Guardar captura en `capturas/` |
| ESC o cerrar la ventana | Salir |

## Ejecutar el notebook

```powershell
python -m notebook Simulacion.ipynb
```

En el navegador usa **Kernel → Restart Kernel and Run All Cells**. Los experimentos (3 escenarios ×
2 políticas × 5 repeticiones de 300 s) tardan entre medio minuto y unos minutos según la computadora.
Los resultados se guardan en `results/`. Sin navegador:

```powershell
python -m nbconvert --to notebook --execute --inplace Simulacion.ipynb
```

Usa `python -m notebook` (y no solo `jupyter notebook`) para que Jupyter sea el del entorno `.venv`,
sobre todo si también tienes Anaconda.

## Visual Studio Code

1. Crea el entorno e instala las dependencias (pasos anteriores).
2. **Archivo → Abrir carpeta** → `Simulacion_Trafico`.
3. `Ctrl+Shift+P` → **Python: Select Interpreter** → el que dice `.venv`.
4. Abre `main.py` y presiona **F5** (elige "Python Debugger: Python File" si lo pregunta) o el botón ▶.
5. Para el notebook: abre `Simulacion.ipynb`, **Select Kernel → Python Environments → .venv** y **Run All**.

Extensiones necesarias: Python, Pylance, Python Debugger y Jupyter (de Microsoft).

## Archivos

### Sistema multiagentes

| Archivo | Qué hace |
|---|---|
| `modelo_multiagentes.py` | Modelo AgentPy: `ModeloTrafico`, `AgenteVehiculo`, `AgenteSemaforo`, `AgenteInterseccion`, métricas y experimentos. |
| `red_vial.py` | Red lógica de carriles medida sobre `piso.png`: segmentos, giros, glorieta, intersecciones y postes. |
| `Simulacion.ipynb` | Experimentos sin ventana, tablas y gráficas. |
| `results/` | Resultados reales: CSV por corrida, resumen y gráficas. |

### Parte gráfica

| Archivo | Qué hace |
|---|---|
| `main.py` | Ventana, cámara, controles, luz, niebla y bucle con paso lógico fijo. Crea el modelo y solo dibuja lo que dicen los agentes. |
| `CarroAgente.py` | Une cada `AgenteVehiculo` con un `Carro`: copia su posición, rumbo y llantas (con interpolación) y dibuja sombra, calaveras y direccionales. |
| `Carro.py` | Carro jerárquico (carrocería y llantas) con matrices colapsadas. |
| `Semaforo.py` | Arco de semáforo (poste + barra de color) con matriz colapsada; su color lo pone `main.py` según el agente. |
| `Edificio.py` | Edificio original (`edificio.obj`) con su matriz colapsada. |
| `EdificioVisual.py` | Edificios con fachadas texturizadas dentro del terreno de cada `Edificio`. |
| `Fuente.py`, `Glorieta.py` | Fuente de la glorieta, su pedestal y flores. |
| `Arbol.py`, `Farola.py`, `Banca.py`, `Jardinera.py`, `Plaza.py` | Decoración de banquetas y parques. |
| `Paisaje.py` | Terreno, lomas y bosques alrededor de la ciudad. |
| `FigurasDecoracion.py` | Figuras low-poly y la matriz colapsada T·Ry·S de la decoración. |
| `objloader.py` | Cargador de modelos OBJ/MTL. |
| `generar_texturas.py` | Crea las imágenes de `texturas/` (ya están generadas). |
| `models/`, `texturas/`, `piso.png`, `cielo.png` | Modelos 3D, materiales y texturas. |

## Parámetros principales

| Qué cambiar | Dónde |
|---|---|
| Velocidad máxima, aceleración, frenado, distancia de seguridad | `modelo_multiagentes.py`: `V_MAX`, `A_MAX`, `B_COMODO`, `S0`, `T_SEGURIDAD` |
| Tiempos de semáforo (fijo y adaptativo) | `modelo_multiagentes.py`: `VERDE_FIJO`, `VERDE_MIN`, `VERDE_MAX`, `T_AMARILLO`, `T_TODO_ROJO`, `ESPERA_TOLERADA` |
| Capacidad y hueco de la glorieta | `modelo_multiagentes.py`: `CAPACIDAD_GLORIETA`, `T_HUECO_GLORIETA` |
| Probabilidad de girar, salir de la glorieta o cambiar de carril | `modelo_multiagentes.py`: `AgenteVehiculo._opciones` |
| Escenarios (8 / 20 / 40) | `modelo_multiagentes.py`: `ESCENARIOS` |
| Vehículos, política y semilla al abrir la ventana | `main.py`: `n_vehiculos`, `politica`, `semilla` |
| Colores y escala de los carros | `main.py`: `COLORES_CARRO`, `ESCALA_CARRO` |
| Qué semáforo dibuja cada acceso | `main.py`: `config_semaforos` y `control_semaforos` (mismo orden) |
| Edificios, árboles, bancas y farolas | `main.py`: `crear_decoracion()` y `EdificioVisual.py` |
| Duración, repeticiones y semilla de los experimentos | `Simulacion.ipynb`, sección 2 |

Unidades: internamente se usan unidades del mundo OpenGL (15 unidades = 1 m); las métricas se
reportan en metros, segundos y vehículos. El paso lógico es de 0.1 s y no depende de los FPS.

## Solución de errores comunes

| Problema | Solución |
|---|---|
| `py` no se reconoce | Instala Python 3.13 con "Add python.exe to PATH" o usa la ruta completa de `python.exe`. |
| No se puede ejecutar `Activate.ps1` | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, o ejecuta `.\.venv\Scripts\python.exe main.py` sin activar. |
| `ModuleNotFoundError` (agentpy, pygame, OpenGL) | El entorno no está activado o VS Code usa otro intérprete. Selecciona `.venv`. |
| El notebook no encuentra `agentpy` | Jupyter usa otro Python (por ejemplo Anaconda). Ábrelo con `python -m notebook` o elige el kernel `.venv` en VS Code. |
| Falla la instalación de `pygame` | Usa Python 3.13; en versiones más nuevas puede no haber paquetes precompilados. |
| Ventana negra o errores de OpenGL | Actualiza los controladores de video. |
| La simulación se ve lenta | Reduce los vehículos con `-` o la tecla `1`. La lógica no cambia: el paso es fijo. |
| `FileNotFoundError` de modelos o texturas | No muevas `main.py` fuera de su carpeta ni borres `models/` o `texturas/`. |

## Créditos

- Diseño de la ciudad (M4) y proyecto: Belsy Aislinn Rueda Santiago y Juan José Moreno Arenas.
- Clase `Carro` original: Ivan Olmos Pineda.
- Modelación de sistemas multiagentes con gráficas computacionales — Tecnológico de Monterrey.
