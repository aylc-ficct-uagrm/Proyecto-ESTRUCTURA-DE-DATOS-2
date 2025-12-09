# ABNODO.py
from __future__ import annotations
from typing import Optional, TypeVar, Generic

T = TypeVar("T")

class ClaseNodo(Generic[T]):

    def __init__(self, valor: T) -> None:
        self._valor: T = valor
        self._izquierdo: Optional["ClaseNodo[T]"] = None
        self._derecho: Optional["ClaseNodo[T]"] = None

    @property
    def valor(self) -> T:
        return self._valor

    @valor.setter
    def valor(self, v: T) -> None:
        self._valor = v

    @property
    def izquierdo(self) -> Optional["ClaseNodo[T]"]:
        return self._izquierdo

    @izquierdo.setter
    def izquierdo(self, nodo: Optional["ClaseNodo[T]"]) -> None:
        self._izquierdo = nodo

    @property
    def derecho(self) -> Optional["ClaseNodo[T]"]:
        return self._derecho

    @derecho.setter
    def derecho(self, nodo: Optional["ClaseNodo[T]"]) -> None:
        self._derecho = nodo

    def obtener_valor(self) -> T:
        return self._valor

    def establecer_valor(self, v: T) -> None:
        self._valor = v

    def obtener_hijo_izquierdo(self) -> Optional["ClaseNodo[T]"]:
        return self._izquierdo

    def establecer_hijo_izquierdo(self, nodo: Optional["ClaseNodo[T]"]) -> None:
        self._izquierdo = nodo

    def obtener_hijo_derecho(self) -> Optional["ClaseNodo[T]"]:
        return self._derecho

    def establecer_hijo_derecho(self, nodo: Optional["ClaseNodo[T]"]) -> None:
        self._derecho = nodo

    def es_hoja(self) -> bool:
        return self._izquierdo is None and self._derecho is None

    def __repr__(self) -> str:
        return f"ClaseNodo({self._valor!r})"
