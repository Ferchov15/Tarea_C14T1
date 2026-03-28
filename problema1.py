"""
=============================================================================
PROBLEMA 1: Implementación de Cola Básica con Lista Enlazada
=============================================================================
ENFOQUE:
    Se implementa una cola FIFO (First In, First Out) usando una lista enlazada
    simple. Cada nodo guarda un dato y una referencia al siguiente nodo.
    Se mantienen dos punteros: 'frente' (para dequeue/front) y 'final'
    (para enqueue), logrando O(1) en ambas operaciones principales.

COMPLEJIDAD:
    - enqueue : O(1)  — se inserta directamente en 'final'
    - dequeue : O(1)  — se elimina directamente desde 'frente'
    - front   : O(1)  — acceso directo al puntero 'frente'
    - is_empty: O(1)
    - size    : O(1)  — contador mantenido internamente
    - Espacial: O(n)  — un nodo por cada elemento en la cola
=============================================================================
"""


class Nodo:
    """Nodo individual de la lista enlazada."""

    def __init__(self, dato):
        self.dato = dato        # Valor almacenado
        self.siguiente = None   # Referencia al siguiente nodo


class Cola:
    """
    Cola FIFO implementada con lista enlazada simple.

    Estructura:
        frente → [Nodo A] → [Nodo B] → [Nodo C] ← final
        - enqueue agrega en 'final'
        - dequeue extrae desde 'frente'
    """

    def __init__(self):
        self._frente: Nodo | None = None   # Primer elemento (salida)
        self._final: Nodo | None = None    # Último elemento (entrada)
        self._tamanio: int = 0

    # ── Operaciones principales ──────────────────────────────────────────────

    def enqueue(self, elemento) -> None:
        """
        Añade un elemento al FINAL de la cola.

        Args:
            elemento: El valor a insertar.
        """
        nuevo = Nodo(elemento)
        if self.is_empty():
            # Cola vacía: frente y final apuntan al mismo nodo
            self._frente = nuevo
            self._final = nuevo
        else:
            # Enlazar el nuevo nodo al final y mover el puntero
            self._final.siguiente = nuevo
            self._final = nuevo
        self._tamanio += 1

    def dequeue(self):
        """
        Elimina y retorna el elemento al FRENTE de la cola.

        Returns:
            El valor del nodo eliminado.

        Raises:
            IndexError: Si la cola está vacía.
        """
        if self.is_empty():
            raise IndexError("dequeue() en cola vacía.")
        dato = self._frente.dato
        self._frente = self._frente.siguiente   # Avanzar el frente
        if self._frente is None:
            # La cola quedó vacía; limpiar también el puntero final
            self._final = None
        self._tamanio -= 1
        return dato

    def front(self):
        """
        Retorna el elemento al FRENTE sin eliminarlo.

        Returns:
            El valor del primer elemento.

        Raises:
            IndexError: Si la cola está vacía.
        """
        if self.is_empty():
            raise IndexError("front() en cola vacía.")
        return self._frente.dato

    def is_empty(self) -> bool:
        """Retorna True si la cola no contiene elementos."""
        return self._tamanio == 0

    def size(self) -> int:
        """Retorna el número de elementos en la cola."""
        return self._tamanio

    # ── Utilidades ───────────────────────────────────────────────────────────

    def __repr__(self) -> str:
        """Representación visual: frente → ... → final."""
        elementos = []
        actual = self._frente
        while actual:
            elementos.append(str(actual.dato))
            actual = actual.siguiente
        contenido = " → ".join(elementos) if elementos else "(vacía)"
        return f"Cola[ {contenido} ]  (tamaño={self._tamanio})"


# ─── Demostración de funcionamiento ──────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("  DEMOSTRACIÓN – Cola Básica con Lista Enlazada")
    print("=" * 55)

    cola = Cola()

    # 1. Verificar cola vacía
    print(f"\n  Cola inicial     : {cola}")
    print(f"  is_empty()       : {cola.is_empty()}")

    # 2. Enqueue
    print("\n  -- Insertando elementos --")
    for valor in ["Tarea A", "Tarea B", "Tarea C", "Tarea D"]:
        cola.enqueue(valor)
        print(f"  enqueue('{valor}') → {cola}")

    # 3. Front (sin eliminar)
    print(f"\n  front()          : '{cola.front()}'  (no se elimina)")
    print(f"  size()           : {cola.size()}")

    # 4. Dequeue
    print("\n  -- Extrayendo elementos --")
    while not cola.is_empty():
        extraido = cola.dequeue()
        print(f"  dequeue() = '{extraido}'  →  {cola}")

    # 5. Operación en cola vacía
    print("\n  -- Intentando dequeue en cola vacía --")
    try:
        cola.dequeue()
    except IndexError as e:
        print(f"  IndexError capturado: {e}")

    # 6. Caso adicional: intercalar enqueue y dequeue
    print("\n  -- Intercalando enqueue / dequeue --")
    cola.enqueue(1)
    cola.enqueue(2)
    print(f"  Después de enqueue(1), enqueue(2): {cola}")
    cola.dequeue()
    print(f"  Después de dequeue()             : {cola}")
    cola.enqueue(3)
    cola.enqueue(4)
    print(f"  Después de enqueue(3), enqueue(4): {cola}")
    print(f"  front()                          : {cola.front()}")
    print(f"  size()                           : {cola.size()}")