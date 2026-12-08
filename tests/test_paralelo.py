import bcrypt

from app.core.auditor import hash_seguro
from app.core.paralelo import auditar_paralelo, auditar_secuencial


def sin_hash(resultados):
    return [{k: v for k, v in r.items() if k != "hash"} for r in resultados]


def test_paralelo_da_lo_mismo_que_secuencial():
    pw = ["password", "Tr0ub4dor&3", "abcd1234Xyz!", "qwerty"]
    assert sin_hash(auditar_secuencial(pw)) == sin_hash(auditar_paralelo(pw, procesos=2))


def test_hash_verifica_la_contrasena():
    h = hash_seguro("secreta123")
    assert bcrypt.checkpw(b"secreta123", h.encode())
    assert not bcrypt.checkpw(b"otra", h.encode())
