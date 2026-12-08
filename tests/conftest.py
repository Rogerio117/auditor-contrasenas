import pytest


@pytest.fixture(autouse=True)
def base_de_datos_aislada(tmp_path, monkeypatch):
    """Las pruebas nunca tocan la base de datos real."""
    monkeypatch.setenv("DB_PATH", str(tmp_path / "pruebas.db"))
