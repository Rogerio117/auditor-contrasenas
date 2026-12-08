import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.core import basedatos
from app.routes import auditoria, usuarios

BASE = Path(__file__).resolve().parent


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    basedatos.sembrar_si_vacia()      # al arrancar: si la base está vacía, la llena con datos de ejemplo
    yield


app = FastAPI(title="Auditor de Contraseñas", lifespan=ciclo_de_vida)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get("SECRET_KEY", "solo-para-desarrollo-local"),
    same_site="lax",                                   # el navegador no envía la cookie en POST desde otros sitios (defensa CSRF)
    https_only=os.environ.get("COOKIE_SEGURA") == "1",  # en la nube: la cookie solo viaja por HTTPS
    max_age=3600,
)


@app.middleware("http")
async def cabeceras_de_seguridad(request: Request, call_next):
    respuesta = await call_next(request)
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["X-Frame-Options"] = "DENY"
    respuesta.headers["Referrer-Policy"] = "no-referrer"
    return respuesta


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")
app.include_router(auditoria.router)
app.include_router(usuarios.router)


@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    usuario = request.session.get("usuario")
    if not usuario:
        return RedirectResponse("/login", status_code=303)     # sin sesión: directo al login
    return templates.TemplateResponse(request, "index.html", {"usuario": usuario})
