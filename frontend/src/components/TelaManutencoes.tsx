import { useState } from 'react';
import { atualizarManutencao, excluirManutencao } from '../api';
import {
  formatarData,
  formatarKm,
  formatarMoeda,
  ROTULO_CATEGORIA_MANUTENCAO,
  type Manutencao,
  type TipoManutencao,
  type Veiculo,
} from '../types/frota';

interface TelaManutencoesProps {
  manutencoes: Manutencao[];
  veiculos: Veiculo[];
  onAtualizarTudo: () => Promise<void>;
  onAbrirVeiculo: (id: number) => void;
  onErro: (mensagem: string) => void;
}

type FiltroSituacao = 'todas' | 'abertas' | 'concluidas';
type FiltroTipo = 'todos' | TipoManutencao;

export default function TelaManutencoes({
  manutencoes,
  veiculos,
  onAtualizarTudo,
  onAbrirVeiculo,
  onErro,
}: TelaManutencoesProps) {
  const [filtroSituacao, setFiltroSituacao] = useState<FiltroSituacao>('todas');
  const [filtroTipo, setFiltroTipo] = useState<FiltroTipo>('todos');

  function buscarVeiculo(id: number) {
    return veiculos.find((v) => v.id === id);
  }

  async function handleConcluir(id: number) {
    try {
      onErro('');
      await atualizarManutencao(id, { concluida: true });
      await onAtualizarTudo();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao concluir manutenção.');
    }
  }

  async function handleExcluir(id: number) {
    if (!confirm('Deseja excluir este registro de manutenção?')) return;
    try {
      onErro('');
      await excluirManutencao(id);
      await onAtualizarTudo();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao excluir manutenção.');
    }
  }

  const filtradas = manutencoes.filter((m) => {
    const bateSituacao =
      filtroSituacao === 'todas' ||
      (filtroSituacao === 'abertas' && !m.concluida) ||
      (filtroSituacao === 'concluidas' && m.concluida);
    const bateTipo = filtroTipo === 'todos' || m.tipo === filtroTipo;
    return bateSituacao && bateTipo;
  });

  const custoFiltrado = filtradas.reduce((acc, m) => acc + m.custo, 0);

  return (
    <section className="painel">
      <div className="painel-cabecalho">
        <div>
          <h2>Todas as manutenções ({filtradas.length})</h2>
          <p>
            Total exibido: <strong>{formatarMoeda(custoFiltrado)}</strong>
          </p>
        </div>

        <div className="filtros-linha">
          <div className="filtros">
            <button
              type="button"
              className={filtroSituacao === 'todas' ? 'ativo' : ''}
              onClick={() => setFiltroSituacao('todas')}
            >
              Todas
            </button>
            <button
              type="button"
              className={filtroSituacao === 'abertas' ? 'ativo' : ''}
              onClick={() => setFiltroSituacao('abertas')}
            >
              Em aberto
            </button>
            <button
              type="button"
              className={filtroSituacao === 'concluidas' ? 'ativo' : ''}
              onClick={() => setFiltroSituacao('concluidas')}
            >
              Concluídas
            </button>
          </div>

          <select
            className="select-filtro"
            value={filtroTipo}
            onChange={(e) => setFiltroTipo(e.target.value as FiltroTipo)}
            aria-label="Filtrar por tipo de manutenção"
          >
            <option value="todos">Todos os tipos</option>
            <option value="preventiva">Preventiva</option>
            <option value="corretiva">Corretiva</option>
          </select>
        </div>
      </div>

      <div className="painel-corpo">
        {filtradas.length === 0 ? (
          <div className="estado">
            Nenhuma manutenção encontrada para os filtros selecionados.
          </div>
        ) : (
          <div className="tabela-wrapper">
            <table className="tabela-manutencoes">
              <thead>
                <tr>
                  <th>Data</th>
                  <th>Veículo</th>
                  <th>Serviço</th>
                  <th>Tipo</th>
                  <th>Km</th>
                  <th>Custo</th>
                  <th>Status</th>
                  <th>Ações</th>
                </tr>
              </thead>
              <tbody>
                {filtradas.map((m) => {
                  const veiculo = buscarVeiculo(m.veiculo_id);
                  return (
                    <tr key={m.id}>
                      <td>{formatarData(m.data_manutencao)}</td>
                      <td>
                        {veiculo ? (
                          <button
                            type="button"
                            className="link-placa"
                            onClick={() => onAbrirVeiculo(veiculo.id)}
                          >
                            {veiculo.placa}
                          </button>
                        ) : (
                          `#${m.veiculo_id}`
                        )}
                      </td>
                      <td>
                        <strong>{m.descricao}</strong>
                        <span className="subtexto-tabela">
                          {ROTULO_CATEGORIA_MANUTENCAO[m.categoria] ?? m.categoria}
                        </span>
                      </td>
                      <td className="capitalizar">{m.tipo}</td>
                      <td>{formatarKm(m.km_realizada)}</td>
                      <td>
                        <strong>{formatarMoeda(m.custo)}</strong>
                      </td>
                      <td>
                        <span
                          className={`etiqueta ${m.concluida ? 'concluida' : 'pendente'}`}
                        >
                          {m.concluida ? 'Concluída' : 'Em aberto'}
                        </span>
                      </td>
                      <td>
                        <div className="acoes-item">
                          {!m.concluida && (
                            <button
                              type="button"
                              className="btn-sucesso"
                              onClick={() => handleConcluir(m.id)}
                            >
                              Concluir
                            </button>
                          )}
                          <button
                            type="button"
                            className="btn-perigo-sutil"
                            onClick={() => handleExcluir(m.id)}
                          >
                            Excluir
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  );
}
