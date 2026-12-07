export type TipoVeiculo = 'cars' | 'trucks' | 'motorcycles';

export type StatusVeiculo =
  | 'disponivel'
  | 'em_viagem'
  | 'revisao_necessaria'
  | 'em_manutencao';

export type TipoManutencao = 'preventiva' | 'corretiva';

export type CategoriaManutencao =
  | 'oleo_e_filtros'
  | 'pneus'
  | 'alinhamento'
  | 'freios'
  | 'correias_e_motor'
  | 'arrefecimento'
  | 'suspensao'
  | 'eletrica'
  | 'outros';

export interface Veiculo {
  id: number;
  placa: string;
  descricao: string;
  tipo: TipoVeiculo;
  codigo_fipe: string;
  ano_fipe: string;
  quilometragem: number;
  km_proxima_revisao: number;
  status: StatusVeiculo;
}

export interface VeiculoCreate {
  placa: string;
  descricao: string;
  tipo: TipoVeiculo;
  codigo_fipe: string;
  ano_fipe: string;
  quilometragem: number;
  km_proxima_revisao: number;
}

export interface VeiculoUpdate {
  placa?: string;
  descricao?: string;
  tipo?: TipoVeiculo;
  codigo_fipe?: string;
  ano_fipe?: string;
  quilometragem?: number;
  km_proxima_revisao?: number;
  status?: StatusVeiculo;
}

export interface FipeResponse {
  veiculo_id: number;
  placa: string;
  descricao: string;
  marca: string;
  modelo: string;
  valor_fipe: string;
  mes_referencia: string;
}

export interface Manutencao {
  id: number;
  tipo: TipoManutencao;
  categoria: CategoriaManutencao;
  descricao: string;
  data_manutencao: string;
  km_realizada: number;
  custo: number;
  concluida: boolean;
  veiculo_id: number;
}

export interface ManutencaoCreate {
  tipo: TipoManutencao;
  categoria: CategoriaManutencao;
  descricao: string;
  data_manutencao: string;
  km_realizada: number;
  custo: number;
  concluida: boolean;
  veiculo_id: number;
}

export interface ManutencaoUpdate {
  tipo?: TipoManutencao;
  categoria?: CategoriaManutencao;
  descricao?: string;
  data_manutencao?: string;
  km_realizada?: number;
  custo?: number;
  concluida?: boolean;
}

export const ROTULO_TIPO_VEICULO: Record<TipoVeiculo, string> = {
  cars: 'Carro',
  trucks: 'Caminhão',
  motorcycles: 'Moto',
};

export const ROTULO_STATUS: Record<StatusVeiculo, string> = {
  disponivel: 'Disponível',
  em_viagem: 'Em viagem',
  revisao_necessaria: 'Revisão necessária',
  em_manutencao: 'Em manutenção',
};

export const CATEGORIAS_MANUTENCAO: {
  valor: CategoriaManutencao;
  rotulo: string;
}[] = [
  { valor: 'oleo_e_filtros', rotulo: 'Óleo e Filtros' },
  { valor: 'pneus', rotulo: 'Pneus' },
  { valor: 'alinhamento', rotulo: 'Alinhamento' },
  { valor: 'freios', rotulo: 'Freios' },
  { valor: 'correias_e_motor', rotulo: 'Correias e Motor' },
  { valor: 'arrefecimento', rotulo: 'Arrefecimento' },
  { valor: 'suspensao', rotulo: 'Suspensão' },
  { valor: 'eletrica', rotulo: 'Elétrica' },
  { valor: 'outros', rotulo: 'Outros' },
];

export const ROTULO_CATEGORIA_MANUTENCAO: Record<CategoriaManutencao, string> = {
  oleo_e_filtros: 'Óleo e Filtros',
  pneus: 'Pneus',
  alinhamento: 'Alinhamento',
  freios: 'Freios',
  correias_e_motor: 'Correias e Motor',
  arrefecimento: 'Arrefecimento',
  suspensao: 'Suspensão',
  eletrica: 'Elétrica',
  outros: 'Outros',
};

export function formatarMoeda(valor: number): string {
  return valor.toLocaleString('pt-BR', {
    style: 'currency',
    currency: 'BRL',
  });
}

export function formatarKm(km: number): string {
  return `${km.toLocaleString('pt-BR')} km`;
}

export function formatarData(dataIso: string): string {
  const [ano, mes, dia] = dataIso.split('-');
  if (!ano || !mes || !dia) return dataIso;
  return `${dia}/${mes}/${ano}`;
}