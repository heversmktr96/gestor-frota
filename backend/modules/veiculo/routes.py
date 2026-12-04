from fastapi import APIRouter, HTTPException
from sqlmodel import select
from database import SessionDep
from models import Veiculo, VeiculoCreate

# Roteador
veiculo_router = APIRouter(prefix="/veiculos", tags=["Veículos"])

# Rota POST / Cadastrar veículo
@veiculo_router.post("/", response_model=Veiculo, status_code=201)
def cadastrar_veiculo (veiculo_in: VeiculoCreate, session:SessionDep):

    # Verifica se já existe um veículo com essa placa
    existente = session.exec(
        select(Veiculo).where(Veiculo.placa == veiculo_in.placa.upper()
    )).first()

    if existente:
        raise HTTPException(status_code=400, detail="Já existe um veículo com esta placa")

    veiculo = Veiculo.model_validate(veiculo_in)
    veiculo.placa = veiculo.placa.upper() # Padroniza para tudo em maiusculas 
    session.add(veiculo)
    session.commit()
    session.refresh(veiculo)

    return veiculo

# Rota GET / Listar todos os veículos 
@veiculo_router.get("/", response_model=list[Veiculo])
def listar_todos_veiculos(session: SessionDep):

    return session.exec(select(Veiculo)).all()

