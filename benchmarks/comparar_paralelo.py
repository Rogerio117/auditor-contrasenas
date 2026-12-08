import csv
import os
import random
import string
import time

from app.core.paralelo import auditar_paralelo, auditar_secuencial


def generar(n: int) -> list[str]:
    alfabeto = string.ascii_letters + string.digits + string.punctuation
    random.seed(42)                                   # mismos datos en cada corrida
    return ["".join(random.choices(alfabeto, k=random.randint(8, 16))) for _ in range(n)]


def medir(funcion, *args) -> float:
    inicio = time.perf_counter()
    funcion(*args)
    return time.perf_counter() - inicio


if __name__ == "__main__":                            # obligatorio en macOS con multiprocessing
    nucleos = os.cpu_count()
    procesos_a_probar = sorted({p for p in (2, 4, nucleos) if p <= nucleos})
    filas = []
    print(f"Núcleos: {nucleos}")
    print(f"{'lote':>6} {'procesos':>9} {'tiempo (s)':>11} {'speedup':>8} {'eficiencia':>11}")
    for n in (50, 200, 500):
        passwords = generar(n)
        base = medir(auditar_secuencial, passwords)
        filas.append((n, 1, round(base, 2), 1.0, 1.0))
        print(f"{n:>6} {1:>9} {base:>11.2f} {1.0:>8.2f} {1.0:>11.2f}")
        for p in procesos_a_probar:
            t = medir(auditar_paralelo, passwords, p)
            speedup = base / t
            filas.append((n, p, round(t, 2), round(speedup, 2), round(speedup / p, 2)))
            print(f"{n:>6} {p:>9} {t:>11.2f} {speedup:>8.2f} {speedup / p:>11.2f}")

    with open("benchmarks/resultados.csv", "w", newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(["lote", "procesos", "tiempo_s", "speedup", "eficiencia"])
        escritor.writerows(filas)
