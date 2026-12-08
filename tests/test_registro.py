import pytest
from fastapi.testclient import TestClient

from app.core import dependencias
from app.core.limitador import LimitadorPeticiones
from app.main import app

CLAVE_BUENA = "Zorro-Violeta-Nube-Cobre-2026!"


@pytest.fixture(autouse=True)
def limite_limpio(monkeypatch):
    monkeypatch.setattr(dependencias, "limite_login", LimitadorPeticiones(5, 60))


@pytest.fixture
def cliente():
    with TestClient(app) as c:
        yield c


def registrar(cliente, usuario="ana_01", password=CLAVE_BUENA, confirmar=None):
    return cliente.post(
        "/registro",
        data={"usuario": usuario, "password": password, "confirmar": confirmar or password},
        follow_redirects=False,
    )


def test_pagina_registro_carga(cliente):
    r = cliente.get("/registro")
    assert r.status_code == 200
    assert "Crear cuenta" in r.text


def test_registro_correcto_abre_sesion(cliente):
    r = registrar(cliente)
    assert r.status_code == 303
    assert cliente.get("/").status_code == 200


def test_contrasena_debil_rechazada(cliente):
    r = registrar(cliente, password="12345678")
    assert r.status_code == 400
    assert "débil" in r.text


def test_usuario_duplicado(cliente):
    assert registrar(cliente).status_code == 303
    cliente.post("/logout", follow_redirects=False)
    assert registrar(cliente).status_code == 409


def test_contrasenas_no_coinciden(cliente):
    r = registrar(cliente, confirmar="otra-distinta-1234")
    assert r.status_code == 400
    assert "no coinciden" in r.text


def test_login_con_usuario_registrado(cliente):
    registrar(cliente)
    cliente.post("/logout", follow_redirects=False)
    r = cliente.post("/login", data={"usuario": "ana_01", "password": CLAVE_BUENA}, follow_redirects=False)
    assert r.status_code == 303
