from pathlib import Path

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.dependencias import controlar_limite_login
from app.core.seguridad import verificar_credenciales

router = APIRouter(tags=["usuarios"])
templates = Jinja2Templates(directory=Path(__file__).resolve().parents[1] / "templates")


@router.get("/login", response_class=HTMLResponse)
def pagina_login(request: Request):
    if request.session.get("usuario"):
        return RedirectResponse("/", status_code=303)           # ya tiene sesión
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/login", response_class=HTMLResponse, dependencies=[Depends(controlar_limite_login)])
def iniciar_sesion(
    request: Request,
    usuario: str = Form(..., max_length=64),
    password: str = Form(..., max_length=128),
):
    if verificar_credenciales(usuario, password):
        request.session.clear()
        request.session["usuario"] = usuario
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(
        request, "login.html", {"error": "Usuario o contraseña incorrectos."}, status_code=401
    )


@router.post("/logout")
def cerrar_sesion(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)
