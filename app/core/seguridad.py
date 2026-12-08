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


def verificar_acceso(usuario: str, password: str) -> bool:
    """Primero busca en la tabla de usuarios; si no está, prueba con el admin de las variables de entorno."""
    from app.core import usuarios_db

    if usuarios_db.verificar_usuario(usuario, password):
        return True
    return verificar_credenciales(usuario, password)
