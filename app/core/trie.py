class Nodo:
    __slots__ = ("hijos", "es_fin")   # ahorra memoria

    def __init__(self):
        self.hijos = {}               # letra -> Nodo
        self.es_fin = False           # ¿aquí termina una palabra guardada?


class Trie:
    def __init__(self):
        self.raiz = Nodo()
        self.total = 0

    def insertar(self, palabra: str) -> None:
        nodo = self.raiz
        for letra in palabra:
            nodo = nodo.hijos.setdefault(letra, Nodo())   # baja; crea el nodo si no existe
        if not nodo.es_fin:
            nodo.es_fin = True
            self.total += 1

    def _recorrer(self, texto: str):
        nodo = self.raiz
        for letra in texto:
            nodo = nodo.hijos.get(letra)
            if nodo is None:
                return None
        return nodo

    def buscar(self, palabra: str) -> bool:
        """True solo si la palabra completa fue insertada."""
        nodo = self._recorrer(palabra)
        return nodo is not None and nodo.es_fin

    def tiene_prefijo(self, prefijo: str) -> bool:
        return self._recorrer(prefijo) is not None

    def __len__(self) -> int:
        return self.total

    @classmethod
    def desde_archivo(cls, ruta) -> "Trie":
        trie = cls()
        with open(ruta, encoding="utf-8", errors="ignore") as archivo:
            for linea in archivo:
                palabra = linea.strip()
                if palabra:
                    trie.insertar(palabra)
        return trie