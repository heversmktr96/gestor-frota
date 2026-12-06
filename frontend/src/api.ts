const API_URL = "http://localhost:8000";

// Lembre que aqui os campos do molde "interface Veiculo" devem bater com
// os campos do "Veiculo" no backend

// export = libera o bloco para ser importado por outros arquivos do React
// interface = Deve ser um equivalente exato do meu SQLModel/Pydantic no frontend
// serve para o TS saber o formato JSON que o FastAPI vai mandar



export interface Veiculo {
  id: number;
  placa: string;
  descricao: string;
  tipo: "cars" | "trucks" | "motorcycles";
  codigo_fipe: string;
  ano_fipe: string;
  quilometragem: number;
  km_proxima_revisao: number;
  status: "disponivel" | "em_rota" | "revisao_necessaria" | "em_manutencao" ;

}

export async function listarVeiculos(): Promise<Veiculo[]> {
  const resposta = await fetch(`${API_URL}/veiculos/`);
  if (!resposta.ok) {
    throw new Error ("Erro ao buscar veículos");
  }

  return resposta.json();
}