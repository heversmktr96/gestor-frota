import { useEffect, useState } from 'react';
import { listarManutencoes, listarVeiculos } from './api';
import Dashboard from './components/Dashboard';
import ModalNovoVeiculo from './components/ModalNovoVeiculo';
import PainelManutencoes from './components/PainelManutencoes';
import TelaManutencoes from './components/TelaManutencoes';
import VeiculoCard from './components/VeiculoCard';
import type { Manutencao, StatusVeiculo, Veiculo } from './types/frota';

type AbaAtiva = 'dashboard' | 'veiculos' | 'manutencoes';
type FiltroStatus = 'todos' | StatusVeiculo;

const TITULO_ABA: Record<AbaAtiva, { titulo: string; subtitulo: string }> = {
  dashboard: {
    titulo: 'Visão Geral',
    subtitulo: 'Resumo da frota, alertas de manutenção preventiva e gráficos de custos.',
  },
  veiculos: {
    titulo: 'Veículos',
    subtitulo: 'Consulte a tabela FIPE, edite dados e acompanhe manutenções por veículo.',
  },
  manutencoes: {
    titulo: 'Manutenções',
    subtitulo: 'Histórico geral de serviços preventivos e corretivos da frota.',
  },
};

export default function App() {
  const [abaAtiva, setAbaAtiva] = useState<AbaAtiva>('dashboard');
  const [mostrarModalVeiculo, setMostrarModalVeiculo] = useState(false);

  const [veiculos, setVeiculos] = useState<Veiculo[]>([]);
  const [todasManutencoes, setTodasManutencoes] = useState<Manutencao[]>([]);
  const [manutencoesVeiculo, setManutencoesVeiculo] = useState<Manutencao[]>([]);

  const [veiculoSelecionadoId, setVeiculoSelecionadoId] = useState<number | null>(null);
  const [carregando, setCarregando] = useState(true);
  const [carregandoManut, setCarregandoManut] = useState(false);
  const [erro, setErro] = useState('');

  // Busca e filtro da aba Veículos
  const [busca, setBusca] = useState('');
  const [filtroStatus, setFiltroStatus] = useState<FiltroStatus>('todos');

  async function carregarManutencoesDoVeiculo(id: number) {
    try {
      setCarregandoManut(true);
      const dados = await listarManutencoes(id);
      setManutencoesVeiculo(dados);
    } catch (err) {
      setErro(err instanceof Error ? err.message : 'Erro ao buscar manutenções.');
    } finally {
      setCarregandoManut(false);
    }
  }

  // Busca veículos e manutenções no backend e mantém o veículo selecionado
  async function carregarDados(idParaSelecionar: number | null = veiculoSelecionadoId) {
    try {
      const [listaVeiculos, listaManut] = await Promise.all([
        listarVeiculos(),
        listarManutencoes(),
      ]);
      setVeiculos(listaVeiculos);
      setTodasManutencoes(listaManut);
      setErro('');

      let id = idParaSelecionar;
      if (id === null || !listaVeiculos.some((v) => v.id === id)) {
        id = listaVeiculos[0]?.id ?? null;
      }
      setVeiculoSelecionadoId(id);

      if (id !== null) {
        await carregarManutencoesDoVeiculo(id);
      } else {
        setManutencoesVeiculo([]);
      }
    } catch (err) {
      setErro(
        err instanceof Error
          ? err.message
          : 'Não foi possível conectar ao backend FastAPI.'
      );
    } finally {
      setCarregando(false);
    }
  }

  // Roda uma única vez quando a página abre
  useEffect(() => {
    // oxlint-disable-next-line react/set-state-in-effect
    carregarDados();
  }, []);

  function selecionarVeiculo(id: number) {
    if (id !== veiculoSelecionadoId) {
      setVeiculoSelecionadoId(id);
      carregarManutencoesDoVeiculo(id);
    }
  }

  function handleAbrirVeiculo(id: number) {
    selecionarVeiculo(id);
    setAbaAtiva('veiculos');
  }

  // Filtro da lista de veículos
  const termo = busca.trim().toLowerCase();
  const veiculosFiltrados = veiculos.filter((v) => {
    const bateStatus = filtroStatus === 'todos' || v.status === filtroStatus;
    const bateBusca =
      termo === '' ||
      v.placa.toLowerCase().includes(termo) ||
      v.descricao.toLowerCase().includes(termo);
    return bateStatus && bateBusca;
  });

  const veiculoSelecionado =
    veiculos.find((v) => v.id === veiculoSelecionadoId) ?? null;

  const manutencoesAbertas = todasManutencoes.filter((m) => !m.concluida).length;
  const qtdPreventivaNecessaria = veiculos.filter(
    (v) =>
      v.status !== 'em_manutencao' &&
      (v.quilometragem >= v.km_proxima_revisao || v.status === 'revisao_necessaria')
  ).length;

  return (
    <div className="layout-app">
      {/* Menu lateral */}
      <aside className="sidebar">
        <div className="marca">
          <span className="marca-icone">F</span>
          <div>
            <strong>Gestor de Frota</strong>
            <small>Manutenção preventiva</small>
          </div>
        </div>

        <nav className="menu-lateral" aria-label="Navegação principal">
          <button
            type="button"
            className={abaAtiva === 'dashboard' ? 'ativo' : ''}
            onClick={() => setAbaAtiva('dashboard')}
          >
            <span>Visão Geral</span>
            {qtdPreventivaNecessaria > 0 && (
              <span className="contador-menu alerta">{qtdPreventivaNecessaria}</span>
            )}
          </button>

          <button
            type="button"
            className={abaAtiva === 'veiculos' ? 'ativo' : ''}
            onClick={() => setAbaAtiva('veiculos')}
          >
            <span>Veículos</span>
            <span className="contador-menu">{veiculos.length}</span>
          </button>

          <button
            type="button"
            className={abaAtiva === 'manutencoes' ? 'ativo' : ''}
            onClick={() => setAbaAtiva('manutencoes')}
          >
            <span>Manutenções</span>
            {manutencoesAbertas > 0 && (
              <span className="contador-menu destaque">{manutencoesAbertas}</span>
            )}
          </button>
        </nav>

        <div className="sidebar-rodape">
          <span>FastAPI + SQLModel</span>
          <small>React + TypeScript</small>
        </div>
      </aside>

      {/* Área principal */}
      <div className="area-conteudo">
        <header className="cabecalho-pagina">
          <div>
            <h1>{TITULO_ABA[abaAtiva].titulo}</h1>
            <p>{TITULO_ABA[abaAtiva].subtitulo}</p>
          </div>

          <button
            type="button"
            className="btn-primario"
            onClick={() => setMostrarModalVeiculo(true)}
          >
            + Novo veículo
          </button>
        </header>

        <main className="conteudo-principal">
          {erro && <div className="estado erro">{erro}</div>}

          {carregando ? (
            <div className="estado carregando">Carregando dados da frota...</div>
          ) : abaAtiva === 'dashboard' ? (
            <Dashboard
              veiculos={veiculos}
              manutencoes={todasManutencoes}
              onAbrirVeiculo={handleAbrirVeiculo}
            />
          ) : abaAtiva === 'manutencoes' ? (
            <TelaManutencoes
              manutencoes={todasManutencoes}
              veiculos={veiculos}
              onAtualizarTudo={() => carregarDados()}
              onAbrirVeiculo={handleAbrirVeiculo}
              onErro={setErro}
            />
          ) : (
            <div className="grade-principal">
              {/* Coluna Esquerda: Lista da Frota */}
              <section className="painel">
                <div className="painel-cabecalho cabecalho-coluna">
                  <div>
                    <h2>Frota ({veiculosFiltrados.length})</h2>
                    <p>Selecione um veículo para ver detalhes e manutenções.</p>
                  </div>

                  <input
                    className="busca-input"
                    type="search"
                    placeholder="Buscar por placa ou modelo..."
                    value={busca}
                    onChange={(e) => setBusca(e.target.value)}
                  />

                  <div className="filtros">
                    <button
                      type="button"
                      className={filtroStatus === 'todos' ? 'ativo' : ''}
                      onClick={() => setFiltroStatus('todos')}
                    >
                      Todos
                    </button>
                    <button
                      type="button"
                      className={filtroStatus === 'disponivel' ? 'ativo' : ''}
                      onClick={() => setFiltroStatus('disponivel')}
                    >
                      Disponíveis
                    </button>
                    <button
                      type="button"
                      className={filtroStatus === 'em_viagem' ? 'ativo' : ''}
                      onClick={() => setFiltroStatus('em_viagem')}
                    >
                      Em viagem
                    </button>
                    <button
                      type="button"
                      className={filtroStatus === 'revisao_necessaria' ? 'ativo' : ''}
                      onClick={() => setFiltroStatus('revisao_necessaria')}
                    >
                      Revisão
                    </button>
                    <button
                      type="button"
                      className={filtroStatus === 'em_manutencao' ? 'ativo' : ''}
                      onClick={() => setFiltroStatus('em_manutencao')}
                    >
                      Manutenção
                    </button>
                  </div>
                </div>

                {veiculosFiltrados.length === 0 ? (
                  <div className="estado">
                    {veiculos.length === 0
                      ? 'Nenhum veículo cadastrado ainda. Clique em "+ Novo veículo".'
                      : 'Nenhum veículo encontrado para esse filtro.'}
                  </div>
                ) : (
                  <ul className="lista-veiculos">
                    {veiculosFiltrados.map((veiculo) => (
                      <VeiculoCard
                        key={veiculo.id}
                        veiculo={veiculo}
                        selecionado={veiculo.id === veiculoSelecionadoId}
                        onSelecionar={selecionarVeiculo}
                      />
                    ))}
                  </ul>
                )}
              </section>

              {/* Coluna Direita: Detalhes + Manutenções do Veículo */}
              {veiculoSelecionado ? (
                <PainelManutencoes
                  key={veiculoSelecionado.id}
                  veiculo={veiculoSelecionado}
                  manutencoes={manutencoesVeiculo}
                  carregando={carregandoManut}
                  onAtualizarTudo={() => carregarDados()}
                  onVeiculoExcluido={() => carregarDados(null)}
                  onErro={setErro}
                />
              ) : (
                <section className="painel">
                  <div className="estado">
                    Selecione um veículo à esquerda (ou cadastre o primeiro) para
                    consultar a FIPE e gerenciar as manutenções.
                  </div>
                </section>
              )}
            </div>
          )}
        </main>
      </div>

      {/* Modal de cadastro de novo veículo */}
      {mostrarModalVeiculo && (
        <ModalNovoVeiculo
          onFechar={() => setMostrarModalVeiculo(false)}
          onCadastrado={async (novo) => {
            await carregarDados(novo.id);
            setAbaAtiva('veiculos');
          }}
          onErro={setErro}
        />
      )}
    </div>
  );
}
