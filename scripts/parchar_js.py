from pathlib import Path

ruta = Path("app/static/app.js")
s = ruta.read_text(encoding="utf-8")

cambios = [
    (
        'async function auditar(passwords) {\n  const resp = await fetch("/api/auditar", {',
        'async function auditar(passwords, ruta = "/api/auditar") {\n  const resp = await fetch(ruta, {',
    ),
    (
        '  if (!resp.ok) {\n    throw new Error("El servidor respondió con el código " + resp.status);\n  }',
        '  if (resp.status === 401) {\n    throw new Error("Inicia sesión para auditar lotes.");\n  }\n'
        '  if (resp.status === 429) {\n    throw new Error("Demasiadas peticiones. Espera un minuto.");\n  }\n'
        '  if (!resp.ok) {\n    throw new Error("El servidor respondió con el código " + resp.status);\n  }',
    ),
    (
        'const resultados = await auditar(lineas);',
        'const resultados = await auditar(lineas, "/api/auditar-lote");',
    ),
]
for viejo, nuevo in cambios:
    if viejo not in s:
        raise SystemExit("No encontré este texto en app.js:\n" + viejo)
    s = s.replace(viejo, nuevo)
ruta.write_text(s, encoding="utf-8")
print("app.js actualizado")
