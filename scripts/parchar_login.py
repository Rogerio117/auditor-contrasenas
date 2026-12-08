from pathlib import Path


def cambiar(ruta, viejo, nuevo, ya_aplicado=None):
    p = Path(ruta)
    s = p.read_text(encoding="utf-8")
    if ya_aplicado and ya_aplicado in s:
        print("ya estaba aplicado en", ruta)
        return
    if viejo not in s:
        raise SystemExit(f"No encontré este texto en {ruta}:\n{viejo}")
    p.write_text(s.replace(viejo, nuevo), encoding="utf-8")


# 1) sin emoji en el encabezado del index

# 2) el index exige sesión
cambiar(
    "app/main.py",
    '''def inicio(request: Request):
    return templates.TemplateResponse(
        request, "index.html", {"usuario": request.session.get("usuario")}
    )
''',
    '''def inicio(request: Request):
    usuario = request.session.get("usuario")
    if not usuario:
        return RedirectResponse("/login", status_code=303)     # sin sesión: directo al login
    return templates.TemplateResponse(request, "index.html", {"usuario": usuario})
''',
)
cambiar(
    "app/main.py",
    "from fastapi.responses import HTMLResponse\n",
    "from fastapi.responses import HTMLResponse, RedirectResponse\n",
)

# 3) si ya hay sesión, /login manda al index
cambiar(
    "app/routes/usuarios.py",
    '''def pagina_login(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": None})
''',
    '''def pagina_login(request: Request):
    if request.session.get("usuario"):
        return RedirectResponse("/", status_code=303)           # ya tiene sesión
    return templates.TemplateResponse(request, "login.html", {"error": None})
''',
)

# 4) JavaScript: un 401 (sesión vencida) manda al login
cambiar(
    "app/static/app.js",
    '  if (resp.status === 401) {\n    throw new Error("Inicia sesión para auditar lotes.");\n  }',
    '  if (resp.status === 401) {\n    window.location.href = "/login";      // sesión vencida o inexistente: al login\n    throw new Error("Inicia sesión para auditar lotes.");\n  }',
    ya_aplicado="window.location.href",
)

# 5) CSS de la pantalla de login
css = Path("app/static/estilo.css")
if ".login-fondo" not in css.read_text(encoding="utf-8"):
    with css.open("a", encoding="utf-8") as f:
        f.write('''
/* Pantalla de login centrada */
.login-fondo {
  min-height: 100vh; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, var(--azul) 0%, var(--azul-medio) 100%);
}
.login-caja { width: 100%; max-width: 420px; padding: 1.5rem; }
.login-marca { color: #fff; font-size: 1.7rem; font-weight: 700; text-align: center; letter-spacing: .3px; }
.login-marca span { color: var(--dorado); }
.login-caja .lema { display: block; text-align: center; margin-bottom: 1.5rem; color: var(--dorado-claro); font-style: italic; }
.login-caja .tarjeta { border-top: 4px solid var(--dorado); }
''')

# 6) pruebas: el index ya no es público
cambiar(
    "tests/test_seguridad.py",
    '''def test_cabeceras_de_seguridad(cliente):
    r = cliente.get("/")
    assert r.status_code == 200''',
    '''def test_cabeceras_de_seguridad(cliente):
    r = cliente.get("/login")
    assert r.status_code == 200''',
)
t = Path("tests/test_seguridad.py")
if "test_index_sin_sesion_manda_al_login" not in t.read_text(encoding="utf-8"):
    with t.open("a", encoding="utf-8") as f:
        f.write('''

def test_index_sin_sesion_manda_al_login(cliente):
    r = cliente.get("/", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/login"


def test_index_con_sesion_se_muestra(cliente):
    iniciar_sesion(cliente)
    r = cliente.get("/")
    assert r.status_code == 200 and "Salir" in r.text and "admin" in r.text


def test_login_con_sesion_manda_al_index(cliente):
    iniciar_sesion(cliente)
    r = cliente.get("/login", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/"
''')
print("login y redirección instalados")
