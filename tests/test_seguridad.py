import bcrypt
import pytest
from fastapi.testclient import TestClient

from app.core import dependencias
from app.core.limitador import LimitadorPeticiones
from app.core.seguridad import verificar_credenciales


@pytest.fixture
def cliente(monkeypatch):
    monkeypatch.setenv("ADMIN_USER", "admin")
    monkeypatch.setenv(
        "ADMIN_HASH", bcrypt.hashpw(b"clave-de-prueba", bcrypt.gensalt(rounds=4)).decode()
    )
    dependencias.limite_general.registro.clear()      # cada prueba empieza con los contadores en cero
    dependencias.limite_login.registro.clear()
    from app.main import app
    return TestClient(app)


def iniciar_sesion(cliente, password="clave-de-prueba"):
    return cliente.post(
        "/login", data={"usuario": "admin", "password": password}, follow_redirects=False
    )


def test_limitador_bloquea_al_pasar_el_maximo():
    limitador = LimitadorPeticiones(maximo=3, segundos=60)
    assert [limitador.permitir("1.1.1.1") for _ in range(4)] == [True, True, True, False]
    assert limitador.permitir("2.2.2.2")              # otra IP no se ve afectada


def test_credenciales(monkeypatch):
    monkeypatch.setenv("ADMIN_USER", "admin")
    monkeypatch.setenv("ADMIN_HASH", bcrypt.hashpw(b"secreta", bcrypt.gensalt(rounds=4)).decode())
    assert verificar_credenciales("admin", "secreta")
    assert not verificar_credenciales("admin", "otra")
    assert not verificar_credenciales("root", "secreta")


def test_sin_hash_configurado_nadie_entra(monkeypatch):
    monkeypatch.delenv("ADMIN_HASH", raising=False)
    assert not verificar_credenciales("admin", "lo-que-sea")


def test_lote_exige_sesion(cliente):
    r = cliente.post("/api/auditar-lote", json={"passwords": ["password"]})
    assert r.status_code == 401


def test_login_incorrecto(cliente):
    r = iniciar_sesion(cliente, "mala")
    assert r.status_code == 401


def test_login_correcto_y_lote_en_paralelo(cliente):
    assert iniciar_sesion(cliente).status_code == 303
    r = cliente.post("/api/auditar-lote", json={"passwords": ["password", "Tr0ub4dor&3", "abcd1234Xyz!"]})
    assert r.status_code == 200
    resultados = r.json()["resultados"]
    assert [x["nivel"] for x in resultados] == ["muy débil", "fuerte", "media"]
    assert all("hash" not in x for x in resultados)


def test_fuerza_bruta_al_login_se_bloquea(cliente):
    codigos = [iniciar_sesion(cliente, "mala").status_code for _ in range(7)]
    assert codigos == [401] * 5 + [429] * 2


def test_entradas_enormes_se_rechazan(cliente):
    assert cliente.post("/api/auditar", json={"passwords": ["a"] * 6}).status_code == 422
    assert cliente.post("/api/auditar", json={"passwords": ["a" * 129]}).status_code == 422
    assert cliente.post("/api/auditar", json={"passwords": []}).status_code == 422


def test_limite_general_de_la_api(cliente):
    codigos = [cliente.post("/api/auditar", json={"passwords": ["abc"]}).status_code for _ in range(32)]
    assert codigos[:30] == [200] * 30
    assert codigos[30:] == [429, 429]


def test_cabeceras_de_seguridad(cliente):
    r = cliente.get("/login")
    assert r.status_code == 200
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"


def test_cookie_de_sesion_no_es_accesible_desde_js(cliente):
    r = iniciar_sesion(cliente)
    assert "httponly" in r.headers["set-cookie"].lower()
    assert "samesite=lax" in r.headers["set-cookie"].lower()


def test_index_sin_sesion_manda_al_login(cliente):
    r = cliente.get("/", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/login"


def test_index_con_sesion_se_muestra(cliente):
    iniciar_sesion(cliente)
    r = cliente.get("/")
    assert r.status_code == 200 and "Salir" in r.text and "admin" in r.text


def test_login_con_sesion_manda_al_index(cliente):
    iniciar_sesion(cliente)
    r = cliente.get("/login", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/"


def test_lote_respeta_el_maximo_configurado(cliente, monkeypatch):
    monkeypatch.setenv("LOTE_MAX", "3")
    monkeypatch.setenv("PROCESOS", "1")
    assert iniciar_sesion(cliente).status_code == 303
    r = cliente.post("/api/auditar-lote", json={"passwords": ["a", "b", "c", "d"]})
    assert r.status_code == 422
    r = cliente.post("/api/auditar-lote", json={"passwords": ["a", "b", "c"]})
    assert r.status_code == 200 and len(r.json()["resultados"]) == 3
