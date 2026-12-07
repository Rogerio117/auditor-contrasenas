import re

# Filas del teclado QWERTY (los dígitos ya los cubre la detección de secuencias)
FILAS_TECLADO = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]


def _buscar_secuencias(texto: str, minimo: int = 4) -> list[str]:
    """Rachas de caracteres consecutivos: abcd, 1234 (ascendente) o dcba, 4321 (descendente)."""
    encontrados = []
    for paso, nombre in ((1, "secuencia ascendente"), (-1, "secuencia descendente")):
        inicio = 0
        for i in range(1, len(texto) + 1):
            continua = (
                i < len(texto)
                and texto[i].isalnum()
                and texto[i - 1].isalnum()
                and ord(texto[i]) - ord(texto[i - 1]) == paso
            )
            if not continua:                      # la racha terminó en i
                if i - inicio >= minimo:
                    encontrados.append(f"{nombre}: {texto[inicio:i]}")
                inicio = i
    return encontrados


def _buscar_repeticiones(texto: str) -> list[str]:
    """Un carácter repetido (aaa) o un bloque repetido (abcabc)."""
    encontrados = []
    for m in re.finditer(r"(.)\1{2,}", texto):
        encontrados.append(f"carácter repetido: {m.group(0)}")
    for m in re.finditer(r"(.{2,4})\1+", texto):
        if len(set(m.group(1))) > 1:              # evita duplicar el caso "aaaa"
            encontrados.append(f"bloque repetido: {m.group(0)}")
    return encontrados


def _buscar_teclado(texto: str, minimo: int = 4) -> list[str]:
    """Letras contiguas en el teclado (qwerty, asdf), en ambos sentidos."""
    encontrados = []
    secuencias = []
    for fila in FILAS_TECLADO:
        secuencias += [fila, fila[::-1]]
    for secuencia in secuencias:
        i = 0
        while i < len(texto):
            j = i
            while j < len(texto) and texto[i:j + 1] in secuencia:
                j += 1                            # extiende mientras siga siendo parte de la fila
            if j - i >= minimo:
                encontrados.append(f"patrón de teclado: {texto[i:j]}")
                i = j
            else:
                i += 1
    return encontrados


def detectar_patrones(password: str) -> list[str]:
    texto = password.lower()
    return _buscar_secuencias(texto) + _buscar_repeticiones(texto) + _buscar_teclado(texto)