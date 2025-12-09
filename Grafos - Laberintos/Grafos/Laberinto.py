#Laberinto.py

from collections import deque
from typing import Any, Dict, List, Optional, Tuple
import random

try:
    from Grafos import Graph
except ImportError:
    Weight = float
    AdjList = Dict[Any, List[Tuple[Any, Weight]]]

    class Graph:
        """Grafo no dirigido/dirigido, ponderado/no ponderado con matriz y lista."""

        def __init__(self, directed: bool = False, weighted: bool = False) -> None:
            self.directed = directed
            self.weighted = weighted
            self._index_of: Dict[Any, int] = {}
            self._label_of: List[Any] = []
            self._matrix: List[List[Weight]] = []
            self._adj_list: AdjList = {}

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
            """Agrega el vértice si no existe."""
            if label in self._index_of:
                return
            idx = len(self._label_of)
            self._index_of[label] = idx
            self._label_of.append(label)
            self._adj_list[label] = []
            self._resize_matrix(idx + 1)

        def add_vertex(self, label: Any) -> None:
            """Agrega un vértice."""
            self._ensure_vertex(label)

        def add_edge(self, u: Any, v: Any, weight: Optional[Weight] = None) -> None:
            """Agrega una arista entre dos vértices."""
            if not self.weighted:
                weight = 1.0
            elif weight is None:
                raise ValueError("Falta peso en grafo ponderado.")
            self._ensure_vertex(u)
            self._ensure_vertex(v)
            i = self._index_of[u]
            j = self._index_of[v]
            self._matrix[i][j] = float(weight)
            self._adj_list[u] = [(x, w) for (x, w)
                                 in self._adj_list[u] if x != v]
            self._adj_list[u].append((v, float(weight)))
            if not self.directed:
                self._matrix[j][i] = float(weight)
                self._adj_list[v] = [(x, w) for (x, w)
                                     in self._adj_list[v] if x != u]
                self._adj_list[v].append((u, float(weight)))

        def neighbors(self, u: Any) -> List[Any]:
            """Devuelve los vecinos de un vértice."""
            return [v for (v, _) in self._adj_list.get(u, [])]


# ==== Tipos ====
Cell = Tuple[int, int]


