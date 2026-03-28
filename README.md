# Tarea_C14T1# Colas – Cuatro Problemas Prácticos de Ingeniería

> **Estructuras de datos utilizadas:** Cola simple (FIFO), Cola Circular, Cola de Prioridad (min-heap)  
> **Lenguaje:** Python 3.10+  
> **Archivos:** `problema1_cola_basica.py` · `problema2_cola_circular.py` · `problema3_cola_prioridad.py` · `problema4_sistema_banco.py`

---

## Tabla de contenido

1. [Problema 1 – Cola Básica con Lista Enlazada](#problema-1)
2. [Problema 2 – Cola Circular / Round Robin](#problema-2)
3. [Problema 3 – Cola de Prioridad / Emergencias](#problema-3)
4. [Problema 4 – Sistema Bancario (tres colas combinadas)](#problema-4)
5. [Análisis Comparativo](#análisis-comparativo)

---

## Problema 1

### Cola Básica con Lista Enlazada · `problema1_cola_basica.py`

#### Enfoque

Se implementa una cola FIFO pura mediante una **lista enlazada simple**. Se mantienen dos punteros: `frente` (salida) y `final` (entrada), lo que permite que tanto `enqueue` como `dequeue` se ejecuten en tiempo constante sin necesidad de desplazar elementos.

```
enqueue("D")
Cola[ Tarea A → Tarea B → Tarea C → Tarea D ]
       ↑ frente                         ↑ final
```

#### Métodos implementados

| Método | Descripción |
|--------|-------------|
| `enqueue(e)` | Agrega al final; actualiza puntero `final` |
| `dequeue()` | Extrae del frente; avanza puntero `frente` |
| `front()` | Consulta el frente sin modificar la cola |
| `is_empty()` | Verifica si la cola no tiene elementos |
| `size()` | Retorna el contador interno de elementos |

#### Ejemplo de salida

```
enqueue('Tarea A') → Cola[ Tarea A ]
enqueue('Tarea B') → Cola[ Tarea A → Tarea B ]
enqueue('Tarea C') → Cola[ Tarea A → Tarea B → Tarea C ]
front()            : 'Tarea A'
dequeue() = 'Tarea A' → Cola[ Tarea B → Tarea C ]
dequeue() = 'Tarea B' → Cola[ Tarea C ]
```

---

## Problema 2

### Cola Circular / Round Robin · `problema2_cola_circular.py`

#### Enfoque

Se implementa una cola circular con **arreglo de tamaño fijo**. Los índices `frente` y `final` avanzan módulo la capacidad del arreglo, evitando desplazamiento de elementos.

El planificador **Round Robin** usa esta estructura para:
1. Cargar todos los procesos.
2. Extraer el proceso del frente, ejecutarlo `quantum` unidades.
3. Si le queda tiempo, re-encolarlo al final.
4. Repetir hasta vaciar la cola.

```
Arreglo circular (capacidad=5):
  [ P3 | P4 | P5 | __ | P1 ]
        ↑frente        ↑final
```

#### Ejemplo de salida

```
Turno  1 | P1 (Navegador)   ejecuta 3 u.t.  → 🔄 Re-encolado
Turno  2 | P2 (Compilador)  ejecuta 3 u.t.  → 🔄 Re-encolado
Turno  3 | P3 (Editor)      ejecuta 3 u.t.  → 🔄 Re-encolado
Turno  4 | P4 (Antivirus)   ejecuta 3 u.t.  → ✅ COMPLETADO
...
Turno 11 | P1 (Navegador)   ejecuta 3 u.t.  → ✅ COMPLETADO
```

---

## Problema 3

### Cola de Prioridad / Emergencias · `problema3_cola_prioridad.py`

#### Enfoque

Se implementa un **min-heap binario**. La clave de ordenamiento es la tupla `(prioridad, orden_llegada)`, que garantiza:

- Menor prioridad numérica → atendido primero (1 = CRÍTICO).
- Igual prioridad → FIFO (el que llegó antes se atiende primero).

El heap se representa como arreglo; las operaciones `_subir` y `_bajar` restauran la propiedad después de cada inserción o extracción.

```
Min-heap con 4 pacientes:
        (1, #2, Carlos)
       /               \
  (2, #4, Roberto)   (2, #8, Pedro)
  /
(3, #1, Laura)
```

#### Ejemplo de salida

```
[+] Registrado: Paciente('Carlos Pérez', prio=1/CRÍTICO, llegada=#2)
[+] Registrado: Paciente('Jorge Ramírez', prio=1/CRÍTICO, llegada=#6)
...
Atendido #1: Paciente('Carlos Pérez',  1-CRÍTICO)
Atendido #2: Paciente('Jorge Ramírez', 1-CRÍTICO)
Atendido #3: Paciente('Roberto Silva', 2-GRAVE)
...
Atendido #8: Paciente('Ana Martínez',  5-LEVE)
```

---

## Problema 4

### Sistema Bancario – tres colas combinadas · `problema4_sistema_banco.py`

#### Enfoque

Se integran las tres estructuras de forma complementaria:

| Estructura | Rol en el banco |
|---|---|
| **Cola de Prioridad** (min-heap) | Sala de espera general: ordena clientes por tipo (PREMIUM → MAYOR → ESTÁNDAR) y orden de llegada |
| **Cola FIFO** (lista enlazada) | Ventanilla interna: los clientes asignados se atienden en orden estricto de asignación |
| **Cola Circular** | Turno de ventanillas: distribuye clientes entre ventanillas del mismo servicio en round-robin |

**Flujo completo:**

```
Cliente llega
    ↓
Cola de Prioridad (sala de espera)
    ↓  [extraer máxima prioridad]
Cola Circular de ventanillas del servicio
    ↓  [asignar a la siguiente ventanilla]
Cola FIFO de la ventanilla
    ↓  [atender en orden de llegada]
Cliente atendido ✅
```

#### Ejemplo de salida

```
➜ Llega turno #101: Cliente('Empresa XYZ', PREMIUM, Préstamos, 20 min)
➜ Llega turno #102: Cliente('Banco Corp.', PREMIUM, Préstamos, 30 min)
...
🔔 Llamando turno #101: Empresa XYZ → Prest-1
✅ Atendido en Prest-1: 'Empresa XYZ' (20 min)
🔔 Llamando turno #102: Banco Corp.  → Prest-1
✅ Atendido en Prest-1: 'Banco Corp.' (30 min)
```

---

## Análisis Comparativo

### 1. Complejidad temporal de las operaciones básicas

| Operación | Cola Simple (enlazada) | Cola Circular (arreglo) | Cola de Prioridad (heap) |
|---|---|---|---|
| **Insertar** (enqueue) | O(1) | O(1) | **O(log n)** |
| **Extraer** (dequeue) | O(1) | O(1) | **O(log n)** |
| **Consultar frente** | O(1) | O(1) | O(1) |
| **Verificar vacío** | O(1) | O(1) | O(1) |
| **Buscar elemento** | O(n) | O(n) | O(n) |
| **Listar ordenado** | O(n) | O(n) | **O(n log n)** |

### 2. Complejidad espacial

| Cola | Espacio | Notas |
|---|---|---|
| Simple (enlazada) | O(n) | Un nodo por elemento; overhead de puntero |
| Circular (arreglo) | O(capacidad) | Memoria fija reservada al inicio |
| Prioridad (heap) | O(n) | Arreglo dinámico |

### 3. Ventajas y desventajas

#### Cola Simple FIFO (lista enlazada)

| Ventajas | Desventajas |
|---|---|
| Inserción y extracción O(1) garantizadas | No admite prioridades |
| Tamaño dinámico, sin límite predefinido | Overhead de memoria por puntero en cada nodo |
| Implementación sencilla y predecible | Sin acceso aleatorio a elementos internos |
| No requiere redimensionamiento | Localidad de caché pobre (nodos dispersos en memoria) |

#### Cola Circular (arreglo de tamaño fijo)

| Ventajas | Desventajas |
|---|---|
| Reutiliza espacio sin mover elementos | Capacidad fija: posible overflow o desperdicio |
| Mejor localidad de caché que la enlazada | Más compleja de implementar que la simple |
| Ideal para planificación round-robin | Redimensionar requiere copiar todo el arreglo |
| O(1) en todas las operaciones básicas | No admite prioridades |

#### Cola de Prioridad (min-heap)

| Ventajas | Desventajas |
|---|---|
| Siempre extrae el elemento de mayor prioridad | Inserción/extracción O(log n), no O(1) |
| Soporta prioridades dinámicas | Implementación más compleja |
| Eficiente en memoria (arreglo implícito) | El recorrido en orden es O(n log n) |
| Base de algoritmos como Dijkstra y A* | Sin soporte nativo para actualizar prioridades |

### 4. Escenarios de uso óptimo

| Tipo de cola | Úsala cuando… |
|---|---|
| **Cola Simple FIFO** | El orden de llegada es la única regla de atención: impresión de documentos, buffers de red, procesamiento de eventos en interfaces gráficas, peticiones HTTP en un servidor básico. |
| **Cola Circular** | Se necesita un ciclo continuo y equitativo entre un conjunto fijo de participantes: planificación Round Robin de procesos (CPU scheduling), gestión de tokens en redes en anillo (Token Ring), rotación de servidores en balanceadores de carga. |
| **Cola de Prioridad** | Los elementos tienen importancia diferente y se deben atender según urgencia: sistemas de emergencias médicas, scheduling de trabajos en sistemas operativos (HRRN, SJF), algoritmos de grafos (Dijkstra, Prim), gestión de eventos en simulaciones. |

### 5. Resumen visual de decisión

```
¿Los elementos tienen prioridades diferentes?
    ├── SÍ → Cola de Prioridad (heap)
    └── NO ─┬─ ¿Conjunto fijo de participantes o ciclo continuo?
             │      ├── SÍ → Cola Circular
             │      └── NO → Cola Simple FIFO
```

---

## Cómo ejecutar

```bash
# Requiere Python 3.10 o superior — sin dependencias externas

python problema1_cola_basica.py
python problema2_cola_circular.py
python problema3_cola_prioridad.py
python problema4_sistema_banco.py
```