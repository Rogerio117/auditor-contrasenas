from app.core.auditor import auditar


def test_contrasena_filtrada():
    r = auditar("password")
    assert r["en_lista_filtrada"] is True
    assert r["nivel"] == "muy débil"


def test_contrasena_fuerte():
    r = auditar("Tr0ub4dor&3")
    assert r["en_lista_filtrada"] is False
    assert r["patrones"] == []
    assert r["nivel"] == "fuerte"


def test_patrones_bajan_el_nivel():
    r = auditar("abcd1234Xyz!")
    assert r["patrones"]
    assert r["nivel"] == "media"


def test_no_devuelve_la_contrasena():
    r = auditar("secreta123")
    assert "secreta123" not in str(r)