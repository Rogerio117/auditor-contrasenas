import os
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, StringConstraints

from app.core.auditor import auditar
from app.core.dependencias import controlar_limite_general, requiere_sesion
from app.core.paralelo import auditar_paralelo

router = APIRouter(prefix="/api", tags=["auditoría"])

Password = Annotated[str, StringConstraints(min_length=1, max_length=128)]


class SolicitudPocas(BaseModel):
    passwords: list[Password] = Field(min_length=1, max_length=5)


class SolicitudLote(BaseModel):
    passwords: list[Password] = Field(min_length=1, max_length=500)


@router.post("/auditar", dependencies=[Depends(controlar_limite_general)])
def auditar_pocas(datos: SolicitudPocas):
    return {"resultados": [auditar(p) for p in datos.passwords]}


@router.post(
    "/auditar-lote",
    dependencies=[Depends(controlar_limite_general), Depends(requiere_sesion)],
)
def auditar_lote(datos: SolicitudLote):
    procesos = min(4, os.cpu_count() or 1)
    resultados = auditar_paralelo(datos.passwords, procesos=procesos)
    for r in resultados:
        r.pop("hash", None)          # el hash se calcula, pero nunca se devuelve
    return {"resultados": resultados}
