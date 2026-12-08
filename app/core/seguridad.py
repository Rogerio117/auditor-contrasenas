import hmac
import os

import bcrypt


def verificar_credenciales(usuario: str, password: str) -> bool:
    """Compara usuario y contraseña contra el hash bcrypt guardado en una variable de entorno."""
    usuario_esperado = os.environ.get("ADMIN_USER", "admin")
    hash_guardado = os.environ.get("ADMIN_HASH", "")
    if not hash_guardado:
        return False
    usuario_ok = hmac.compare_digest(usuario.encode("utf-8"), usuario_esperado.encode("utf-8"))
    try:
        password_ok = bcrypt.checkpw(password.encode("utf-8")[:72], hash_guardado.encode("ascii"))
    except ValueError:
        password_ok = False
    return usuario_ok and password_ok