class Maze:
    """Generador de laberintos usando grafos (celdas como nodos)."""

    def __init__(self, rows: int, cols: int, seed: Optional[int] = None):
        if rows < 2 or cols < 2:
            raise ValueError("El laberinto debe tener al menos 2x2 celdas.")
        self.rows = rows
        self.cols = cols
        if seed is not None:
            random.seed(seed)
        self.graph = Graph(directed=False, weighted=False)
        # Conjunto de paredes existentes entre celdas adyacentes
        self.walls = set()
        self._build_grid_graph()

    # ---------- Construcción base ----------

    def _build_grid_graph(self) -> None:
        """Crea todos los nodos y, por defecto, deja todas las paredes activas."""
        for r in range(self.rows):
            for c in range(self.cols):
                self.graph.add_vertex((r, c))

        # Crea todas las paredes posibles
        for r in range(self.rows):
            for c in range(self.cols):
                if c < self.cols - 1:
                    self.walls.add(((r, c), (r, c + 1)))
                if r < self.rows - 1:
                    self.walls.add(((r, c), (r + 1, c)))

    def _get_neighbor_cells(self, cell: Cell) -> List[Cell]:
        """Obtiene las celdas vecinas (4 direcciones)."""
        r, c = cell
        out = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                out.append((nr, nc))
        return out

    # ---------- Algoritmos de generación ----------

    def generate_dfs(self) -> None:
        """Algoritmo DFS (backtracking): abre paredes para crear un laberinto perfecto."""
        start = (random.randint(0, self.rows - 1),
                 random.randint(0, self.cols - 1))
        stack = [start]
        visited = {start}
        while stack:
            cur = stack[-1]
            neighs = [n for n in self._get_neighbor_cells(cur) if n not in visited]
            if neighs:
                nxt = random.choice(neighs)
                self._remove_wall(cur, nxt)
                visited.add(nxt)
                stack.append(nxt)
            else:
                stack.pop()

    def generate_prim(self) -> None:
        """Algoritmo de Prim aleatorio: abre paredes hacia celdas no visitadas."""
        start = (random.randint(0, self.rows - 1),
                 random.randint(0, self.cols - 1))
        visited = {start}
        frontier = []

        def push_frontier(cell: Cell):
            """Agrega las paredes de frontera de una celda."""
            for nb in self._get_neighbor_cells(cell):
                if nb not in visited:
                    frontier.append((cell, nb))

        push_frontier(start)
        while frontier:
            a, b = random.choice(frontier)
            frontier.remove((a, b))
            if b in visited:
                continue
            # Abre pared a->b
            self._remove_wall(a, b)
            visited.add(b)
            push_frontier(b)

    # ---------- Manejo de paredes y adyacencias ----------

    def _remove_wall(self, cell1: Cell, cell2: Cell) -> None:
        """Elimina la pared entre dos celdas adyacentes y crea arista en el grafo."""
        self.graph.add_edge(cell1, cell2)
        if (cell1, cell2) in self.walls:
            self.walls.remove((cell1, cell2))
        elif (cell2, cell1) in self.walls:
            self.walls.remove((cell2, cell1))

    def has_wall(self, cell1: Cell, cell2: Cell) -> bool:
        """Devuelve True si existe pared entre dos celdas."""
        return (cell1, cell2) in self.walls or (cell2, cell1) in self.walls

    def rebuild_graph_from_walls(self) -> None:
        """
        Reconstruye el grafo a partir de self.walls:
        si NO hay pared entre dos celdas adyacentes, se agrega la arista (pasillo).
        """
        self.graph = Graph(directed=False, weighted=False)
        for r in range(self.rows):
            for c in range(self.cols):
                self.graph.add_vertex((r, c))

        def neighbors4(r, c):
            """Devuelve las celdas vecinas válidas (4 direcciones)."""
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    yield (nr, nc)

        for r in range(self.rows):
            for c in range(self.cols):
                u = (r, c)
                for v in neighbors4(r, c):
                    if u < v and not self.has_wall(u, v):
                        self.graph.add_edge(u, v)

    # ---------- Algoritmos de solución ----------

    def solve_bfs(self, start: Cell, end: Cell) -> Optional[List[Cell]]:
        """Resuelve el laberinto usando BFS (camino más corto en pasos)."""
        if start not in self.graph._index_of or end not in self.graph._index_of:
            raise ValueError("Celda de inicio o fin no válida.")
        q = deque([(start, [start])])
        visited = {start}
        while q:
            cur, path = q.popleft()
            if cur == end:
                return path
            for nb in self.graph.neighbors(cur):
                if nb not in visited:
                    visited.add(nb)
                    q.append((nb, path + [nb]))
        return None

    def solve_astar(self, start: Cell, end: Cell) -> Optional[List[Cell]]:
        """Resuelve el laberinto con A* (heurística Manhattan)."""
        import heapq
        if start not in self.graph._index_of or end not in self.graph._index_of:
            raise ValueError("Celda de inicio o fin no válida.")

        def h(a: Cell, b: Cell) -> int:
            """Heurística Manhattan."""
            return abs(a[0] - b[0]) + abs(a[1] - b[1])

        g = {start: 0}
        parent: Dict[Cell, Optional[Cell]] = {start: None}
        pq: List[Tuple[int, Cell]] = [(h(start, end), start)]

        while pq:
            _, u = heapq.heappop(pq)
            if u == end:
                break
            for v in self.graph.neighbors(u):
                cost = g[u] + 1
                if cost < g.get(v, 10**9):
                    g[v] = cost
                    parent[v] = u
                    heapq.heappush(pq, (cost + h(v, end), v))

        if end not in parent:
            return None
        path: List[Cell] = []
        cur: Optional[Cell] = end
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        return list(reversed(path))

    # ---------- Utilidades ----------

    def get_all_cells(self) -> List[Cell]:
        """Devuelve todas las celdas (r, c) del laberinto."""
        return [(r, c) for r in range(self.rows) for c in range(self.cols)]

    def reset(self) -> None:
        """Reinicia el laberinto a su estado inicial (todas las paredes cerradas)."""
        self.graph = Graph(directed=False, weighted=False)
        self.walls.clear()
        self._build_grid_graph()

    def __str__(self) -> str:
        """Devuelve una representación legible del laberinto."""
        return f"Laberinto({self.rows}x{self.cols}, celdas={self.rows * self.cols})"
