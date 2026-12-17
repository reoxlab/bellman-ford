"""Tests de bellman-ford: Dijkstra se equivoca y Bellman-Ford da el óptimo.

Se corren con ``python3 -m pytest test_modelo.py`` o directamente con
``python3 test_modelo.py`` (sin pytest) desde esta carpeta.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import medir

_MEDICION = None


def medicion():
    """Devuelve la medición compartida, calculándola una sola vez."""
    global _MEDICION
    if _MEDICION is None:
        _MEDICION = medir()
    return _MEDICION

def test_dijkstra_se_equivoca():
    """Con la calle negativa, Dijkstra da un costo mayor que el óptimo."""
    m = medicion()
    assert m["dijkstra"]["costo_min"] > m["bellman_ford"]["costo_min"] + 0.1


def test_sin_ciclo_negativo():
    """La construcción no crea ciclos negativos (BF converge)."""
    m = medicion()
    assert not m["bellman_ford"]["ciclo_negativo"]
    assert m["bellman_ford"]["rondas"] < len(m["nodos"])


def test_ruta_bf_usa_la_bajada():
    """La ruta óptima de Bellman-Ford pasa por la calle negativa."""
    m = medicion()
    ruta = m["bellman_ford"]["ruta"]
    pares = list(zip(ruta, ruta[1:]))
    assert m["calle_negativa"] in pares
    assert ruta[0] == m["origen"] and ruta[-1] == m["destino"]

if __name__ == "__main__":
    for nombre, funcion in sorted(globals().items()):
        if nombre.startswith("test_"):
            funcion()
            print(f"OK {nombre}")
    print("todos los tests en verde")
