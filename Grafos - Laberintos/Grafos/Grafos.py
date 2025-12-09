#Grafos.py

from __future__ import annotations
from collections import deque
from typing import Any, Dict, List, Optional, Tuple, Iterable, Set
import heapq
import copy as _copy

Weight = float
AdjList = Dict[Any, List[Tuple[Any, Weight]]]


class Graph:
    """
    Grafo con matriz y lista de adyacencia sincronizadas.

    Soporta grafos dirigidos/no dirigidos y ponderados/no ponderados.
    - En los no ponderados, cualquier arista se guarda con peso 1.0 internamente.
    """

    def __init__(self, directed: bool = False, weighted: bool = False) -> None:
        """Inicializa un grafo vacío."""
        self.directed = directed
        self.weighted = weighted
        self._index_of: Dict[Any, int] = {}
        self._label_of: List[Any] = []
        self._matrix: List[List[Weight]] = []
        self._adj_list: AdjList = {}

    # ---------------- Utilidades internas ----------------

    def _resize_matrix(self, new_n: int) -> None:
        """Ajusta la matriz a tamaño new_n x new_n rellenando con 0.0."""
        old_n = len(self._matrix)
        if new_n == old_n:
            return
        for row in self._matrix:
            row.extend([0.0] * (new_n - old_n))
        for _ in range(new_n - old_n):
            self._matrix.append([0.0] * new_n)

    def _ensure_vertex(self, label: Any) -> None:
        """Agrega el vértice si no existe (sin duplicados)."""
        if label in self._index_of:
            return
        idx = len(self._label_of)
        self._index_of[label] = idx
        self._label_of.append(label)
        self._adj_list[label] = []
        self._resize_matrix(idx + 1)

    def _validate_vertex_exists(self, label: Any) -> None:
        """Lanza KeyError si el vértice no existe."""
        if label not in self._index_of:
            raise KeyError(f"Vértice no existe: {label}")

    # ---------------- Getters y Setters ----------------

    def get_adjacency_matrix(self) -> List[List[Weight]]:
        """Devuelve una copia profunda de la matriz de adyacencia."""
        return [row[:] for row in self._matrix]

    def set_adjacency_matrix(
        self, matrix: List[List[Weight]], labels: Optional[List[Any]] = None
    ) -> None:
        """
        Asigna la matriz (n x n) y reconstruye la lista de adyacencia.

        Args:
            matrix: lista de listas cuadrada n x n (0.0 = ausencia de arista).
            labels: lista opcional de n etiquetas (orden corresponde a índices).
        """
        n = len(matrix)
        if any(len(row) != n for row in matrix):
            raise ValueError("La matriz debe ser cuadrada (n x n).")
        if labels is not None and len(labels) != n:
            raise ValueError("La lista de etiquetas debe tener longitud n.")
        if labels is None:
            labels = list(range(n))

        self._index_of = {label: i for i, label in enumerate(labels)}
        self._label_of = labels[:]
        self._matrix = [[float(matrix[i][j]) for j in range(n)] for i in range(n)]
        self._adj_list = {label: [] for label in labels}

        for i, u in enumerate(labels):
            for j, v in enumerate(labels):
                val = self._matrix[i][j]
                if val != 0.0:
                    weight = float(val) if self.weighted else 1.0
                    self._adj_list[u].append((v, weight))

        if not self.directed:
            # Asegura simetría en matriz y lista de adyacencia
            for i, u in enumerate(labels):
                for j, v in enumerate(labels):
                    w = self._matrix[i][j]
                    if w != 0.0:
                        self._matrix[j][i] = float(w)
                        if (u, float(w)) not in self._adj_list.get(v, []):
                            self._adj_list[v].append((u, float(w)))

    def get_adjacency_list(self) -> AdjList:
        """Devuelve una copia profunda de la lista de adyacencia."""
        return {u: [(v, w) for (v, w) in neighs]
                for u, neighs in self._adj_list.items()}

    def set_adjacency_list(self, adj_list: AdjList) -> None:
        """
        Asigna la lista de adyacencia y reconstruye la matriz.

        Args:
            adj_list: dict donde key=label y value=list of (neighbor_label, weight)
        """
        labels: List[Any] = list(adj_list.keys())
        for neighs in adj_list.values():
            for v, _ in neighs:
                if v not in labels:
                    labels.append(v)

        self._index_of = {label: i for i, label in enumerate(labels)}
        self._label_of = labels[:]

        n = len(labels)
        self._matrix = [[0.0] * n for _ in range(n)]
        self._adj_list = {label: [] for label in labels}

        for u, neighs in adj_list.items():
            for v, w in neighs:
                weight = float(w) if self.weighted else 1.0
                self._adj_list[u].append((v, weight))
                i = self._index_of[u]
                j = self._index_of[v]
                self._matrix[i][j] = weight
                if not self.directed:
                    self._matrix[j][i] = weight
                    if (u, weight) not in self._adj_list.get(v, []):
                        self._adj_list[v].append((u, weight))

    # ---------------- Operaciones básicas ----------------

    def clear(self) -> None:
        """Limpia completamente el grafo."""
        self._index_of.clear()
        self._label_of.clear()
        self._matrix.clear()
        self._adj_list.clear()

    def copy(self) -> "Graph":
        """Copia profunda del grafo."""
        g = Graph(self.directed, self.weighted)
        g._index_of = self._index_of.copy()
        g._label_of = self._label_of[:]
        g._matrix = [row[:] for row in self._matrix]
        g._adj_list = self.get_adjacency_list()
        return g

    def add_vertex(self, label: Any) -> None:
        """Agrega un vértice (si no existe)."""
        self._ensure_vertex(label)

    def remove_vertex(self, label: Any) -> None:
        """Elimina vértice y todas sus aristas (reconstruye representaciones)."""
        self._validate_vertex_exists(label)

        # Elimina label de las estructuras
        _ = self._index_of.pop(label)
        self._label_of = [lbl for lbl in self._label_of if lbl != label]

        # Reconstruye index_of con nuevos índices
        self._index_of = {lbl: i for i, lbl in enumerate(self._label_of)}

        # Quita del adj_list
        if label in self._adj_list:
            del self._adj_list[label]
        for u, neighs in list(self._adj_list.items()):
            self._adj_list[u] = [(v, w) for (v, w) in neighs if v != label]

        # Reconstruye matriz desde adj_list
        self.set_adjacency_list(self._adj_list)

    def add_edge(self, u: Any, v: Any, weight: Optional[Weight] = None) -> None:
        """Agrega una arista u->v (crea vértices si es necesario)."""
        if not self.weighted:
            weight = 1.0
        elif weight is None:
            raise ValueError("En grafos ponderados debe proporcionarse un peso.")

        self._ensure_vertex(u)
        self._ensure_vertex(v)

        i = self._index_of[u]
        j = self._index_of[v]
        self._matrix[i][j] = float(weight)

        # Actualiza adj_list (reemplaza si existe)
        self._adj_list[u] = [(x, w) for (x, w) in self._adj_list[u] if x != v]
        self._adj_list[u].append((v, float(weight)))

        if not self.directed:
            self._matrix[j][i] = float(weight)
            self._adj_list[v] = [(x, w)
                                 for (x, w) in self._adj_list[v] if x != u]
            self._adj_list[v].append((u, float(weight)))

    def remove_edge(self, u: Any, v: Any) -> None:
        """Elimina la arista u->v (y espejo si no dirigido)."""
        self._validate_vertex_exists(u)
        self._validate_vertex_exists(v)

        i = self._index_of[u]
        j = self._index_of[v]
        self._matrix[i][j] = 0.0
        self._adj_list[u] = [(x, w)
                             for (x, w) in self._adj_list[u] if x != v]
        if not self.directed:
            self._matrix[j][i] = 0.0
            self._adj_list[v] = [(x, w)
                                 for (x, w) in self._adj_list[v] if x != u]

    def neighbors(self, u: Any) -> List[Any]:
        """Devuelve lista de vecinos (solo etiquetas)."""
        self._validate_vertex_exists(u)
        return [v for (v, _) in self._adj_list[u]]

    def degree(self, u: Any) -> int:
        """Grado de un vértice. Para dirigidos devuelve out-degree."""
        self._validate_vertex_exists(u)
        return len(self._adj_list[u])

    def has_edge(self, u: Any, v: Any) -> bool:
        """True si existe arista u->v."""
        if u not in self._index_of or v not in self._index_of:
            return False
        i, j = self._index_of[u], self._index_of[v]
        return self._matrix[i][j] != 0.0

    def to_edge_list(self) -> List[Tuple[Any, Any, Weight]]:
        """
        Devuelve lista de aristas (u, v, weight).
        En no dirigido evita duplicados (usa i<j).
        """
        edges: List[Tuple[Any, Any, Weight]] = []
        for i, u in enumerate(self._label_of):
            for j, v in enumerate(self._label_of):
                w = self._matrix[i][j]
                if w == 0.0:
                    continue
                if self.directed:
                    edges.append((u, v, w))
                else:
                    if i < j:
                        edges.append((u, v, w))
        return edges

    def from_edge_list(self, edges: Iterable[Tuple[Any, Any, Weight | int | float]]) -> None:
        """Construye el grafo desde una lista de aristas (u, v, w). Limpia lo previo."""
        self.clear()
        for u, v, w in edges:
            self.add_edge(u, v, float(w) if self.weighted else 1.0)

    # ---------------- Recorridos y caminos ----------------

    def bfs(self, start: Any) -> List[Any]:
        """Recorrido en anchura (BFS). Devuelve el orden de visita."""
        self._validate_vertex_exists(start)
        visited = set([start])
        order: List[Any] = []
        queue = deque([start])
        while queue:
            u = queue.popleft()
            order.append(u)
            for v, _ in self._adj_list.get(u, []):
                if v not in visited:
                    visited.add(v)
                    queue.append(v)
        return order

    def dfs(self, start: Any) -> List[Any]:
        """Recorrido en profundidad (DFS). Devuelve el orden de visita."""
        self._validate_vertex_exists(start)
        visited = set()
        order: List[Any] = []

        def _dfs(u: Any) -> None:
            visited.add(u)
            order.append(u)
            for v, _ in self._adj_list.get(u, []):
                if v not in visited:
                    _dfs(v)

        _dfs(start)
        return order

    def shortest_path_bfs(self, start: Any, end: Any) -> List[Any]:
        """Camino más corto en grafo NO ponderado (o tratado como tal)."""
        self._validate_vertex_exists(start)
        self._validate_vertex_exists(end)
        parent: Dict[Any, Optional[Any]] = {start: None}
        q = deque([start])
        while q:
            u = q.popleft()
            if u == end:
                break
            for v, _ in self._adj_list.get(u, []):
                if v not in parent:
                    parent[v] = u
                    q.append(v)
        if end not in parent:
            return []
        path: List[Any] = []
        cur: Optional[Any] = end
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        return list(reversed(path))

    def dijkstra(self, start: Any) -> Dict[Any, float]:
        """Dijkstra: distancias mínimas desde start (requiere weighted=True)."""
        self._validate_vertex_exists(start)
        dist: Dict[Any, float] = {v: float("inf") for v in self._label_of}
        dist[start] = 0.0
        pq: List[Tuple[float, Any]] = [(0.0, start)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            for v, w in self._adj_list.get(u, []):
                nd = d + float(w)
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        return dist

    def shortest_path_dijkstra(self, start: Any, end: Any) -> List[Any]:
        """Camino mínimo con Dijkstra (ponderado)."""
        self._validate_vertex_exists(start)
        self._validate_vertex_exists(end)
        dist: Dict[Any, float] = {v: float("inf") for v in self._label_of}
        parent: Dict[Any, Optional[Any]] = {start: None}
        dist[start] = 0.0
        pq: List[Tuple[float, Any]] = [(0.0, start)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            if u == end:
                break
            for v, w in self._adj_list.get(u, []):
                nd = d + float(w)
                if nd < dist[v]:
                    dist[v] = nd
                    parent[v] = u
                    heapq.heappush(pq, (nd, v))
        if end not in parent and end != start:
            return []
        path: List[Any] = []
        cur: Optional[Any] = end
        while cur is not None:
            path.append(cur)
            cur = parent.get(cur)
        return list(reversed(path))

    # ---------------- Otras utilidades ----------------

    def connected_components(self) -> List[Set[Any]]:
        """Componentes conexas (para no dirigidos)."""
        if self.directed:
            raise ValueError("connected_components() es para grafos no dirigidos.")
        seen: Set[Any] = set()
        comps: List[Set[Any]] = []
        for u in self._label_of:
            if u in seen:
                continue
            comp: Set[Any] = set()
            q = deque([u])
            seen.add(u)
            while q:
                x = q.popleft()
                comp.add(x)
                for v, _ in self._adj_list.get(x, []):
                    if v not in seen:
                        seen.add(v)
                        q.append(v)
            comps.append(comp)
        return comps

    def transpose(self) -> "Graph":
        """Devuelve el grafo transpuesto (solo tiene sentido en dirigidos)."""
        if not self.directed:
            return self.copy()
        g = Graph(directed=True, weighted=self.weighted)
        g._label_of = self._label_of[:]
        g._index_of = self._index_of.copy()
        n = len(self._label_of)
        g._matrix = [[0.0] * n for _ in range(n)]
        g._adj_list = {u: [] for u in self._label_of}
        for i, u in enumerate(self._label_of):
            for j, v in enumerate(self._label_of):
                w = self._matrix[i][j]
                if w != 0.0:
                    g._matrix[j][i] = w
        for i, u in enumerate(self._label_of):
            for j, v in enumerate(self._label_of):
                w = g._matrix[i][j]
                if w != 0.0:
                    g._adj_list[u].append((v, w))
        return g

    def __str__(self) -> str:
        return (
            f"Grafo(dirigido={self.directed}, "
            f"ponderado={self.weighted}, n={len(self._label_of)})"
        )
