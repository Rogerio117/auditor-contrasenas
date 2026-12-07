from app.core.trie import Trie


def armar():
    trie = Trie()
    for p in ["casa", "cama", "cosa"]:
        trie.insertar(p)
    return trie


def test_busqueda_exacta():
    trie = armar()
    assert trie.buscar("casa")
    assert not trie.buscar("cas")
    assert not trie.buscar("casas")


def test_prefijo():
    trie = armar()
    assert trie.tiene_prefijo("ca")
    assert not trie.tiene_prefijo("x")


def test_total_sin_duplicados():
    trie = armar()
    trie.insertar("casa")
    assert len(trie) == 3


def test_desde_archivo(tmp_path):
    archivo = tmp_path / "lista.txt"
    archivo.write_text("hola\n\nmundo\n", encoding="utf-8")
    trie = Trie.desde_archivo(archivo)
    assert len(trie) == 2 and trie.buscar("mundo")