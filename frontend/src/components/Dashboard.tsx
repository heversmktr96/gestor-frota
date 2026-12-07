import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  formatarKm,
  formatarMoeda,
  ROTULO_STATUS,
  type Manutencao,
  type StatusVeiculo,
  type Veiculo,
} from '../types/frota';

interface DashboardProps {
  veiculos: Veiculo[];
  manutencoes: Manutencao[];
  onAbrirVeiculo: (id: number) => void;
}

const CORES_STATUS: Record<StatusVeiculo, string> = {
  disponivel: '#14927c',
  em_viagem: '#2f90d3',
  revisao_necessaria: '#d9534f',
  em_manutencao: '#d4952a',
};

export default function Dashboard({
  veiculos,
  manutencoes,
  onAbrirVeiculo,
}: DashboardProps) {
  const disponiveis = veiculos.filter((v) => v.status === 'disponivel').length;
  const emManutencao = veiculos.filter((v) => v.status === 'em_manutencao').length;
  const gastoTotal = manutencoes.reduce((acc, m) => acc + m.custo, 0);

  // Soma o custo total de manutenção de cada veículo (gráfico sugerido no guia)
  const gastosPorVeiculo = veiculos.map((v) => {
    const total = manutencoes
      .filter((m) => m.veiculo_id === v.id)
      .reduce((acc, m) => acc + m.custo, 0);
    return { placa: v.placa, total };
  });

  // Conta veículos por status para o gráfico de rosca
  const dadosStatus = (Object.keys(ROTULO_STATUS) as StatusVeiculo[])
    .map((status) => ({
      nome: ROTULO_STATUS[status],
      valor: veiculos.filter((v) => v.status === status).length,
      cor: CORES_STATUS[status],
    }))
    .filter((item) => item.valor > 0);

  // Veículos que precisam ir para manutenção preventiva ou já estão na oficina
  const alertas = veiculos.filter(
    (v) =>
      v.quilometragem >= v.km_proxima_revisao ||
      v.status === 'revisao_necessaria' ||
      v.status === 'em_manutencao'
  );

  return (
    <div className="dashboard">
      {/* Cards de resumo */}
      <section className="metricas" aria-label="Resumo da frota">
        <article className="metrica">
          <span className="rotulo">Total de veículos</span>
          <strong>{veiculos.length}</strong>
        </article>
        <article className="metrica">
          <span className="rotulo">Disponíveis</span>
          <strong>{disponiveis}</strong>
        </article>
        <article className="metrica">
          <span className="rotulo">Em manutenção</span>
          <strong>{emManutencao}</strong>
        </article>
        <article className="metrica metrica-custo">
          <span className="rotulo">Custo em manutenções</span>
          <strong>{formatarMoeda(gastoTotal)}</strong>
        </article>
      </section>

      {/* Alertas de manutenção preventiva e oficina */}
      <section className="painel">
        <div className="painel-cabecalho">
          <div>
            <h2>Alertas de manutenção ({alertas.length})</h2>
            <p>Veículos que precisam ir para manutenção preventiva ou já estão em serviço.</p>
          </div>
        </div>

        <div className="painel-corpo">
          {alertas.length === 0 ? (
            <div className="estado">
              Tudo em dia! Nenhum veículo precisando de manutenção preventiva no momento.
            </div>
          ) : (
            <ul className="lista-alertas">
              {alertas.map((v) => {
                const precisaPreventiva =
                  v.status !== 'em_manutencao' &&
                  (v.quilometragem >= v.km_proxima_revisao ||
                    v.status === 'revisao_necessaria');
                return (
                  <li key={v.id} className="alerta-item">
                    <div>
                      <strong>
                        {v.placa} • {v.descricao}
                      </strong>
                      <span className="alerta-detalhe">
                        {formatarKm(v.quilometragem)} rodados (revisão prevista:{' '}
                        {formatarKm(v.km_proxima_revisao)})
                        {precisaPreventiva &&
                          ' • Encaminhar para manutenção preventiva'}
                      </span>
                    </div>

                    <div className="acoes-item">
                      <span
                        className={`etiqueta ${
                          precisaPreventiva ? 'revisao_necessaria' : v.status
                        }`}
                      >
                        {precisaPreventiva
                          ? 'Preventiva necessária'
                          : ROTULO_STATUS[v.status]}
                      </span>
                      <button
                        type="button"
                        className="btn-secundario"
                        onClick={() => onAbrirVeiculo(v.id)}
                      >
                        Abrir veículo
                      </button>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </div>
      </section>

      {/* Gráficos */}
      <div className="grade-graficos">
        <section className="painel">
          <div className="painel-cabecalho">
            <div>
              <h2>Custo de manutenção por veículo</h2>
              <p>Soma dos custos registrados em cada veículo da frota.</p>
            </div>
          </div>

          <div className="painel-corpo">
            {gastosPorVeiculo.length === 0 ? (
              <div className="estado">
                Cadastre veículos para visualizar o gráfico de custos.
              </div>
            ) : (
              <div className="area-grafico">
                <ResponsiveContainer width="100%" height={260}>
                  <BarChart
                    data={gastosPorVeiculo}
                    margin={{ top: 10, right: 16, left: 0, bottom: 10 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5edf5" />
                    <XAxis dataKey="placa" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip
                      formatter={(valor) => formatarMoeda(Number(valor ?? 0))}
                    />
                    <Bar
                      dataKey="total"
                      name="Custo total"
                      fill="#135887"
                      radius={[8, 8, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        </section>

        <section className="painel">
          <div className="painel-cabecalho">
            <div>
              <h2>Status da frota</h2>
              <p>Distribuição atual dos veículos cadastrados.</p>
            </div>
          </div>

          <div className="painel-corpo">
            {dadosStatus.length === 0 ? (
              <div className="estado">Cadastre veículos para ver a distribuição.</div>
            ) : (
              <>
                <div className="area-grafico">
                  <ResponsiveContainer width="100%" height={220}>
                    <PieChart>
                      <Pie
                        data={dadosStatus}
                        dataKey="valor"
                        nameKey="nome"
                        cx="50%"
                        cy="50%"
                        innerRadius={52}
                        outerRadius={86}
                        paddingAngle={3}
                      >
                        {dadosStatus.map((item) => (
                          <Cell key={item.nome} fill={item.cor} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>

                <div className="legenda-status">
                  {dadosStatus.map((item) => (
                    <span key={item.nome} className="legenda-item">
                      <span
                        className="legenda-cor"
                        style={{ background: item.cor }}
                      />
                      {item.nome}: <strong>{item.valor}</strong>
                    </span>
                  ))}
                </div>
              </>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
