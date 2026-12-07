// Concentra todas as chamadas GET, POST, PUT, e DELETE
// para os roteadores /veiculos e /manutencoes

import type {
  FipeResponse,
  Manutencao,
  ManutencaoCreate,
  ManutencaoUpdate,
  Veiculo,
  VeiculoCreate,
  VeiculoUpdate,
} from './types/frota';


const API_URL = "http://localhost:8000";

// Lembre que aqui os campos do molde "interface Veiculo" devem bater com
// os campos do "Veiculo" no backend

// export = libera o bloco para ser importado por outros arquivos do React
// interface = Deve ser um equivalente exato do meu SQLModel/Pydantic no frontend
// serve para o TS saber o formato JSON que o FastAPI vai mandar

async function tratarResposta<T>(resposta: Response): Promise<T> {
  if (!resposta.ok) {
    let mensagem = `Erro HTTP ${resposta.status}`;
    try {
      const corpo = await resposta.json();
      if (typeof corpo.detail === 'string') {
        mensagem = corpo.detail;
      } else if (Array.isArray(corpo.detail) && corpo.detail[0]?.msg) {
        mensagem = `${corpo.detail[0].loc?.join('.')}: ${corpo.detail[0].msg}`;
      }
    } catch {
      // Mantém a mensagem padrão caso a resposta não seja JSON
    }
    throw new Error(mensagem);
  }

  if (resposta.status === 204) {
    return undefined as T;
  }

  return resposta.json() as Promise<T>;
}

export async function listarVeiculos(): Promise<Veiculo[]> {
  const resposta = await fetch(`${API_URL}/veiculos/`);
 
  return tratarResposta<Veiculo[]>(resposta);
}



export async function cadastrarVeiculo(dados: VeiculoCreate): Promise<Veiculo> {
  const resposta = await fetch(`${API_URL}/veiculos/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dados),
  });
  return tratarResposta<Veiculo>(resposta);
}

export async function atualizarVeiculo(
  id: number,
  dados: VeiculoUpdate
): Promise<Veiculo> {
  const resposta = await fetch(`${API_URL}/veiculos/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dados),
  });
  return tratarResposta<Veiculo>(resposta);
}

export async function excluirVeiculo(id: number): Promise<void> {
  const resposta = await fetch(`${API_URL}/veiculos/${id}`, {
    method: 'DELETE',
  });
  return tratarResposta<void>(resposta);
}

export async function consultarFipe(id: number): Promise<FipeResponse> {
  const resposta = await fetch(`${API_URL}/veiculos/${id}/fipe`);
  return tratarResposta<FipeResponse>(resposta);
}

// Manutenções 

export async function listarManutencoes(veiculoId?: number): Promise<Manutencao[]> {
  const url =
    veiculoId !== undefined
      ? `${API_URL}/manutencoes/?veiculo_id=${veiculoId}`
      : `${API_URL}/manutencoes/`;
  const resposta = await fetch(url);
  return tratarResposta<Manutencao[]>(resposta);
}

export async function registrarManutencao(
  dados: ManutencaoCreate
): Promise<Manutencao> {
  const resposta = await fetch(`${API_URL}/manutencoes/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dados),
  });
  return tratarResposta<Manutencao>(resposta);
}

export async function atualizarManutencao(
  id: number,
  dados: ManutencaoUpdate
): Promise<Manutencao> {
  const resposta = await fetch(`${API_URL}/manutencoes/${id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(dados),
  });
  return tratarResposta<Manutencao>(resposta);
}

export async function excluirManutencao(id: number): Promise<void> {
  const resposta = await fetch(`${API_URL}/manutencoes/${id}`, {
    method: 'DELETE',
  });
  return tratarResposta<void>(resposta);
}