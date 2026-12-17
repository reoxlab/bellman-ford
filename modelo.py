#!/usr/bin/env python3
"""Bellman-Ford en Morelia: cuando Dijkstra falla (Reox Lab).

Sobre las calles reales del centro (radio de 1 600 m desde la Catedral)
el costo es tiempo: minutos a 30 km/h. Una calle de sentido único se
marca como «bajada que devuelve tiempo»: cuesta −1,0 min (supuesto
declarado en pantalla). Dijkstra, que asienta cada cruce una sola vez,
llega al destino con un costo equivocado; Bellman-Ford, que relaja
todas las calles ronda tras ronda, encuentra el óptimo verdadero. La
calle negativa se elige por búsqueda determinista entre las de sentido
único donde el fallo ocurre y sin crear ciclos negativos.

Al ejecutarse imprime las cifras medidas y las guarda en cifras.json.
"""

import heapq
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import cargar_grafo, dijkstra, nodo_mas_cercano, subgrafo_radio

CENTRO = (19.7026, -101.1949)
RADIO_M = 1600.0
METROS_POR_MINUTO = 500.0   # 30 km/h
COSTO_NEGATIVO_MIN = -1.0   # la bajada que devuelve un minuto (supuesto)


def adyacencia_tiempo(nodos, aristas, calle_negativa):
    """Adyacencia dirigida con costo en minutos y una calle negativa.

    Parámetros: nodos, aristas del recorte y la calle (a, b) cuyo costo
    se sustituye por COSTO_NEGATIVO_MIN.
    Devuelve: dict {nodo: [(vecino, minutos), ...]}.
    """
    ady = {n: [] for n in nodos}
    for a, b, longitud, unico in aristas:
        costo = (COSTO_NEGATIVO_MIN if (a, b) == calle_negativa
                 else longitud / METROS_POR_MINUTO)
        ady[a].append((b, costo))
        if not unico:
            ady[b].append((a, longitud / METROS_POR_MINUTO))
    return ady


def elegir_calle_negativa(nodos, aristas, origen):
    """Busca la calle de sentido único donde Dijkstra se equivoca.

    Parámetros: nodos, aristas del recorte y origen.
    Devuelve: (calle, destino) donde el destino se asienta en Dijkstra
    antes de descubrir la bajada, la mejora vía la calle negativa es
    grande y no hay ciclo negativo (volver del destino a la calle
    cuesta más que el minuto que devuelve).
    """
    ady_metros = {n: [] for n in nodos}
    for a, b, longitud, unico in aristas:
        ady_metros[a].append((b, longitud))
        if not unico:
            ady_metros[b].append((a, longitud))
    dist = dijkstra(ady_metros, origen)["dist"]
    neg_m = -COSTO_NEGATIVO_MIN * METROS_POR_MINUTO
    candidatas = []
    for a, b, longitud, unico in aristas:
        if not unico or a not in dist or b not in dist:
            continue
        mejora = dist[b] - (dist[a] - neg_m)
        if dist[a] > dist[b] and mejora > 400:
            candidatas.append((mejora, dist[b], a, b))
    candidatas.sort(reverse=True)
    for mejora, _, a, b in candidatas:
        regreso = dijkstra(ady_metros, b, a)["distancia_m"]
        if regreso is not None and regreso > neg_m + 50:
            return (a, b), b
    raise RuntimeError("sin calle negativa válida en el recorte")


def dijkstra_tiempo(ady, origen, destino):
    """Dijkstra clásico sobre costos en minutos (falla con negativos).

    Parámetros: adyacencia en minutos, origen y destino.
    Devuelve: dict con costo_min al destino, ruta y calles exploradas
    en orden. Asienta cada cruce una sola vez: ahí está el fallo.
    """
    dist = {origen: 0.0}
    previo = {}
    cerrados = set()
    exploradas = []
    cola = [(0.0, origen)]
    while cola:
        d, nodo = heapq.heappop(cola)
        if nodo in cerrados:
            continue
        cerrados.add(nodo)
        if nodo == destino:
            break
        for vecino, costo in ady[nodo]:
            exploradas.append((nodo, vecino))
            nueva = d + costo
            if nueva < dist.get(vecino, float("inf")):
                dist[vecino] = nueva
                previo[vecino] = nodo
                heapq.heappush(cola, (nueva, vecino))
    return {"costo_min": dist.get(destino), "ruta": _ruta(previo, destino),
            "exploradas": exploradas}


