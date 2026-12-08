import sqlite3

import pytest

from app.core import basedatos
from app.core.auditor import auditar


@pytest.fixture(autouse=True)
def base_temporal(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "prueba.db"))


def test_estadisticas_vacias():
    assert basedatos.estadisticas()["total_auditadas"] == 0


def test_registra_y_cuenta():
    basedatos.registrar([auditar("password"), auditar("Tr0ub4dor&3")])
    est = basedatos.estadisticas()
    assert est["total_auditadas"] == 2
    assert est["en_lista_filtrada"] == 1
    assert est["por_nivel"] == {"muy débil": 1, "fuerte": 1}


def test_nunca_guarda_la_contrasena(tmp_path):
    basedatos.registrar([auditar("MiClaveSecreta123!")])
    conexion = sqlite3.connect(tmp_path / "prueba.db")
    volcado = str(conexion.execute("SELECT * FROM auditorias").fetchall())
    assert "MiClaveSecreta" not in volcado


def test_inyeccion_sql_no_afecta():
    basedatos.registrar([auditar("x'); DROP TABLE auditorias;--")])
    assert basedatos.estadisticas()["total_auditadas"] == 1


def test_endpoint_estadisticas():
    from fastapi.testclient import TestClient
    from app.core import dependencias
    from app.main import app
    dependencias.limite_general.registro.clear()
    c = TestClient(app)
    c.post("/api/auditar", json={"passwords": ["abc", "password"]})
    r = c.get("/api/estadisticas")
    assert r.status_code == 200 and r.json()["total_auditadas"] == 2


def test_siembra_solo_si_esta_vacia():
    primera = basedatos.sembrar_si_vacia()
    assert primera == len(basedatos.cargar_ejemplos())
    assert basedatos.sembrar_si_vacia() == 0          # la segunda vez no duplica
    est = basedatos.estadisticas()
    assert est["total_auditadas"] == primera
    assert est["de_ejemplo"] == primera


def test_no_siembra_si_ya_hay_datos_reales():
    basedatos.registrar([auditar("abc")])
    assert basedatos.sembrar_si_vacia() == 0
    assert basedatos.estadisticas()["de_ejemplo"] == 0


def test_arranque_de_la_app_siembra():
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app):                              # entrar al "with" ejecuta el arranque
        pass
    assert basedatos.estadisticas()["de_ejemplo"] == len(basedatos.cargar_ejemplos())


def test_el_txt_de_ejemplos_tiene_30_lineas():
    assert len(basedatos.cargar_ejemplos()) == 30
