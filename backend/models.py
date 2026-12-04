from datetime import date, datetime
from enum import Enum
from typing import Optional
from sqlmodel import Field, Relationship, SQLModel

class TipoVeiculo(str, Enum):
    CARRO = "cars"
    CAMINHAO = "trucks"
    MOTO = "motorcycles"

class StatusVeiculo(str, Enum):
    DISPONIVEL = "disponivel"
    EM_VIAGEM = "em_viagem"
    REVISAO_NECESSARIA = "revisao_necessaria"
    EM_MANUTENCAO = "em_manutencao"

class TipoManutencao(str, Enum):
    PREVENTIVA = "preventiva"
    CORRETIVA = "corretiva"

class CategoriaManutencao(str, Enum):
    OLEO_E_FILTROS = "oleo_e_filtros"
    PNEUS = "pneus"
    ALINHAMENTO =   "alinhamento"
    FREIOS = "freios"
    CORREIAS_E_MOTOR =  "correias_e_motor"
    ARREFECIMENTO = "arrefecimento"
    SUSPENSAO = "suspensao"
    ELETRICA = "eletrica"
    OUTROS = "outros"




# Entidade 1 - VEICULO

# Camada 1 - Base (Validação de Tipos e Regras)
class VeiculoBase(SQLModel):
    placa: str = Field(unique=True, index=True, min_length=7, max_length=8)
    descricao: str = Field(min_length=2)
    tipo: TipoVeiculo
    codigo_fipe: str = Field(min_length=6, max_length=10)
    ano_fipe: str = Field(min_length=4, max_length=10)
    quilometragem: float = Field(default=0.0, ge=0)
    km_proxima_revisao: float = Field(default=10000.0, gt=0)
    status: StatusVeiculo = Field(default=StatusVeiculo.DISPONIVEL)

# Camada 2 - Schema de Criação
# Garante que todos os campos obrigatórios vieram preenchidos e sem nenhum
# campo extra indevido. Herda o conteúdo da classe base. 

class VeiculoCreate(VeiculoBase):
    pass

class VeiculoUpdate(SQLModel):
    placa: Optional[str] = Field(default=None, min_length=7, max_length=8)
    descricao: Optional[str] = None
    tipo: Optional[TipoVeiculo] = None
    codigo_fipe: Optional[str] = None
    ano_fipe: Optional[str] = None
    quilometragem: Optional[float] = Field(default=None, ge=0)
    km_proxima_revisao: Optional[float] = Field(default=None, gt=0)
    status: Optional[StatusVeiculo] = None

# Camada 3 - Modelo da Tabela
class Veiculo(VeiculoBase, table=True):
    id: Optional[int] = Field(default=None, primary_key = True)

    manutencoes: list["Manutencao"] = Relationship(back_populates="veiculo")
    rotas: list["Rota"] = Relationship(back_populates="veiculo")



# Entidade 2 - CONDUTOR
class CondutorBase(SQLModel):
    nome: str = Field(min_length=2)
    cnh: str = Field(unique=True, index=True, min_length=9, max_length=11)
    categoria_cnh: str = Field(min_length=1, max_length=3)
    ativo: bool = Field(default=True)

class Condutor(CondutorBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    rotas: list["Rota"] = Relationship(back_populates="condutor")   

class CondutorCreate(CondutorBase):
    pass

class CondutorUpdate(SQLModel):
    nome: Optional[str] = None
    cnh: Optional[str] = None
    categoria_cnh: Optional[str] = None
    ativo: Optional[bool] = None

# Entidade 3 - ROTA

class RotaBase(SQLModel):
    numero_rota: str = Field(index=True)
    origem: str = Field(min_length=2)
    destino: str = Field(min_length=2)
    data_saida: datetime = Field(default_factory=datetime.now)
    distancia_km: float = Field(default=0.0, ge=0)
    # litros_abastecidos: Optional[float] = Field(default=None, gt=0)
    # preco_litro: Optional[float] = Field(default=None, gt=0)
    em_andamento: bool = Field(default=True)

    veiculo_id: int = Field(foreign_key="veiculo.id")
    condutor_id: int = Field(foreign_key="condutor.id")

class Rota(RotaBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    veiculo: Optional[Veiculo] = Relationship(back_populates="rotas")
    condutor: Optional[Condutor] = Relationship(back_populates="rotas")


class RotaCreate(RotaBase):
    pass

class RotaEncerrar(SQLModel):
    distancia_km: float = Field(gt=0)
    # litros_abastecidos: Optional[float] = Field(default=None, gt=0)
    # preco_litro: Optional[float] = Field(default=None, gt=0)

# Entidade 4 - Manutenção
class ManutencaoBase(SQLModel):
    tipo: TipoManutencao = Field(default=TipoManutencao.PREVENTIVA)
    categoria: CategoriaManutencao
    descricao: str = Field(min_length=3)
    data_manutencao: date = Field(default_factory=date.today)
    km_realizada: float = Field(ge=0)
    custo: float = Field(default=0.0, ge=0)
    concluida: bool = Field(default=False)
    veiculo_id: int

class ManutencaoCreate(ManutencaoBase):
    pass

class ManutencaoUpdate(SQLModel):
    tipo: Optional[TipoManutencao] = None
    categoria: Optional[CategoriaManutencao] = None
    descricao: Optional[str] = None
    data_manutencao: Optional[date] = None
    km_realizada: Optional[float] = Field(default=None, ge=0)
    custo: Optional [float]= Field(default=None, ge=0)
    concluida: Optional[bool] = None

class Manutencao(ManutencaoBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    veiculo_id: int = Field(foreign_key="veiculo.id")

    veiculo: Optional["Veiculo"] = Relationship(back_populates="manutencoes")


