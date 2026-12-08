from pathlib import Path
import bcrypt


from app.core.entropia import (
    calcular_entropia, clasificar, formatear_tiempo, tiempo_crackeo_segundos,
)
from app.core.patrones import detectar_patrones
from app.core.trie import Trie

# parents[2] = raíz del proyecto (auditor.py -> core -> app -> raíz)
RUTA_LISTA = Path(__file__).resolve().parents[2] / "data" / "contrasenas_comunes.txt"

_trie = None


def obtener_trie() -> Trie:
    """Carga la lista una sola vez y la reutiliza."""
    global _trie
    if _trie is None:
        _trie = Trie.desde_archivo(RUTA_LISTA)
    return _trie


def auditar(password: str) -> dict:
    entropia = calcular_entropia(password)
    patrones = detectar_patrones(password)
    en_lista = obtener_trie().buscar(password.lower())

    nivel = clasificar(entropia)
    if en_lista:
        nivel = "muy débil"                                   # filtrada: manda la lista
    elif patrones and nivel in ("fuerte", "muy fuerte"):
        nivel = "media"                                       # los patrones bajan el nivel

    # Nunca se devuelve la contraseña, solo su longitud.
    return {
        "longitud": len(password),
        "entropia_bits": round(entropia, 1),
        "tiempo_crackeo": formatear_tiempo(tiempo_crackeo_segundos(entropia)),
        "en_lista_filtrada": en_lista,
        "patrones": patrones,
        "nivel": nivel,
    }

def hash_seguro(password: str, rondas: int = 10) -> str:
    """Hash bcrypt con salt. bcrypt solo admite 72 bytes, por eso se recorta."""
    datos = password.encode("utf-8")[:72]
    return bcrypt.hashpw(datos, bcrypt.gensalt(rounds=rondas)).decode("ascii")


def auditar_con_hash(password: str) -> dict:
    resultado = auditar(password)
    resultado["hash"] = hash_seguro(password)
    return resultado
