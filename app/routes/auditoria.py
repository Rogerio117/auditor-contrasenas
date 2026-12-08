import os
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StringConstraints

from app.core import basedatos
from app.core.auditor import auditar
from app.core.dependencias import controlar_limite_general, requiere_sesion
from app.core.paralelo import auditar_paralelo

router = APIRouter(prefix="/api", tags=["auditoría"])

Password = Annotated[str, StringConstraints(min_length=1, max_length=128)]


def _entero(nombre: str, defecto: int) -> int:
    try:
        return max(1, int(os.environ.get(nombre, defecto)))
    except ValueError:
        return defecto


class SolicitudPocas(BaseModel):
    passwords: list[Password] = Field(min_length=1, max_length=5)


class SolicitudLote(BaseModel):
    passwords: list[Password] = Field(min_length=1, max_length=500)


@router.post("/auditar", dependencies=[Depends(controlar_limite_general)])
def auditar_pocas(datos: SolicitudPocas):
    resultados = [auditar(p) for p in datos.passwords]
    basedatos.registrar(resultados)
    return {"resultados": resultados}


@router.post(
    "/auditar-lote",
    dependencies=[Depends(controlar_limite_general), Depends(requiere_sesion)],
)
def auditar_lote(datos: SolicitudLote):
    # En la nube gratuita (0.1 CPU) se configura PROCESOS=1 y LOTE_MAX=50; en una Mac con varios núcleos, los valores por defecto.
    lote_max = _entero("LOTE_MAX", 500)
    if len(datos.passwords) > lote_max:
        raise HTTPException(status_code=422, detail=f"En este servidor el lote máximo es de {lote_max} contraseñas.")
    procesos = _entero("PROCESOS", min(4, os.cpu_count() or 1))
    resultados = auditar_paralelo(datos.passwords, procesos=procesos)
    for r in resultados:
        r.pop("hash", None)          # el hash se calcula, pero nunca se devuelve
    basedatos.registrar(resultados)
    return {"resultados": resultados}


@router.get("/estadisticas", dependencies=[Depends(controlar_limite_general)])
def ver_estadisticas():
    return basedatos.estadisticas()
