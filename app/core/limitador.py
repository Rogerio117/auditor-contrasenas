import time
from collections import defaultdict, deque


class LimitadorPeticiones:
    """Ventana deslizante: máximo `maximo` peticiones cada `segundos`, por IP."""

    def __init__(self, maximo: int, segundos: int):
        self.maximo = maximo
        self.segundos = segundos
        self.registro = defaultdict(deque)      # ip -> instantes de sus peticiones recientes

    def permitir(self, ip: str) -> bool:
        ahora = time.monotonic()
        cola = self.registro[ip]
        while cola and ahora - cola[0] > self.segundos:
            cola.popleft()                      # olvida las peticiones fuera de la ventana
        if len(cola) >= self.maximo:
            return False
        cola.append(ahora)
        return True
