import os
import sqlite3
from contextlib import closing
from pathlib import Path

RUTA_POR_DEFECTO = Path(__file__).resolve().parents[2] / "data" / "auditor.db"
RUTA_EJEMPLOS = Path(__file__).resolve().parents[2] / "data" / "ejemplos_iniciales.txt"


def _ruta() -> str:
    return os.environ.get("DB_PATH", str(RUTA_POR_DEFECTO))


def _conectar() -> sqlite3.Connection:
    conexion = sqlite3.connect(_ruta())
    conexion.execute(
        """CREATE TABLE IF NOT EXISTS auditorias (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
               longitud INTEGER NOT NULL,
               entropia_bits REAL NOT NULL,
               nivel TEXT NOT NULL,
               en_lista INTEGER NOT NULL,
               num_patrones INTEGER NOT NULL,
               origen TEXT NOT NULL DEFAULT 'real'
           )"""
    )
    return conexion


def registrar(resultados: list[dict], origen: str = "real") -> None:
    """Guarda solo estadísticas. Nunca la contraseña ni su hash."""
    filas = [
        (r["longitud"], r["entropia_bits"], r["nivel"], int(r["en_lista_filtrada"]), len(r["patrones"]), origen)
        for r in resultados
    ]
    with closing(_conectar()) as conexion, conexion:
        conexion.executemany(
            "INSERT INTO auditorias (longitud, entropia_bits, nivel, en_lista, num_patrones, origen) VALUES (?, ?, ?, ?, ?, ?)",
            filas,
        )


def estadisticas() -> dict:
    with closing(_conectar()) as conexion:
        total, promedio, en_lista = conexion.execute(
            "SELECT COUNT(*), AVG(entropia_bits), COALESCE(SUM(en_lista), 0) FROM auditorias"
        ).fetchone()
        de_ejemplo = conexion.execute("SELECT COUNT(*) FROM auditorias WHERE origen = 'demo'").fetchone()[0]
        por_nivel = dict(
            conexion.execute("SELECT nivel, COUNT(*) FROM auditorias GROUP BY nivel").fetchall()
        )
    return {
        "total_auditadas": total,
        "entropia_promedio": round(promedio, 1) if promedio is not None else 0,
        "en_lista_filtrada": en_lista,
        "por_nivel": por_nivel,
        "de_ejemplo": de_ejemplo,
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
        total = conexion.execute("SELECT COUNT(*) FROM auditorias").fetchone()[0]
    if total > 0:
        return 0
    ejemplos = cargar_ejemplos()
    if ejemplos:
        registrar([auditar(p) for p in ejemplos], origen="demo")
    return len(ejemplos)
