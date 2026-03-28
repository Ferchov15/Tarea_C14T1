"""
=============================================================================
PROBLEMA 2: Cola Circular para Gestión de Procesos (Round Robin)
=============================================================================
ENFOQUE:
    Una cola circular reutiliza el espacio al envolver el índice final al
    inicio del arreglo cuando llega al límite. Esto evita el desplazamiento
    de elementos (O(n)) que tendría un arreglo simple.

    Para el planificador Round Robin:
      1. Se añaden todos los procesos a la cola circular.
      2. En cada turno se extrae el proceso del frente.
      3. Se le descuenta el quantum (3 unidades).
         - Si le queda tiempo restante → se re-encola al final.
         - Si terminó → se registra como completado.
      4. Se repite hasta vaciar la cola.

COMPLEJIDAD:
    - enqueue : O(1)
    - dequeue : O(1)
    - Espacial: O(capacidad) — arreglo de tamaño fijo
=============================================================================
"""

from dataclasses import dataclass, field


@dataclass
class Proceso:
    """Representa un proceso del sistema operativo."""
    pid: str          # Identificador del proceso
    nombre: str       # Nombre descriptivo
    tiempo_total: int # Tiempo de CPU requerido (unidades)
    tiempo_restante: int = field(init=False)

    def __post_init__(self):
        self.tiempo_restante = self.tiempo_total

    def __repr__(self) -> str:
        return (f"[{self.pid}|{self.nombre}|"
                f"restante={self.tiempo_restante}/{self.tiempo_total}]")


class ColaCircular:
    """
    Cola circular de capacidad fija implementada con arreglo.

    El índice 'frente' avanza con cada dequeue.
    El índice 'final' avanza con cada enqueue.
    Ambos se calculan módulo la capacidad para 'envolver' el arreglo.

        Índices:  0   1   2   3   4   (capacidad = 5)
                 [P1][P2][P3][ ][ ]
                  ↑           ↑
               frente        final
    """

    def __init__(self, capacidad: int = 20):
        self._capacidad = capacidad
        self._arreglo: list = [None] * capacidad
        self._frente: int = 0
        self._final: int = 0    # Apunta a la posición donde se insertará el próximo
        self._tamanio: int = 0

    # ── Operaciones principales ──────────────────────────────────────────────

    def enqueue(self, elemento) -> None:
        """Añade un proceso al final de la cola circular."""
        if self.is_full():
            raise OverflowError("Cola circular llena.")
        self._arreglo[self._final] = elemento
        self._final = (self._final + 1) % self._capacidad
        self._tamanio += 1

    def dequeue(self):
        """Extrae y retorna el proceso del frente de la cola."""
        if self.is_empty():
            raise IndexError("dequeue() en cola circular vacía.")
        elemento = self._arreglo[self._frente]
        self._arreglo[self._frente] = None          # Limpiar celda
        self._frente = (self._frente + 1) % self._capacidad
        self._tamanio -= 1
        return elemento

    def front(self):
        """Retorna el proceso del frente sin eliminarlo."""
        if self.is_empty():
            raise IndexError("front() en cola circular vacía.")
        return self._arreglo[self._frente]

    def is_empty(self) -> bool:
        return self._tamanio == 0

    def is_full(self) -> bool:
        return self._tamanio == self._capacidad

    def size(self) -> int:
        return self._tamanio

    def listar(self) -> list:
        """Retorna todos los procesos en orden frente → final."""
        resultado = []
        for i in range(self._tamanio):
            idx = (self._frente + i) % self._capacidad
            resultado.append(self._arreglo[idx])
        return resultado

    def __repr__(self) -> str:
        items = " → ".join(str(p) for p in self.listar())
        return f"ColaCircular[ {items if items else '(vacía)'} ]"


# ── Planificador Round Robin ─────────────────────────────────────────────────

def round_robin(procesos: list[Proceso], quantum: int = 3) -> None:
    """
    Simula la planificación Round Robin sobre la lista de procesos.

    Algoritmo:
      1. Encolar todos los procesos.
      2. Mientras haya procesos en la cola:
         a. Desencolar el primero.
         b. Ejecutarlo durante min(quantum, tiempo_restante) unidades.
         c. Si aún tiene tiempo restante → re-encolar.
         d. Mostrar el estado de la cola tras cada turno.

    Args:
        procesos : Lista de Proceso a planificar.
        quantum  : Unidades de tiempo máximas por turno (default 3).
    """
    cola = ColaCircular(capacidad=len(procesos) * 10)
    tiempo_global = 0
    turno = 1

    # Cargar todos los procesos
    for p in procesos:
        cola.enqueue(p)

    print(f"\n  Quantum = {quantum} unidades | Procesos cargados: {len(procesos)}")
    print(f"  Cola inicial: {cola}\n")
    print("─" * 65)

    completados: list[tuple[str, int]] = []   # (nombre, tiempo_fin)

    while not cola.is_empty():
        proceso = cola.dequeue()
        ejecucion = min(quantum, proceso.tiempo_restante)
        proceso.tiempo_restante -= ejecucion
        tiempo_global += ejecucion

        estado = "✅ COMPLETADO" if proceso.tiempo_restante == 0 else "🔄 Re-encolado"

        print(f"  Turno {turno:>2} | {proceso.pid} ({proceso.nombre})"
              f"  ejecuta {ejecucion} u.t.  →  {estado}")

        if proceso.tiempo_restante > 0:
            cola.enqueue(proceso)
        else:
            completados.append((proceso.nombre, tiempo_global))

        # Mostrar estado de la cola tras este turno
        cola_str = "  ".join(str(p) for p in cola.listar()) if not cola.is_empty() else "(vacía)"
        print(f"           Cola restante: [ {cola_str} ]")
        print("─" * 65)
        turno += 1

    print("\n  RESUMEN DE FINALIZACIÓN:")
    print(f"  {'Proceso':<18} {'Tiempo de finalización':>22}")
    print(f"  {'-'*18}  {'-'*22}")
    for nombre, t in completados:
        print(f"  {nombre:<18} {t:>22} u.t.")
    print(f"\n  Tiempo total de CPU utilizado: {tiempo_global} unidades de tiempo.")


# ─── Demostración ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 65)
    print("  DEMOSTRACIÓN – Cola Circular / Planificador Round Robin")
    print("=" * 65)

    procesos = [
        Proceso(pid="P1", nombre="Navegador",    tiempo_total=9),
        Proceso(pid="P2", nombre="Compilador",   tiempo_total=4),
        Proceso(pid="P3", nombre="Editor",       tiempo_total=7),
        Proceso(pid="P4", nombre="Antivirus",    tiempo_total=3),
        Proceso(pid="P5", nombre="Reproductor",  tiempo_total=6),
    ]

    print("\n  Procesos a planificar:")
    for p in procesos:
        print(f"    {p.pid}: {p.nombre}  (tiempo={p.tiempo_total} u.t.)")

    round_robin(procesos, quantum=3)