# Cuando Dijkstra falla: Bellman-Ford en Morelia — Reox Lab

Vídeo corto de la serie **Algoritmos en Morelia**: Calles reales del centro con costo en minutos y una calle de sentido único a −1,0 min (supuesto declarado). Dijkstra da un costo equivocado; Bellman-Ford lo corrige relajando todo.

## Cifras medidas

- Costo según Dijkstra: **4,08 min** (equivocado)
- Costo óptimo Bellman-Ford: **3,08 min** en 34 rondas
- Error de Dijkstra: **1,00 min**

## Cómo correr

```sh
python3 modelo.py       # mide e imprime las cifras (cifras.json)
python3 test_modelo.py  # tests del modelo
python3 render.py       # vídeo 1080×1920, 45 s (necesita ffmpeg y PIL)
```

El grafo vial (`datos/morelia.json.gz`, 64 115 nodos y 77 782 tramos) se
descargó de OpenStreetMap con `descargar_grafo.py` (Overpass API) y se
reutiliza en toda la serie. La música es el tema propio de Reox Lab
(CC0 1.0), variante «épica» derivada del slug.

## Datos y licencias

Calles © colaboradores de OpenStreetMap, licencia ODbL.
Código y vídeo: Reox Lab. Simulado con Python.
