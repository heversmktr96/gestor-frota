from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import criar_db_tabelas
from modules.veiculo.routes import veiculo_router       # roteador de veículos
from modules.manutencao.routes import manutencao_router   # roteador das manutenções


@asynccontextmanager
async def lifespan(app: FastAPI):
    criar_db_tabelas()
    yield

app = FastAPI(title="API Gestão de Frota", lifespan=lifespan)

app.add_middleware(CORSMiddleware,
                   allow_origins=["http://localhost:5173"],
                   allow_credentials=True,
                   allow_methods=["*"],                     # Libera GET, POST, PUT, DELETE, PATCH
                   allow_headers=["*"])

# Inclusão de rotas
app.include_router(veiculo_router)
app.include_router(manutencao_router)

@app.get("/")
def root():
    return {"mensagem": "API Gestão de Manutenção de Frota rodando!"}