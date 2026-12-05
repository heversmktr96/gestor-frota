from fastapi import APIRouter, HTTPException
from sqlmodel import select
from database import SessionDep
from models import Veiculo, VeiculoCreate, VeiculoUpdate
import httpx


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

# Rota GET / Buscar um veículo específico 
@veiculo_router.get("/{veiculo_id}", response_model=Veiculo)
def buscar_veiculo(veiculo_id: int, session: SessionDep):
    veiculo = session.get(Veiculo, veiculo_id)
    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado.")

    return veiculo

# Rota PUT / Atualizar veículo 
@veiculo_router.put("/{veiculo_id}", response_model=Veiculo)
def atualizar_veiculo(veiculo_id: int, veiculo_in: VeiculoUpdate, session: SessionDep):
    veiculo = session.get(Veiculo, veiculo_id)
    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado.")
    
    '''
    Atualização parcial, todos os campos de VeiculoUpdate são Optional,
    pro usuário atualizar somente 1 campo sem apagar os outros campos com None usamos o
    seguinte método do SQLModel
    '''
    dados = veiculo_in.model_dump(exclude_unset=True) # Transforma em dicionário somente os campos que o usuário enviou

    
    # Aplica alterações no objeto do banco
    veiculo.sqlmodel_update(dados)

    session.add(veiculo)
    session.commit()
    session.refresh(veiculo)

    return veiculo

# Rota DELETE / Excluir veículo
@veiculo_router.delete("/{veiculo_id}", status_code=204)
def excluir_veiculo(veiculo_id:int, session:SessionDep):
    veiculo = session.get(Veiculo, veiculo_id)

    if not veiculo:
        raise HTTPException(status_code=404, detail = "Veículo não encontrado")

    session.delete(veiculo)
    session.commit()

    return None

# Consulta valor da FIPE
# async def aqui pra não travar o servidor enquanto a FIPE responde
@veiculo_router.get("/{veiculo_id}/fipe")
async def consultar_fipe (veiculo_id: int, session:SessionDep):
    veiculo = session.get(Veiculo, veiculo_id)

    if not veiculo:
        raise HTTPException(status_code=404, detail="Veiculo não encontrado.")

    url = f"https://fipe.parallelum.com.br/api/v2/{veiculo.tipo.value}/{veiculo.codigo_fipe}/years/{veiculo.ano_fipe}"

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get(url)
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Sem conexão com a API FIPE.")

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Código FIPE ou ano não encontrado na tabela oficial."
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar a tabela FIPE."
        )

    # Junta os dados locais com os dados da FIPE
    dados_fipe = response.json()

    return {
        "veiculo_id": veiculo.id,
        "placa": veiculo.placa,
        "descricao": veiculo.descricao,
        "marca": dados_fipe.get("brand"),
        "modelo": dados_fipe.get("model"),
        "valor_fipe": dados_fipe.get("price"),
        "mes_referencia": dados_fipe.get("referenceMonth"),
    }