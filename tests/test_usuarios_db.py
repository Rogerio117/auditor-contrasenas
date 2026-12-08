import pytest

from app.core import usuarios_db

CLAVE_BUENA = "Zorro-Violeta-Nube-Cobre-2026!"


def test_crear_y_verificar():
    assert usuarios_db.crear_usuario("ana_01", CLAVE_BUENA) is True
    assert usuarios_db.verificar_usuario("ana_01", CLAVE_BUENA) is True
    assert usuarios_db.verificar_usuario("ana_01", "otra-clave-cualquiera") is False


def test_usuario_inexistente_no_entra():
    assert usuarios_db.verificar_usuario("nadie", CLAVE_BUENA) is False


def test_duplicado_devuelve_false():
    assert usuarios_db.crear_usuario("luis", CLAVE_BUENA) is True
    assert usuarios_db.crear_usuario("luis", CLAVE_BUENA) is False


def test_usuario_invalido():
    with pytest.raises(ValueError):
        usuarios_db.crear_usuario("a b", CLAVE_BUENA)


def test_no_se_puede_registrar_admin():
    with pytest.raises(ValueError):
        usuarios_db.crear_usuario("admin", CLAVE_BUENA)


def test_contrasena_debil_rechazada():
    with pytest.raises(ValueError):
        usuarios_db.crear_usuario("pedro", "12345678")


def test_no_se_guarda_la_contrasena():
    usuarios_db.crear_usuario("marta", CLAVE_BUENA)
    with usuarios_db._conexion() as conexion:
        cursor = conexion.cursor()
        cursor.execute("SELECT hash FROM usuarios WHERE usuario = ?", ("marta",))
        guardado = cursor.fetchone()[0]
    assert CLAVE_BUENA not in guardado
    assert guardado.startswith("$2")
