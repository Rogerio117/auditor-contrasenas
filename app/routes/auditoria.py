from typing import Annotated

from fastapi import APIRouter
from pydantic import BaseModel, Field, StringConstraints

from app.core.auditor import auditar

router = APIRouter(prefix="/api", tags=["auditoría"])

Password = Annotated[str, StringConstraints(min_length=1, max_length=128)]


class SolicitudAuditoria(BaseModel):
    passwords: list[Password] = Field(min_length=1, max_length=1000)


@router.post("/auditar")
def auditar_lote(datos: SolicitudAuditoria):
    return {"resultados": [auditar(p) for p in datos.passwords]}