def bellman_ford(ady, origen, destino):
    """Bellman-Ford: relaja todas las calles ronda tras ronda.

    Parámetros: adyacencia en minutos (admite negativos sin ciclos
    negativos), origen y destino.
    Devuelve: dict con costo_min óptimo, ruta, rondas de relajación,
    relajaciones exitosas en orden (para animar) y si detectó un ciclo
    negativo (no debería en esta construcción).
    """
    dist = {n: float("inf") for n in ady}
    dist[origen] = 0.0
    previo = {}
    calles = [(a, b, costo) for a in ady for b, costo in ady[a]]
    exitosas = []
    rondas = 0
    for ronda in range(len(ady)):
        rondas = ronda + 1
        cambio = False
        for a, b, costo in calles:
            if dist[a] + costo < dist[b] - 1e-12:
                dist[b] = dist[a] + costo
                previo[b] = a
                exitosas.append((a, b))
                cambio = True
        if not cambio:
            break
    ciclo_negativo = any(dist[a] + costo < dist[b] - 1e-12
                         for a, b, costo in calles)
    return {"costo_min": dist[destino], "ruta": _ruta(previo, destino),
            "rondas": rondas, "exitosas": exitosas,
            "ciclo_negativo": ciclo_negativo}


def _ruta(previo, destino):
    """Reconstruye la ruta origen→destino desde los predecesores.

    Parámetros: dict de predecesores y destino.
    Devuelve: lista de nodos de la ruta (vacía si no se alcanzó).
    """
    if destino not in previo and previo:
        return []
    ruta, nodo = [], destino
    while nodo is not None:
        ruta.append(nodo)
        nodo = previo.get(nodo)
    return ruta[::-1]


def medir():
    """Construye el caso, corre Dijkstra y Bellman-Ford y mide el fallo.

    Devuelve: dict con nodos, vista, paneles, calle negativa, destino y
    resultados de ambos algoritmos para cifras y tests.
    """
    nodos_todos, aristas_todas = cargar_grafo()
    nodos, aristas = subgrafo_radio(nodos_todos, aristas_todas,
                                    *CENTRO, RADIO_M)
    origen = nodo_mas_cercano(nodos, *CENTRO)[0]
    calle_negativa, destino = elegir_calle_negativa(nodos, aristas, origen)
    ady = adyacencia_tiempo(nodos, aristas, calle_negativa)
    res_dijkstra = dijkstra_tiempo(ady, origen, destino)
    res_bf = bellman_ford(ady, origen, destino)

    marcas = [(origen, "Catedral", "blanco", 13),
              (destino, "destino", "vino", 13),
              (calle_negativa[0], "la bajada −1 min", "vino", 11)]
    paneles = [
        {"nombre": "Dijkstra · se equivoca",
         "segmentos": [(a, b, "dorado", 3)
                       for a, b in res_dijkstra["exploradas"]],
         "marcas": marcas, "rutas": [(res_dijkstra["ruta"], "vino")],
         "contador": {"plantilla": "{v} min según Dijkstra",
                      "inicio": 0, "fin": res_dijkstra["costo_min"],
                      "decimales": 2}},
        {"nombre": "Bellman-Ford · relaja todo",
         "segmentos": [(a, b, "teal", 3) for a, b in res_bf["exitosas"]],
         "marcas": marcas, "rutas": [(res_bf["ruta"], "vino")],
         "contador": {"plantilla": "{v} min, el óptimo",
                      "inicio": 0, "fin": res_bf["costo_min"],
                      "decimales": 2}},
    ]
    return {
        "nodos": nodos, "aristas_vista": aristas,
        "recuadro_ids": res_dijkstra["ruta"] + res_bf["ruta"],
        "paneles": paneles,
        "origen": origen, "destino": destino,
        "calle_negativa": calle_negativa,
        "dijkstra": res_dijkstra, "bellman_ford": res_bf,
    }


def cifras(medicion):
    """Extrae las cifras publicables de una medición.

    Parámetros: el dict de ``medir``.
    Devuelve: dict JSON-serializable con costos de ambos, error de
    Dijkstra y rondas de relajación de Bellman-Ford.
    """
    d = medicion["dijkstra"]["costo_min"]
    bf = medicion["bellman_ford"]["costo_min"]
    return {
        "costo_dijkstra_min": d,
        "costo_bellman_ford_min": bf,
        "error_dijkstra_min": d - bf,
        "rondas_relajacion": medicion["bellman_ford"]["rondas"],
        "relajaciones_exitosas": len(medicion["bellman_ford"]["exitosas"]),
        "costo_calle_negativa_min": COSTO_NEGATIVO_MIN,
        "cruces": len(medicion["nodos"]),
    }


def main():
    """Mide, guarda cifras.json junto a este archivo e imprime el resumen."""
    datos = cifras(medir())
    ruta = Path(__file__).resolve().parent / "cifras.json"
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False))
    print(f"Dijkstra: {datos['costo_dijkstra_min']:.2f} min (equivocado)")
    print(f"Bellman-Ford: {datos['costo_bellman_ford_min']:.2f} min "
          f"en {datos['rondas_relajacion']} rondas")
    print(f"error de Dijkstra: {datos['error_dijkstra_min']:.2f} min")


if __name__ == "__main__":
    main()
