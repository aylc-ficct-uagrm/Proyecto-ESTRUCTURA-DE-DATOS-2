# NODOMVIAS.py
from __future__ import annotations
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class NodoMVias(Generic[T]):

    __slots__ = ("_m", "_keys", "_children")

    def __init__(self, m: int, *, initial_key: Optional[T] = None) -> None:
        if m < 3:
            raise ValueError("El grado m debe ser >= 3")
        self._m: int = m
        self._keys: List[Optional[T]] = [None] * (m - 1)
        self._children: List[Optional["NodoMVias[T]"]] = [None] * m

        if initial_key is not None:
            self._keys[0] = initial_key

    @property
    def m(self) -> int:
        return self._m

    @property
    def keys(self) -> List[Optional[T]]:
        return self._keys

    @property
    def children(self) -> List[Optional["NodoMVias[T]"]]:
        return self._children

    def is_leaf(self) -> bool:
        return all(c is None for c in self._children)

    def key_count(self) -> int:
        return sum(1 for k in self._keys if k is not None)

    def has_space(self) -> bool:
        return self.key_count() < (self._m - 1)

    def child_index_for(self, value: T) -> int:
        for i, k in enumerate(self._keys):
            if k is None:
                return i
            if value < k:
                return i
            if value == k:
                return -1
        return self._m - 1

    def insert_key_sorted(self, value: T) -> bool:
        if not self.has_space():
            return False
        vals = [k for k in self._keys if k is not None]
        if value in vals:
            return False
        vals.append(value)
        vals.sort()
        for i in range(self._m - 1):
            self._keys[i] = vals[i] if i < len(vals) else None
        return True

    def __repr__(self) -> str:
        vals = [str(k) for k in self._keys if k is not None]
        return f"NodoMVias(m={self._m}, keys=[{', '.join(vals)}])"
