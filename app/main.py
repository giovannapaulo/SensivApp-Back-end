
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    auth,
    sintomas,
    artigos,
    contatos,
    sons,
    meditacoes,
    lembretes,
    acompanhamentos,
    sessoes,
    perfil,
    dicas,
    sensibilidades
)

app = FastAPI(
    title="SensivApp API",
    description="API do aplicativo SensivApp",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(sintomas.router)
app.include_router(artigos.router)
app.include_router(contatos.router)
app.include_router(sons.router)
app.include_router(meditacoes.router)
app.include_router(lembretes.router)
app.include_router(acompanhamentos.router)
app.include_router(sessoes.router)
app.include_router(perfil.router)
app.include_router(dicas.router)
app.include_router(sensibilidades.router)


@app.get("/")
def inicio():
    return {
        "mensagem": "SensivApp API está funcionando!"
    }


@app.get("/health")
def health():
    return {
        "status": "online"
    }


app = CORSMiddleware(
    app=app,
    allow_origins=[
         "https://sensivapp.vercel.app",
         "https://sensivapp-flutter.vercel.app",
    ],
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
    ],
)

