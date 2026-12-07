import time
from app.core.trie import Trie

RUTA = "data/contrasenas_comunes.txt"


def cargar_lista(ruta):
    with open(ruta, encoding="utf-8", errors="ignore") as f:
        return [linea.strip() for linea in f if linea.strip()]


def medir(nombre, funcion, consultas):
    inicio = time.perf_counter()
    for c in consultas:
        funcion(c)
    ms = (time.perf_counter() - inicio) * 1000
    print(f"{nombre:<8} {ms:10.3f} ms")


if __name__ == "__main__":
    lista = cargar_lista(RUTA)
    conjunto = set(lista)
    trie = Trie.desde_archivo(RUTA)
    consultas = lista[::10] + [f"{p}_xyz" for p in lista[::10]]   # mitad existe, mitad no
    print(f"{len(lista)} palabras, {len(consultas)} consultas")
    medir("lista", lambda c: c in lista, consultas)
    medir("set", lambda c: c in conjunto, consultas)
    medir("trie", trie.buscar, consultas)