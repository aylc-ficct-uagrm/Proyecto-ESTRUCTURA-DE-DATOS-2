# ABB.py
from typing import Generic, List, Optional, Tuple, TypeVar
from ABNODO import ClaseNodo

T = TypeVar("T")

class ArbolBinario(Generic[T]):

    def __init__(self) -> None:
        self.raiz: Optional[ClaseNodo[T]] = None
        self._size: int = 0

    def insertar_nodo_recursivo(self, x: T) -> None:
        self.raiz, inserted = self._insertar_rec(self.raiz, x)
        if inserted:
            self._size += 1

    def _insertar_rec(self, nodo: Optional[ClaseNodo[T]], valor: T) -> Tuple[ClaseNodo[T], bool]:
        if nodo is None:
            return ClaseNodo(valor), True
        if valor == nodo.valor:
            return nodo, False
        if valor < nodo.valor:
            hijo, inserted = self._insertar_rec(nodo.izquierdo, valor)
            nodo.izquierdo = hijo
        else:
            hijo, inserted = self._insertar_rec(nodo.derecho, valor)
            nodo.derecho = hijo
        return nodo, inserted

    def insertar(self, valor: T) -> None:
        self.insertar_nodo_recursivo(valor)

    def eliminar(self, valor: T) -> bool:
        self.raiz, eliminado = self._eliminar_rec(self.raiz, valor)
        if eliminado:
            self._size -= 1
        return eliminado

    def _eliminar_rec(self, nodo: Optional[ClaseNodo[T]], valor: T) -> Tuple[Optional[ClaseNodo[T]], bool]:
        if nodo is None:
            return None, False

        if valor < nodo.valor:
            nodo.izquierdo, eliminado = self._eliminar_rec(nodo.izquierdo, valor)
        elif valor > nodo.valor:
            nodo.derecho, eliminado = self._eliminar_rec(nodo.derecho, valor)
        else:
            eliminado = True
            if nodo.izquierdo is None:
                return nodo.derecho, True
            elif nodo.derecho is None:
                return nodo.izquierdo, True

            sucesor = self._minimo(nodo.derecho)
            nodo.valor = sucesor.valor
            nodo.derecho, _ = self._eliminar_rec(nodo.derecho, sucesor.valor)

        return nodo, eliminado

    def _minimo(self, nodo: ClaseNodo[T]) -> ClaseNodo[T]:
        while nodo.izquierdo is not None:
            nodo = nodo.izquierdo
        return nodo

    def buscar_x_recursivo(self, x: T) -> bool:
        return self._buscar_rec(self.raiz, x)

    def _buscar_rec(self, nodo: Optional[ClaseNodo[T]], valor: T) -> bool:
        if nodo is None:
            return False
        if valor == nodo.valor:
            return True
        if valor < nodo.valor:
            return self._buscar_rec(nodo.izquierdo, valor)
        return self._buscar_rec(nodo.derecho, valor)

    def inorden(self) -> List[T]:
        resultado = []
        self._inorden_rec(self.raiz, resultado)
        return resultado

    def _inorden_rec(self, nodo, resultado):
        if nodo:
            self._inorden_rec(nodo.izquierdo, resultado)
            resultado.append(nodo.valor)
            self._inorden_rec(nodo.derecho, resultado)

    def preorden(self) -> List[T]:
        resultado = []
        self._preorden_rec(self.raiz, resultado)
        return resultado

    def _preorden_rec(self, nodo, resultado):
        if nodo:
            resultado.append(nodo.valor)
            self._preorden_rec(nodo.izquierdo, resultado)
            self._preorden_rec(nodo.derecho, resultado)

    def postorden(self) -> List[T]:
        resultado = []
        self._postorden_rec(self.raiz, resultado)
        return resultado

    def _postorden_rec(self, nodo, resultado):
        if nodo:
            self._postorden_rec(nodo.izquierdo, resultado)
            self._postorden_rec(nodo.derecho, resultado)
            resultado.append(nodo.valor)

    def es_vacio(self) -> bool:
        return self.raiz is None

    def cantidad(self) -> int:
        return self._size

    def altura(self) -> int:
        return self._altura(self.raiz)

    def _altura(self, nodo: Optional[ClaseNodo[T]]) -> int:
        if nodo is None:
            return 0
        return 1 + max(self._altura(nodo.izquierdo), self._altura(nodo.derecho))

    def limpiar_arbol(self) -> None:
        self.raiz = None
        self._size = 0

    def ObtenerEstructuraVisual(self) -> str:
        if self.es_vacio():
            return "Arbol vacio"
        return self._estructuraVisualRecursiva(self.raiz, "", True).rstrip()

    def _estructuraVisualRecursiva(self, nodo, prefijo, esUltimo) -> str:
        if nodo is None:
            return ""
        conector = "└──" if esUltimo else "┌──"
        resultado = ""
        prefijo_der = prefijo + ("│   " if esUltimo else "    ")
        prefijo_izq = prefijo + ("    " if esUltimo else "│   ")
        if nodo.derecho:
            resultado += self._estructuraVisualRecursiva(nodo.derecho, prefijo_der, False)
        if prefijo:
            resultado += f"{prefijo}{conector}{nodo.valor}\n"
        else:
            resultado += f"{nodo.valor}\n"
        if nodo.izquierdo:
            resultado += self._estructuraVisualRecursiva(nodo.izquierdo, prefijo_izq, True)
        return resultado

    def crear_espejo(self):
        nuevo = ArbolBinario()
        nuevo.raiz = self._crear_espejo_rec(self.raiz)
        nuevo._size = self._size
        return nuevo

    def _crear_espejo_rec(self, nodo):
        if nodo is None:
            return None
        nuevo = ClaseNodo(nodo.valor)
        nuevo.izquierdo = self._crear_espejo_rec(nodo.derecho)
        nuevo.derecho = self._crear_espejo_rec(nodo.izquierdo)
        return nuevo

    def contar_nodos_espejo(self) -> int:
        if self.raiz is None:
            return 0

        cola = [self.raiz]
        niveles_espejo = 0

        while cola:
            tam = len(cola)
            comprobacion = []

            for _ in range(tam):
                nodo = cola.pop(0)

                comprobacion.append(nodo.izquierdo is not None)
                if nodo.izquierdo is not None:
                    cola.append(nodo.izquierdo)

                comprobacion.append(nodo.derecho is not None)
                if nodo.derecho is not None:
                    cola.append(nodo.derecho)

            if comprobacion and comprobacion == comprobacion[::-1]:
                niveles_espejo += 1

        return niveles_espejo
