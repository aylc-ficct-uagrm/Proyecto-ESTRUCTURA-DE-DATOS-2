# AVL.py
from __future__ import annotations
from typing import Optional, Tuple, TypeVar, Generic
from ABB import ArbolBinario
from ABNODO import ClaseNodo

T = TypeVar("T")

class NodoAVL(ClaseNodo[T]):
    """Nodo especializado para árboles AVL con información de altura."""
    
    def __init__(self, valor: T) -> None:
        super().__init__(valor)
        self._altura: int = 1
    
    @property
    def altura(self) -> int:
        return self._altura
    
    @altura.setter
    def altura(self, h: int) -> None:
        self._altura = h
    
    def actualizar_altura(self) -> None:
        """Actualiza la altura del nodo basado en las alturas de sus hijos."""
        altura_izq = self.izquierdo.altura if self.izquierdo else 0
        altura_der = self.derecho.altura if self.derecho else 0
        self._altura = 1 + max(altura_izq, altura_der)
    
    def factor_equilibrio(self) -> int:
        """Calcula el factor de equilibrio (altura_derecha - altura_izquierda)."""
        altura_izq = self.izquierdo.altura if self.izquierdo else 0
        altura_der = self.derecho.altura if self.derecho else 0
        return altura_der - altura_izq
    
    def __repr__(self) -> str:
        return f"NodoAVL({self.valor}, h={self.altura})"

