import os
import re
from contextlib import closing

import bcrypt

from app.core.auditor import auditar
from app.core.basedatos import _conectar, _marca, _url_postgres

PATRON_USUARIO = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
NIVELES_RECHAZADOS = {"muy débil", "débil"}
# Hash falso para tardar lo mismo cuando el usuario no existe
HASH_FALSO = bcrypt.hashpw(b"relleno", bcrypt.gensalt(rounds=12))

TABLA_SQLITE = """CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario TEXT NOT NULL UNIQUE,
    hash TEXT NOT NULL,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)"""

TABLA_POSTGRES = """CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    usuario TEXT NOT NULL UNIQUE,
    hash TEXT NOT NULL,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
)"""


def _conexion():
    conexion = _conectar()
    cursor = conexion.cursor()
    cursor.execute(TABLA_POSTGRES if _url_postgres() else TABLA_SQLITE)
    conexion.commit()
    return conexion


def validar(usuario: str, password: str) -> None:
    """Lanza ValueError con un mensaje claro si algo no cumple."""
    if not PATRON_USUARIO.match(usuario):
        raise ValueError("El usuario debe tener de 3 a 32 caracteres: letras, números, punto, guion o guion bajo.")
    if usuario.lower() == os.environ.get("ADMIN_USER", "admin").lower():
        raise ValueError("Ese nombre de usuario no está disponible.")
    if len(password) < 8 or len(password) > 128:
        raise ValueError("La contraseña debe tener entre 8 y 128 caracteres.")
    nivel = auditar(password)["nivel"]
    if nivel in NIVELES_RECHAZADOS:
        raise ValueError(f"Contraseña demasiado débil (nivel: {nivel}). Usa una más larga o menos predecible.")


def crear_usuario(usuario: str, password: str) -> bool:
    """True si se creó; False si el usuario ya existía. ValueError si no cumple las reglas."""
    validar(usuario, password)
    hash_ = bcrypt.hashpw(password.encode()[:72], bcrypt.gensalt(rounds=12)).decode()
    m = _marca()
    with closing(_conexion()) as conexion, conexion:
        cursor = conexion.cursor()
        cursor.execute(
            f"INSERT INTO usuarios (usuario, hash) VALUES ({m}, {m}) ON CONFLICT (usuario) DO NOTHING",
            (usuario, hash_),
        )
        return cursor.rowcount == 1


def verificar_usuario(usuario: str, password: str) -> bool:
    m = _marca()
    with closing(_conexion()) as conexion:
        cursor = conexion.cursor()
        cursor.execute(f"SELECT hash FROM usuarios WHERE usuario = {m}", (usuario,))
        fila = cursor.fetchone()
    hash_guardado = fila[0].encode() if fila else HASH_FALSO
    coincide = bcrypt.checkpw(password.encode()[:72], hash_guardado)
    return bool(fila) and coincide
