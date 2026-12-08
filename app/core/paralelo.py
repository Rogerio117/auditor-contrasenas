from concurrent.futures import ProcessPoolExecutor

from app.core.auditor import auditar_con_hash, obtener_trie


def _iniciar_worker():
    obtener_trie()          # cada proceso carga el Trie una sola vez


def auditar_secuencial(passwords: list[str]) -> list[dict]:
    return [auditar_con_hash(p) for p in passwords]


def auditar_paralelo(passwords: list[str], procesos: int = 4) -> list[dict]:
    with ProcessPoolExecutor(max_workers=procesos, initializer=_iniciar_worker) as pool:
        return list(pool.map(auditar_con_hash, passwords, chunksize=8))
