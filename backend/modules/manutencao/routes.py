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


# Rota PUT / Atualizar/Concluir manutenção
@manutencao_router.put("/{manutencao_id}", response_model=Manutencao)
def atualizar_manutencao (manutencao_id:int, manutencao_in: ManutencaoUpdate, session:SessionDep):
    manutencao = session.get(Manutencao, manutencao_id)
    if not manutencao:
        raise HTTPException(status_code=404, detail="Manutenção não encontrada")

    # Estado de manutenção concluída antes da edição
    manutencao_concluida = manutencao.concluida

    # Se manutenção concluída

    dados = manutencao_in.model_dump(exclude_unset=True)

    # Aplica alterações no objeto do banco
    manutencao.sqlmodel_update(dados)

    # Se a manutenção foi concluída agora, libera o veículo
    if not manutencao_concluida and manutencao.concluida:
        veiculo = session.get(Veiculo, manutencao.veiculo_id)
        if veiculo:
            veiculo.status = StatusVeiculo.DISPONIVEL
            if manutencao.tipo == TipoManutencao.PREVENTIVA:
                veiculo.km_proxima_revisao = manutencao.km_realizada + 10000
            session.add(veiculo)

    # Salva no banco e retorna o objeto atualizado
    session.add(manutencao)
    session.commit()
    session.refresh(manutencao)

    return manutencao

# Rota DELETE
@manutencao_router.delete("/{manutencao_id}", status_code=204)
def excluir_manutencao(manutencao_id:int, session:SessionDep):
    manutencao = session.get(Manutencao, manutencao_id)

    if not manutencao:
        raise HTTPException(status_code=404, detail = "Manutenção não encontrada.")

    session.delete(manutencao)
    session.commit()

    return None



