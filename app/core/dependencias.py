from fastapi import HTTPException, Request

from app.core.limitador import LimitadorPeticiones

limite_general = LimitadorPeticiones(maximo=30, segundos=60)
limite_login = LimitadorPeticiones(maximo=5, segundos=60)


def _ip(request: Request) -> str:
    return request.client.host if request.client else "desconocida"


def controlar_limite_general(request: Request) -> None:
    if not limite_general.permitir(_ip(request)):
        raise HTTPException(status_code=429, detail="Demasiadas peticiones. Espera un minuto.")


def controlar_limite_login(request: Request) -> None:
    if not limite_login.permitir(_ip(request)):
        raise HTTPException(status_code=429, detail="Demasiados intentos de inicio de sesión. Espera un minuto.")


def requiere_sesion(request: Request) -> None:
    if not request.session.get("usuario"):
        raise HTTPException(status_code=401, detail="Inicia sesión para usar esta función.")
