"""
=============================================================================
PROBLEMA 4: Sistema de Atención al Cliente en un Banco (Opción C)
=============================================================================
DESCRIPCIÓN:
    Un banco tiene tres tipos de servicio:
        - CAJA        : operaciones en efectivo
        - PRESTAMOS   : solicitudes de crédito
        - CONSULTAS   : información general

    Tipos de cliente:
        - PREMIUM     : prioridad 1 (atendido primero)
        - MAYOR       : adulto mayor, prioridad 2
        - ESTANDAR    : cliente regular, prioridad 3

ESTRUCTURAS UTILIZADAS:
    1. Cola de Prioridad (ColaEmergencias adaptada) → gestiona el orden
       global de atención respetando tipo de cliente.
    2. Cola Básica (Cola simple FIFO) → cada ventanilla de servicio
       mantiene su propia cola de clientes ya asignados.
    3. Cola Circular → simula el turno rotativo de las ventanillas
       disponibles para cada tipo de servicio.

FLUJO:
    1. El cliente llega y se registra en la cola de prioridad general.
    2. El sistema extrae al siguiente cliente según prioridad.
    3. Se le asigna a la ventanilla disponible de su servicio mediante
       la cola circular (round-robin de ventanillas).
    4. La ventanilla lo atiende (cola FIFO interna).

COMPLEJIDAD:
    - Llegada de cliente       : O(log n) — inserción en heap
    - Asignación a ventanilla  : O(1)     — cola circular
    - Atención en ventanilla   : O(1)     — dequeue FIFO
    - Espacial                 : O(n + v) — n clientes, v ventanillas
=============================================================================
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# ══════════════════════════════════════════════════════════════════════════════
# Enumeraciones y modelos de dominio
# ══════════════════════════════════════════════════════════════════════════════

class TipoServicio(Enum):
    CAJA      = "Caja"
    PRESTAMOS = "Préstamos"
    CONSULTAS = "Consultas"


class TipoCliente(Enum):
    PREMIUM  = 1   # Mayor prioridad (número menor)
    MAYOR    = 2   # Adulto mayor
    ESTANDAR = 3   # Cliente estándar


@dataclass
class Cliente:
    """Representa un cliente que llega al banco."""
    nombre: str
    tipo: TipoCliente
    servicio: TipoServicio
    tiempo_atencion: int     # Minutos estimados de atención
    numero_turno: int = field(default=0, init=False)
    orden_llegada: int = field(default=0, init=False)

    def __repr__(self) -> str:
        return (f"Cliente('{self.nombre}', {self.tipo.name}, "
                f"{self.servicio.value}, {self.tiempo_atencion} min)")


# ══════════════════════════════════════════════════════════════════════════════
# Estructura 1: Cola FIFO simple (lista enlazada) – reutilizada del Problema 1
# ══════════════════════════════════════════════════════════════════════════════

class _Nodo:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente: Optional[_Nodo] = None


class ColaFIFO:
    """Cola FIFO para la cola interna de cada ventanilla."""

    def __init__(self, nombre: str):
        self.nombre = nombre
        self._frente: Optional[_Nodo] = None
        self._final:  Optional[_Nodo] = None
        self._tamanio = 0

    def enqueue(self, elemento) -> None:
        nodo = _Nodo(elemento)
        if self._final:
            self._final.siguiente = nodo
        else:
            self._frente = nodo
        self._final = nodo
        self._tamanio += 1

    def dequeue(self):
        if self.is_empty():
            raise IndexError("Cola FIFO vacía.")
        dato = self._frente.dato
        self._frente = self._frente.siguiente
        if not self._frente:
            self._final = None
        self._tamanio -= 1
        return dato

    def is_empty(self) -> bool:
        return self._tamanio == 0

    def size(self) -> int:
        return self._tamanio

    def listar(self) -> list:
        items, nodo = [], self._frente
        while nodo:
            items.append(nodo.dato)
            nodo = nodo.siguiente
        return items


# ══════════════════════════════════════════════════════════════════════════════
# Estructura 2: Cola Circular – asignación round-robin de ventanillas
# ══════════════════════════════════════════════════════════════════════════════

class ColaCircularVentanillas:
    """Cola circular de ventanillas para distribuir clientes equitativamente."""

    def __init__(self, ventanillas: list[ColaFIFO]):
        self._ventanillas = ventanillas
        self._indice = 0   # Puntero circular

    def siguiente_ventanilla(self) -> ColaFIFO:
        """Retorna la ventanilla actual y avanza el puntero (round-robin)."""
        ventanilla = self._ventanillas[self._indice]
        self._indice = (self._indice + 1) % len(self._ventanillas)
        return ventanilla

    def listar_estado(self) -> None:
        for v in self._ventanillas:
            clientes = [c.nombre for c in v.listar()]
            print(f"    {v.nombre}: {clientes if clientes else '(libre)'}")


# ══════════════════════════════════════════════════════════════════════════════
# Estructura 3: Cola de Prioridad (min-heap) – orden global de atención
# ══════════════════════════════════════════════════════════════════════════════

class ColaPrioridadBanco:
    """
    Cola de prioridad para la sala de espera general del banco.
    Clave: (tipo_cliente.value, orden_llegada) → menor = más prioritario.
    """

    def __init__(self):
        self._heap: list[tuple] = []
        self._contador = 0
        self._turno = 100   # Número de turno visible para el cliente

    def agregar(self, cliente: Cliente) -> None:
        self._contador += 1
        self._turno += 1
        cliente.orden_llegada = self._contador
        cliente.numero_turno  = self._turno
        entrada = (cliente.tipo.value, cliente.orden_llegada, cliente)
        self._heap.append(entrada)
        self._subir(len(self._heap) - 1)

    def siguiente(self) -> Cliente:
        if self.is_empty():
            raise IndexError("Sala de espera vacía.")
        self._heap[0], self._heap[-1] = self._heap[-1], self._heap[0]
        _, _, cliente = self._heap.pop()
        if not self.is_empty():
            self._bajar(0)
        return cliente

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def size(self) -> int:
        return len(self._heap)

    def mostrar_espera(self) -> None:
        ordenados = sorted(self._heap, key=lambda x: (x[0], x[1]))
        if not ordenados:
            print("    (Sala vacía)")
            return
        print(f"    {'Turno':<7} {'Nombre':<20} {'Tipo':<10} {'Servicio':<12} {'Tiempo'}")
        print(f"    {'-'*7} {'-'*20} {'-'*10} {'-'*12} {'-'*6}")
        for _, _, c in ordenados:
            print(f"    #{c.numero_turno:<6} {c.nombre:<20} {c.tipo.name:<10} "
                  f"{c.servicio.value:<12} {c.tiempo_atencion} min")

    def _subir(self, i: int) -> None:
        while i > 0:
            p = (i - 1) // 2
            if self._heap[i] < self._heap[p]:
                self._heap[i], self._heap[p] = self._heap[p], self._heap[i]
                i = p
            else:
                break

    def _bajar(self, i: int) -> None:
        n = len(self._heap)
        while True:
            m, l, r = i, 2*i+1, 2*i+2
            if l < n and self._heap[l] < self._heap[m]: m = l
            if r < n and self._heap[r] < self._heap[m]: m = r
            if m != i:
                self._heap[i], self._heap[m] = self._heap[m], self._heap[i]
                i = m
            else:
                break


# ══════════════════════════════════════════════════════════════════════════════
# Sistema de Atención Bancaria
# ══════════════════════════════════════════════════════════════════════════════

class SistemaBanco:
    """
    Orquesta las tres estructuras de cola para simular el banco completo.

    Ventanillas por servicio:
        - Caja     : 2 ventanillas (Caja-1, Caja-2)
        - Préstamos: 1 ventanilla  (Prest-1)
        - Consultas: 1 ventanilla  (Cons-1)
    """

    def __init__(self):
        # Sala de espera general (cola de prioridad)
        self.sala_espera = ColaPrioridadBanco()

        # Ventanillas FIFO por tipo de servicio
        self._ventanillas: dict[TipoServicio, list[ColaFIFO]] = {
            TipoServicio.CAJA:      [ColaFIFO("Caja-1"),   ColaFIFO("Caja-2")],
            TipoServicio.PRESTAMOS: [ColaFIFO("Prest-1")],
            TipoServicio.CONSULTAS: [ColaFIFO("Cons-1")],
        }

        # Cola circular para cada servicio (distribución round-robin)
        self._circulares: dict[TipoServicio, ColaCircularVentanillas] = {
            s: ColaCircularVentanillas(vs) for s, vs in self._ventanillas.items()
        }

        self._tiempo_total = 0       # Minutos simulados
        self._clientes_atendidos = []

    def llega_cliente(self, cliente: Cliente) -> None:
        """Registra la llegada de un cliente a la sala de espera."""
        self.sala_espera.agregar(cliente)
        print(f"  ➜ Llega  turno #{cliente.numero_turno:03d}: {cliente}")

    def atender_siguiente(self) -> Optional[Cliente]:
        """
        Extrae al cliente con mayor prioridad de la sala de espera,
        lo asigna a la ventanilla correspondiente (round-robin) y
        simula su atención.
        """
        if self.sala_espera.is_empty():
            print("  No hay clientes en sala de espera.")
            return None

        cliente = self.sala_espera.siguiente()
        ventanilla = self._circulares[cliente.servicio].siguiente_ventanilla()

        print(f"\n  🔔 Llamando turno #{cliente.numero_turno:03d}: {cliente.nombre} "
              f"→ {ventanilla.nombre}")

        ventanilla.enqueue(cliente)
        # Atender (sacar de la ventanilla FIFO y registrar)
        atendido = ventanilla.dequeue()
        self._tiempo_total += atendido.tiempo_atencion
        self._clientes_atendidos.append(atendido)

        print(f"  ✅ Atendido en {ventanilla.nombre}: '{atendido.nombre}' "
              f"({atendido.tiempo_atencion} min)")
        return atendido

    def estado_ventanillas(self) -> None:
        """Muestra el estado actual de todas las ventanillas."""
        print("  Estado de ventanillas:")
        for servicio, ventanillas in self._ventanillas.items():
            for v in ventanillas:
                clientes = [c.nombre for c in v.listar()]
                estado = clientes if clientes else ["(libre)"]
                print(f"    {v.nombre} ({servicio.value}): {estado}")

    def resumen_final(self) -> None:
        print("\n" + "=" * 65)
        print("  RESUMEN FINAL DE ATENCIONES")
        print("=" * 65)
        print(f"  {'#':<4} {'Nombre':<20} {'Tipo':<10} {'Servicio':<12} {'Tiempo'}")
        print(f"  {'-'*4} {'-'*20} {'-'*10} {'-'*12} {'-'*6}")
        for i, c in enumerate(self._clientes_atendidos, 1):
            print(f"  {i:<4} {c.nombre:<20} {c.tipo.name:<10} "
                  f"{c.servicio.value:<12} {c.tiempo_atencion} min")
        print(f"\n  Total clientes atendidos : {len(self._clientes_atendidos)}")
        print(f"  Tiempo total de servicio : {self._tiempo_total} minutos")


# ─── Demostración ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 65)
    print("  SIMULACIÓN – Sistema de Atención al Cliente en Banco")
    print("=" * 65)

    banco = SistemaBanco()

    # Llegada de clientes (orden de llegada al banco)
    llegadas = [
        Cliente("Ana Ruiz",      TipoCliente.ESTANDAR, TipoServicio.CAJA,      5),
        Cliente("Don Pedro",     TipoCliente.MAYOR,    TipoServicio.CONSULTAS,  8),
        Cliente("Empresa XYZ",   TipoCliente.PREMIUM,  TipoServicio.PRESTAMOS, 20),
        Cliente("María López",   TipoCliente.ESTANDAR, TipoServicio.CAJA,      4),
        Cliente("Luis Herrera",  TipoCliente.ESTANDAR, TipoServicio.CONSULTAS,  6),
        Cliente("Doña Carmen",   TipoCliente.MAYOR,    TipoServicio.CAJA,      5),
        Cliente("Banco Corp.",   TipoCliente.PREMIUM,  TipoServicio.PRESTAMOS, 30),
        Cliente("Javier Mora",   TipoCliente.ESTANDAR, TipoServicio.PRESTAMOS, 15),
        Cliente("Sandra Vega",   TipoCliente.ESTANDAR, TipoServicio.CAJA,      3),
        Cliente("Dr. Ramírez",   TipoCliente.PREMIUM,  TipoServicio.CONSULTAS, 10),
    ]

    print("\n  -- Llegada de clientes al banco --")
    for c in llegadas:
        banco.llega_cliente(c)

    print(f"\n  Sala de espera ({banco.sala_espera.size()} clientes, "
          f"ordenados por prioridad):")
    banco.sala_espera.mostrar_espera()

    print("\n" + "=" * 65)
    print("  -- Atendiendo clientes en orden de prioridad --")
    print("=" * 65)

    while not banco.sala_espera.is_empty():
        banco.atender_siguiente()
        if not banco.sala_espera.is_empty():
            print(f"  En espera: {banco.sala_espera.size()} cliente(s)")

    banco.resumen_final()