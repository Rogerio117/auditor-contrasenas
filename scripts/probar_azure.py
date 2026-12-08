import getpass
from urllib.parse import quote

import psycopg

host = input("Servidor (algo.postgres.database.azure.com): ").strip()
usuario = input("Usuario administrador: ").strip()
base = input("Base de datos [auditor]: ").strip() or "auditor"
password = getpass.getpass("Contraseña (no se ve al escribir): ")

# quote() codifica caracteres como @ / : # para que no rompan la URL
url = (
    f"postgresql://{quote(usuario, safe='')}:{quote(password, safe='')}"
    f"@{host}:5432/{base}?sslmode=require"
)

with psycopg.connect(url, connect_timeout=10) as conexion:
    print(conexion.execute("SELECT version()").fetchone()[0])
print("\nConexión OK.")
print("Esta es tu DATABASE_URL (cópiala a Render; no la pegues en el chat):")
print(url)
