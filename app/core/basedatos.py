import os
import sqlite3
from contextlib import closing
from pathlib import Path

RUTA_POR_DEFECTO = Path(__file__).resolve().parents[2] / "data" / "auditor.db"
RUTA_EJEMPLOS = Path(__file__).resolve().parents[2] / "data" / "ejemplos_iniciales.txt"

TABLA_SQLITE = """CREATE TABLE IF NOT EXISTS auditorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    longitud INTEGER NOT NULL,
    entropia_bits REAL NOT NULL,
    nivel TEXT NOT NULL,
    en_lista INTEGER NOT NULL,
    num_patrones INTEGER NOT NULL,
    origen TEXT NOT NULL DEFAULT 'real'
)"""

TABLA_POSTGRES = """CREATE TABLE IF NOT EXISTS auditorias (
    id SERIAL PRIMARY KEY,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    longitud INTEGER NOT NULL,
    entropia_bits DOUBLE PRECISION NOT NULL,
    nivel TEXT NOT NULL,
    en_lista INTEGER NOT NULL,
    num_patrones INTEGER NOT NULL,
    origen TEXT NOT NULL DEFAULT 'real'
)"""


def _url_postgres() -> str | None:
    """Si DATABASE_URL existe se usa PostgreSQL; si no, SQLite."""
    return os.environ.get("DATABASE_URL") or None


def _marca() -> str:
    """Marcador de parámetro: %s en PostgreSQL, ? en SQLite."""
    return "%s" if _url_postgres() else "?"


def _ruta() -> str:
    return os.environ.get("DB_PATH", str(RUTA_POR_DEFECTO))


def _conectar():
    url = _url_postgres()
    if url:
        import psycopg

        conexion = psycopg.connect(url, connect_timeout=10)
        tabla = TABLA_POSTGRES
    else:
        conexion = sqlite3.connect(_ruta())
        tabla = TABLA_SQLITE
    cursor = conexion.cursor()
    cursor.execute(tabla)
    conexion.commit()
    return conexion


def registrar(resultados: list[dict], origen: str = "real") -> None:
    """Guarda solo estadísticas. Nunca la contraseña ni su hash."""
    filas = [
        (r["longitud"], r["entropia_bits"], r["nivel"], int(r["en_lista_filtrada"]), len(r["patrones"]), origen)
        for r in resultados
    ]
    marcas = ", ".join([_marca()] * 6)
    sql = (
        "INSERT INTO auditorias (longitud, entropia_bits, nivel, en_lista, num_patrones, origen) "
        f"VALUES ({marcas})"
    )
    with closing(_conectar()) as conexion, conexion:
        cursor = conexion.cursor()
        cursor.executemany(sql, filas)


def estadisticas() -> dict:
    with closing(_conectar()) as conexion:
        cursor = conexion.cursor()
        cursor.execute("SELECT COUNT(*), AVG(entropia_bits), COALESCE(SUM(en_lista), 0) FROM auditorias")
        total, promedio, en_lista = cursor.fetchone()
        cursor.execute("SELECT COUNT(*) FROM auditorias WHERE origen = 'demo'")
        de_ejemplo = cursor.fetchone()[0]
        cursor.execute("SELECT nivel, COUNT(*) FROM auditorias GROUP BY nivel")
        por_nivel = {nivel: int(n) for nivel, n in cursor.fetchall()}
    return {
        "total_auditadas": int(total),
        "entropia_promedio": round(float(promedio), 1) if promedio is not None else 0,
        "en_lista_filtrada": int(en_lista),
        "por_nivel": por_nivel,
        "de_ejemplo": int(de_ejemplo),
    }


def cargar_ejemplos() -> list[str]:
    """Lee las contraseñas de ejemplo del .txt (una por línea, sin líneas vacías)."""
    if not RUTA_EJEMPLOS.exists():
        return []
    lineas = RUTA_EJEMPLOS.read_text(encoding="utf-8").splitlines()
    return [linea.strip() for linea in lineas if linea.strip()]


def sembrar_si_vacia() -> int:
    """Si la tabla está vacía, la llena con auditorías de ejemplo (origen 'demo').
    Sirve para que la app tenga datos aunque el disco de la nube se haya borrado."""
    from app.core.auditor import auditar

    with closing(_conectar()) as conexion:
        cursor = conexion.cursor()
        cursor.execute("SELECT COUNT(*) FROM auditorias")
        total = cursor.fetchone()[0]
    if total > 0:
        return 0
    ejemplos = cargar_ejemplos()
    if ejemplos:
        registrar([auditar(p) for p in ejemplos], origen="demo")
    return len(ejemplos)
