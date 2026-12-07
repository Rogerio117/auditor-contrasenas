from fastapi import FastAPI

from app.routes import auditoria

app = FastAPI(title="Auditor de Contraseñas")
app.include_router(auditoria.router)


@app.get("/")
def inicio():
    return {"mensaje": "Hola, el ambiente funciona"}