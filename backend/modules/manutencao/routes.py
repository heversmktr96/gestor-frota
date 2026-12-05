from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select
from database import SessionDep
from models import Manutencao, ManutencaoCreate, ManutencaoUpdate
from models import Veiculo, StatusVeiculo, TipoManutencao

# Roteador
manutencao_router = APIRouter(prefix="/manutencoes", tags=["Manutenções"])

# Rota POST / Registrar manutenção
@manutencao_router.post("/", response_model=Manutencao, status_code=201)
def registrar_manutencao(manutencao_in: ManutencaoCreate, session:SessionDep):

    # Verifica se o veículo existe:
    veiculo = session.get(Veiculo, manutencao_in.veiculo_id)

    if not veiculo:
        raise HTTPException(status_code=404, detail = "Veículo não encontrado.")

    # Cria a manutenção
    manutencao = Manutencao.model_validate(manutencao_in)
    
    # Se a manutenção não estiver concluída
    if not manutencao.concluida:
        veiculo.status = StatusVeiculo.EM_MANUTENCAO
    # Se a manutenção estiver concluída
    elif manutencao.concluida and manutencao.tipo == TipoManutencao.PREVENTIVA:
        veiculo.km_proxima_revisao = manutencao.km_realizada + 10000
        veiculo.status= StatusVeiculo.DISPONIVEL

    session.add(manutencao)
    session.add(veiculo)
    session.commit()
    session.refresh(manutencao)

    return manutencao

# Rota GET / Lista Manutenções com filtro opcional por veículo
@manutencao_router.get("/", response_model=list[Manutencao])
def listar_manutencoes (session: SessionDep, veiculo_id: int | None = None):
    consulta = select(Manutencao) 

    # Se informado o id do veículo retorna o histório de manutenção deles
    if veiculo_id:
        consulta = consulta.where(Manutencao.veiculo_id == veiculo_id)

    return session.exec(consulta).all()

