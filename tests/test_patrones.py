from app.core.patrones import detectar_patrones


def test_secuencia_ascendente():
    assert any("ascendente" in p for p in detectar_patrones("abcd1234"))


def test_secuencia_descendente():
    assert any("descendente" in p for p in detectar_patrones("4321"))


def test_caracter_repetido():
    assert any("carácter repetido" in p for p in detectar_patrones("xaaay"))


def test_bloque_repetido():
    assert any("bloque" in p for p in detectar_patrones("abcabc"))


def test_teclado():
    assert any("teclado" in p for p in detectar_patrones("Qwerty99"))


def test_sin_patrones():
    assert detectar_patrones("Tr0ub4dor&3") == []
    assert detectar_patrones("") == []