class ArbolAVL(ArbolBinario[T], Generic[T]):
    """Implementación de árbol AVL que hereda de ArbolBinario."""

    def __init__(self) -> None:
        super().__init__()
        self.raiz: Optional[NodoAVL[T]] = None

    def insertar(self, valor: T) -> None:
        """Inserta un valor en el árbol AVL manteniendo el balance."""
        self.raiz, inserted = self._insertar_avl(self.raiz, valor)
        if inserted:
            self._size += 1

    def _insertar_avl(self, nodo: Optional[NodoAVL[T]], valor: T) -> Tuple[Optional[NodoAVL[T]], bool]:
        if nodo is None:
            return NodoAVL(valor), True

        inserted = False
        if valor == nodo.valor:
            return nodo, False
        elif valor < nodo.valor:
            hijo, inserted = self._insertar_avl(nodo.izquierdo, valor)
            nodo.izquierdo = hijo
        else:
            hijo, inserted = self._insertar_avl(nodo.derecho, valor)
            nodo.derecho = hijo

        if inserted:
            nodo.actualizar_altura()
            return self._balancear(nodo), inserted
        return nodo, False

    def eliminar(self, valor: T) -> bool:
        """Elimina un valor del árbol AVL manteniendo el balance."""
        self.raiz, eliminado = self._eliminar_avl(self.raiz, valor)
        if eliminado:
            self._size -= 1
        return eliminado

    def _eliminar_avl(self, nodo: Optional[NodoAVL[T]], valor: T) -> Tuple[Optional[NodoAVL[T]], bool]:
        if nodo is None:
            return None, False

        eliminado = False
        if valor < nodo.valor:
            hijo, eliminado = self._eliminar_avl(nodo.izquierdo, valor)
            nodo.izquierdo = hijo
        elif valor > nodo.valor:
            hijo, eliminado = self._eliminar_avl(nodo.derecho, valor)
            nodo.derecho = hijo
        else:
            eliminado = True
            if nodo.izquierdo is None and nodo.derecho is None:
                return None, True
            if nodo.izquierdo is None:
                return nodo.derecho, True
            if nodo.derecho is None:
                return nodo.izquierdo, True
            
            # Nodo con dos hijos
            sucesor = self._encontrar_minimo(nodo.derecho)
            nodo.valor = sucesor.valor
            hijo, _ = self._eliminar_avl(nodo.derecho, sucesor.valor)
            nodo.derecho = hijo

        if nodo is None:
            return None, eliminado

        nodo.actualizar_altura()
        return self._balancear(nodo), eliminado

    def _encontrar_minimo(self, nodo: NodoAVL[T]) -> NodoAVL[T]:
        """Encuentra el nodo con el valor mínimo en el subárbol."""
        actual = nodo
        while actual.izquierdo is not None:
            actual = actual.izquierdo
        return actual

    def _balancear(self, nodo: NodoAVL[T]) -> NodoAVL[T]:
        """Balancea el árbol aplicando las rotaciones necesarias."""
        balance = nodo.factor_equilibrio()

        # Caso derecho derecho
        if balance > 1 and nodo.derecho and nodo.derecho.factor_equilibrio() >= 0:
            return self._rotar_izquierda(nodo)

        # Caso derecho izquierdo
        if balance > 1 and nodo.derecho and nodo.derecho.factor_equilibrio() < 0:
            nodo.derecho = self._rotar_derecha(nodo.derecho)
            return self._rotar_izquierda(nodo)

        # Caso izquierdo izquierdo
        if balance < -1 and nodo.izquierdo and nodo.izquierdo.factor_equilibrio() <= 0:
            return self._rotar_derecha(nodo)

        # Caso izquierdo derecho
        if balance < -1 and nodo.izquierdo and nodo.izquierdo.factor_equilibrio() > 0:
            nodo.izquierdo = self._rotar_izquierda(nodo.izquierdo)
            return self._rotar_derecha(nodo)

        return nodo

    def _rotar_izquierda(self, z: NodoAVL[T]) -> NodoAVL[T]:
        """Realiza una rotación izquierda."""
        y = z.derecho
        if y is None:
            return z
            
        t2 = y.izquierdo

        y.izquierdo = z
        z.derecho = t2

        z.actualizar_altura()
        y.actualizar_altura()
        return y

    def _rotar_derecha(self, z: NodoAVL[T]) -> NodoAVL[T]:
        """Realiza una rotación derecha."""
        y = z.izquierdo
        if y is None:
            return z
            
        t3 = y.derecho

        y.derecho = z
        z.izquierdo = t3

        z.actualizar_altura()
        y.actualizar_altura()
        return y

    def es_balanceado(self) -> bool:
        """Verifica si el árbol está balanceado."""
        return self._es_balanceado_rec(self.raiz)

    def _es_balanceado_rec(self, nodo: Optional[NodoAVL[T]]) -> bool:
        if nodo is None:
            return True
            
        balance = nodo.factor_equilibrio()
        if abs(balance) > 1:
            return False
            
        return (self._es_balanceado_rec(nodo.izquierdo) and 
                self._es_balanceado_rec(nodo.derecho))

    # Sobrescribir métodos que necesitan compatibilidad con NodoAVL
    
    def insertar_nodo_recursivo(self, x: T) -> None:
        """Sobrescribe el método de inserción para usar NodoAVL."""
        self.raiz, inserted = self._insertar_avl(self.raiz, x)
        if inserted:
            self._size += 1

    def _insertar_rec(self, nodo: Optional[ClaseNodo[T]], valor: T) -> Tuple[ClaseNodo[T], bool]:
        """Adaptación para compatibilidad con la clase base."""
        if nodo is None:
            return NodoAVL(valor), True

        # Convertir nodo base a NodoAVL si es necesario
        if not isinstance(nodo, NodoAVL):
            avl_nodo = NodoAVL(nodo.valor)
            avl_nodo.izquierdo = nodo.izquierdo
            avl_nodo.derecho = nodo.derecho
            avl_nodo.actualizar_altura()
            nodo = avl_nodo

        v = nodo.valor
        if valor == v:
            return nodo, False

        if valor < v:
            hijo, inserted = self._insertar_rec(nodo.izquierdo, valor)
            nodo.izquierdo = hijo
            if inserted:
                nodo.actualizar_altura()
                nodo = self._balancear(nodo)
            return nodo, inserted
        else:
            hijo, inserted = self._insertar_rec(nodo.derecho, valor)
            nodo.derecho = hijo
            if inserted:
                nodo.actualizar_altura()
                nodo = self._balancear(nodo)
            return nodo, inserted

    def buscar_x_recursivo(self, x: T) -> bool:
        """Método de búsqueda compatible con la clase base."""
        return super().buscar_x_recursivo(x)

    # Métodos de visualización mejorados
    def ObtenerEstructuraVisual(self) -> str:
        if self.es_vacio():
            return "Árbol AVL vacío"
        return self._estructura_avl_visual(self.raiz, "", True).rstrip()

    def obtener_estructura_visual(self) -> str:
        return self.ObtenerEstructuraVisual()

    def _estructura_avl_visual(self, nodo: Optional[NodoAVL[T]], prefijo: str, esUltimo: bool) -> str:
        if nodo is None:
            return ""

        conector = "└──" if esUltimo else "┌──"
        resultado = ""

        prefijo_der = prefijo + ("│   " if esUltimo else "    ")
        prefijo_izq = prefijo + ("    " if esUltimo else "│   ")

        if nodo.derecho is not None:
            resultado += self._estructura_avl_visual(nodo.derecho, prefijo_der, False)

        if prefijo:
            resultado += f"{prefijo}{conector}{nodo.valor} (h={nodo.altura}, fe={nodo.factor_equilibrio()})\n"
        else:
            resultado += f"{nodo.valor} (h={nodo.altura}, fe={nodo.factor_equilibrio()})\n"

        if nodo.izquierdo is not None:
            resultado += self._estructura_avl_visual(nodo.izquierdo, prefijo_izq, True)

        return resultado

    def dibujar_arbol(self) -> None:
        """Dibuja el árbol AVL con información de altura y factor de equilibrio."""
        print(self.ObtenerEstructuraVisual())

    # Método adicional para verificar propiedades AVL
    def verificar_propiedades_avl(self) -> bool:
        """Verifica que el árbol cumple con todas las propiedades AVL."""
        return (self._verificar_orden(self.raiz) and 
                self.es_balanceado())

    def _verificar_orden(self, nodo: Optional[NodoAVL[T]], min_val: Optional[T] = None, max_val: Optional[T] = None) -> bool:
        """Verifica que el árbol mantiene la propiedad de orden BST."""
        if nodo is None:
            return True
            
        if min_val is not None and nodo.valor <= min_val:
            return False
        if max_val is not None and nodo.valor >= max_val:
            return False
            
        return (self._verificar_orden(nodo.izquierdo, min_val, nodo.valor) and
                self._verificar_orden(nodo.derecho, nodo.valor, max_val))
