# MVIAS.py
from __future__ import annotations
from collections import deque
from typing import Deque, Generic, List, Optional, Tuple, TypeVar

from NODOMVIAS import NodoMVias

T = TypeVar("T")


class ArbolBinarioMVias(Generic[T]):

    __slots__ = ("_m", "_root", "_size")

    def __init__(self, m: int = 5) -> None:
        if m < 3:
            raise ValueError("El grado m debe ser >= 3")
        self._m: int = m
        self._root: Optional[NodoMVias[T]] = None
        self._size: int = 0

    def es_vacio(self) -> bool:
        return self._root is None

    def get_grado(self) -> int:
        return self._m

    def get_tamano(self) -> int:
        return self._size

    def get_raiz(self) -> Optional[NodoMVias[T]]:
        return self._root

    def limpiar(self) -> None:
        self._root = None
        self._size = 0

    def buscar(self, value: T) -> bool:
        n = self._root
        while n is not None:
            for k in n.keys:
                if k is None:
                    break
                if value == k:
                    return True
            idx = n.child_index_for(value)
            if idx == -1:
                return True
            n = n.children[idx]
        return False

    def insertar(self, value: T) -> None:
        if self._root is None:
            self._root = NodoMVias(self._m, initial_key=value)
            self._size = 1
            return
        if self.buscar(value):
            return

        n = self._root
        while True:
            if n.is_leaf():
                if n.has_space():
                    n.insert_key_sorted(value)
                    self._size += 1
                    return
                idx = n.child_index_for(value)
                if idx == -1:
                    return
                if n.children[idx] is None:
                    n.children[idx] = NodoMVias(self._m, initial_key=value)
                    self._size += 1
                    return
                n = n.children[idx]
            else:
                idx = n.child_index_for(value)
                if idx == -1:
                    return
                if n.children[idx] is None:
                    n.children[idx] = NodoMVias(self._m, initial_key=value)
                    self._size += 1
                    return
                n = n.children[idx]

    def eliminar(self, value: T) -> bool:
        self._root, eliminado = self._eliminar_rec(self._root, value)
        if eliminado:
            self._size -= 1
        return eliminado

    def _eliminar_rec(
        self, nodo: Optional[NodoMVias[T]], value: T
    ) -> Tuple[Optional[NodoMVias[T]], bool]:
        if nodo is None:
            return None, False

        for i, k in enumerate(nodo.keys):
            if k is None:
                break
            if value == k:
                if nodo.is_leaf():
                    nodo.keys[i] = None
                    nodo.keys.sort(key=lambda x: (x is None, x))
                    return nodo, True
                idx = i + 1
                sucesor = self._min_en_subarbol(nodo.children[idx])
                nodo.keys[i] = sucesor
                hijo, _ = self._eliminar_rec(nodo.children[idx], sucesor)
                nodo.children[idx] = hijo
                return nodo, True

        idx = nodo.child_index_for(value)
        if idx == -1:
            return nodo, False
        hijo, eliminado = self._eliminar_rec(nodo.children[idx], value)
        nodo.children[idx] = hijo
        return nodo, eliminado

    def _min_en_subarbol(self, nodo: Optional[NodoMVias[T]]) -> T:
        actual = nodo
        while actual and actual.children[0] is not None:
            actual = actual.children[0]
        for k in actual.keys:  
            if k is not None:
                return k  
        raise ValueError("Subárbol vacío al buscar mínimo")

    def inorden(self) -> List[T]:
        res: List[T] = []
        self._inorden_rec(self._root, res)
        return res

    def _inorden_rec(self, n: Optional[NodoMVias[T]], out: List[T]) -> None:
        if n is None:
            return
        keys = [k for k in n.keys if k is not None]
        for i, k in enumerate(keys):
            self._inorden_rec(n.children[i], out)
            out.append(k)
        self._inorden_rec(n.children[len(keys)], out)

    def preorden(self) -> List[T]:
        res: List[T] = []
        self._preorden_rec(self._root, res)
        return res

    def _preorden_rec(self, n: Optional[NodoMVias[T]], out: List[T]) -> None:
        if n is None:
            return
        keys = [k for k in n.keys if k is not None]
        out.extend(keys)
        for c in n.children:
            self._preorden_rec(c, out)

    def postorden(self) -> List[T]:
        res: List[T] = []
        self._postorden_rec(self._root, res)
        return res

    def _postorden_rec(self, n: Optional[NodoMVias[T]], out: List[T]) -> None:
        if n is None:
            return
        for c in n.children:
            self._postorden_rec(c, out)
        keys = [k for k in n.keys if k is not None]
        out.extend(keys)

    def amplitud(self) -> List[T]:
        out: List[T] = []
        if self._root is None:
            return out
        q: Deque[NodoMVias[T]] = deque([self._root])
        while q:
            n = q.popleft()
            for k in n.keys:
                if k is not None:
                    out.append(k)
            for c in n.children:
                if c is not None:
                    q.append(c)
        return out

    def altura(self) -> int:
        def _h(n: Optional[NodoMVias[T]]) -> int:
            if n is None:
                return 0
            if n.is_leaf():
                return 1
            subs = [_h(c) for c in n.children if c is not None]
            return 1 + (max(subs) if subs else 0)
        return _h(self._root)

    def cantidad(self) -> int:
        return self._size

    def obtener_estructura_visual(self) -> str:
        return self.ObtenerEstructuraVisual()

    def ObtenerEstructuraVisual(self) -> str:
        if self.es_vacio():
            return "Árbol vacío"
        return self._ascii_rec(self._root, "", True).rstrip()

    def _ascii_rec(self, n: Optional[NodoMVias[T]], prefijo: str, es_ultimo: bool) -> str:
        if n is None:
            return ""
        conector = "└──" if es_ultimo else "┌──"
        keys = [str(k) for k in n.keys if k is not None]
        etiqueta = "[" + "|".join(keys) + "]" if keys else "[]"

        pref_der = prefijo + ("│   " if es_ultimo else "    ")
        pref_izq = prefijo + ("    " if es_ultimo else "│   ")
        out = ""

        for i in range(self._m - 1, -1, -1):
            if n.children[i] is not None:
                out += self._ascii_rec(n.children[i], pref_der, False)

        out += (f"{prefijo}{conector}{etiqueta}\n") if prefijo else (f"{etiqueta}\n")

        for i in range(0, self._m):
            if n.children[i] is not None:
                out += self._ascii_rec(n.children[i], pref_izq, True)

        return out
