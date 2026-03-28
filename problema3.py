"""
=============================================================================
PROBLEMA 3: Cola de Prioridad para Servicio de Emergencias
=============================================================================
ENFOQUE:
    Se implementa una cola de prioridad mínima usando un montículo binario
    (min-heap). La clave de ordenamiento es una tupla (prioridad, orden_llegada)
    que garantiza:
      - Menor número de prioridad → atendido primero (1 = más urgente).
      - Igual prioridad → atendido por orden de llegada (FIFO dentro del nivel).

    Operaciones del heap:
      • _subir()  : tras insertar, sube el nodo hasta restablecer la propiedad.
      • _bajar()  : tras extraer la raíz, baja el último nodo insertado.

COMPLEJIDAD:
    - agregar_paciente : O(log n)  — inserción en heap
    - atender_paciente : O(log n)  — extracción del mínimo + re-heapify
    - mostrar_espera   : O(n log n) — copia ordenada para visualización
    - Espacial         : O(n)
=============================================================================
"""

from dataclasses import dataclass, field
import time


@dataclass
class Paciente:
    """Representa un paciente en urgencias."""
    nombre: str
    prioridad: int          # 1 = crítico, 5 = leve
    descripcion: str        # Motivo de consulta
    orden_llegada: int = field(default=0, init=False)  # Asignado por la cola

    ETIQUETAS = {1: "CRÍTICO", 2: "GRAVE", 3: "URGENTE", 4: "MODERADO", 5: "LEVE"}

    def nivel(self) -> str:
        return self.ETIQUETAS.get(self.prioridad, "?")

    def __repr__(self) -> str:
        return (f"Paciente('{self.nombre}', prio={self.prioridad}/"
                f"{self.nivel()}, llegada=#{self.orden_llegada})")


class ColaEmergencias:
    """
    Cola de prioridad mínima (min-heap) para atención de emergencias.

    El heap almacena tuplas (prioridad, orden_llegada, paciente) para
    garantizar la ordenación correcta sin comparar objetos Paciente.

    Representación del heap como arreglo (índice base 0):
        padre(i)     = (i - 1) // 2
        hijo_izq(i)  = 2 * i + 1
        hijo_der(i)  = 2 * i + 2
    """

    def __init__(self):
        self._heap: list[tuple] = []   # Lista de (prioridad, orden, paciente)
        self._contador: int = 0        # Contador de llegadas (desempate)

    # ── Operaciones públicas ─────────────────────────────────────────────────

    def agregar_paciente(self, paciente: Paciente) -> None:
        """
        Inserta un paciente respetando la prioridad.

        Se asigna el orden de llegada, se agrega al final del heap
        y luego se restaura la propiedad heap subiendo el nodo.
        """
        self._contador += 1
        paciente.orden_llegada = self._contador
        entrada = (paciente.prioridad, paciente.orden_llegada, paciente)
        self._heap.append(entrada)
        self._subir(len(self._heap) - 1)
        print(f"  [+] Registrado  : {paciente}")

    def atender_paciente(self) -> Paciente:
        """
        Extrae y retorna el paciente con mayor urgencia (menor prioridad).

        Se intercambia la raíz con el último elemento, se elimina
        el último y se restaura la propiedad heap bajando la nueva raíz.

        Raises:
            IndexError: Si no hay pacientes en espera.
        """
        if self.is_empty():
            raise IndexError("No hay pacientes en espera.")

        # Intercambiar raíz con el último
        self._heap[0], self._heap[-1] = self._heap[-1], self._heap[0]
        _, _, paciente = self._heap.pop()   # Extraer el mínimo (ahora al final)

        if not self.is_empty():
            self._bajar(0)   # Restaurar propiedad heap desde la raíz

        return paciente

    def mostrar_espera(self) -> None:
        """Muestra la lista de espera ordenada por prioridad y llegada."""
        if self.is_empty():
            print("  (No hay pacientes en espera)")
            return
        # Ordenar copia para visualización sin alterar el heap
        ordenados = sorted(self._heap, key=lambda x: (x[0], x[1]))
        print(f"  {'#':<4} {'Nombre':<20} {'Prioridad':<12} {'Motivo'}")
        print(f"  {'-'*4} {'-'*20} {'-'*12} {'-'*25}")
        for pos, (_, _, p) in enumerate(ordenados, start=1):
            print(f"  {pos:<4} {p.nombre:<20} {p.prioridad}-{p.nivel():<8} {p.descripcion}")

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def size(self) -> int:
        return len(self._heap)

    # ── Operaciones internas del heap ────────────────────────────────────────

    def _subir(self, i: int) -> None:
        """Sube el nodo en posición i hasta restaurar la propiedad heap."""
        while i > 0:
            padre = (i - 1) // 2
            if self._heap[i] < self._heap[padre]:
                self._heap[i], self._heap[padre] = self._heap[padre], self._heap[i]
                i = padre
            else:
                break

    def _bajar(self, i: int) -> None:
        """Baja el nodo en posición i hasta restaurar la propiedad heap."""
        n = len(self._heap)
        while True:
            minimo = i
            izq = 2 * i + 1
            der = 2 * i + 2

            if izq < n and self._heap[izq] < self._heap[minimo]:
                minimo = izq
            if der < n and self._heap[der] < self._heap[minimo]:
                minimo = der

            if minimo != i:
                self._heap[i], self._heap[minimo] = self._heap[minimo], self._heap[i]
                i = minimo
            else:
                break


# ─── Demostración ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("  DEMOSTRACIÓN – Cola de Prioridad / Emergencias Hospital")
    print("=" * 60)

    cola = ColaEmergencias()

    # 8 pacientes con distintos niveles de urgencia
    pacientes_entrantes = [
        Paciente("Laura Gómez",    prioridad=3, descripcion="Fractura de muñeca"),
        Paciente("Carlos Pérez",   prioridad=1, descripcion="Paro cardíaco"),
        Paciente("Ana Martínez",   prioridad=5, descripcion="Dolor de cabeza leve"),
        Paciente("Roberto Silva",  prioridad=2, descripcion="Hemorragia interna"),
        Paciente("María Torres",   prioridad=4, descripcion="Fiebre alta"),
        Paciente("Jorge Ramírez",  prioridad=1, descripcion="Accidente de tránsito"),
        Paciente("Sofía León",     prioridad=3, descripcion="Quemadura segundo grado"),
        Paciente("Pedro Castillo", prioridad=2, descripcion="ACV isquémico"),
    ]

    print("\n  -- Registro de pacientes --")
    for p in pacientes_entrantes:
        cola.agregar_paciente(p)

    print(f"\n  Total en espera: {cola.size()}")
    print("\n  -- Lista de espera (orden de atención) --")
    cola.mostrar_espera()

    print("\n  -- Atendiendo pacientes en orden de urgencia --\n")
    orden = 1
    while not cola.is_empty():
        atendido = cola.atender_paciente()
        print(f"  Atendido #{orden}: {atendido}")
        print(f"  Pacientes restantes: {cola.size()}")
        if not cola.is_empty():
            cola.mostrar_espera()
        print()
        orden += 1