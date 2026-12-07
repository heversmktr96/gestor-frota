import { useState, type FormEvent } from 'react';
import {
  atualizarManutencao,
  atualizarVeiculo,
  consultarFipe,
  excluirManutencao,
  excluirVeiculo,
  registrarManutencao,
} from '../api';
import {
  CATEGORIAS_MANUTENCAO,
  formatarData,
  formatarKm,
  formatarMoeda,
  ROTULO_CATEGORIA_MANUTENCAO,
  ROTULO_STATUS,
  ROTULO_TIPO_VEICULO,
  type CategoriaManutencao,
  type FipeResponse,
  type Manutencao,
  type StatusVeiculo,
  type TipoManutencao,
  type Veiculo,
} from '../types/frota';

interface PainelManutencoesProps {
  veiculo: Veiculo;
  manutencoes: Manutencao[];
  carregando: boolean;
  onAtualizarTudo: () => Promise<void>;
  onVeiculoExcluido: () => Promise<void>;
  onErro: (mensagem: string) => void;
}

export default function PainelManutencoes({
  veiculo,
  manutencoes,
  carregando,
  onAtualizarTudo,
  onVeiculoExcluido,
  onErro,
}: PainelManutencoesProps) {
  // FIPE
  const [fipe, setFipe] = useState<FipeResponse | null>(null);
  const [carregandoFipe, setCarregandoFipe] = useState(false);

  // Edição do veículo
  const [editandoVeiculo, setEditandoVeiculo] = useState(false);
  const [editDescricao, setEditDescricao] = useState(veiculo.descricao);
  const [editKm, setEditKm] = useState(String(veiculo.quilometragem));
  const [editProxRevisao, setEditProxRevisao] = useState(String(veiculo.km_proxima_revisao));
  const [editStatus, setEditStatus] = useState<StatusVeiculo>(veiculo.status);

  // Formulário de manutenção (serve tanto para cadastrar quanto para editar)
  const [mostrarFormManut, setMostrarFormManut] = useState(false);
  const [idManutEditando, setIdManutEditando] = useState<number | null>(null);
  const [tipo, setTipo] = useState<TipoManutencao>('preventiva');
  const [categoria, setCategoria] = useState<CategoriaManutencao>(
    CATEGORIAS_MANUTENCAO[0].valor
  );
  const [descricao, setDescricao] = useState('');
  const [dataManutencao, setDataManutencao] = useState(
    () => new Date().toISOString().split('T')[0]
  );
  const [kmRealizada, setKmRealizada] = useState(String(veiculo.quilometragem));
  const [custo, setCusto] = useState('');
  const [concluida, setConcluida] = useState(false);

  const gastoVeiculo = manutencoes.reduce((acc, m) => acc + m.custo, 0);

  const precisaPreventiva =
    veiculo.status !== 'em_manutencao' &&
    (veiculo.quilometragem >= veiculo.km_proxima_revisao ||
      veiculo.status === 'revisao_necessaria');

  function alternarEdicaoVeiculo() {
    if (!editandoVeiculo) {
      setEditDescricao(veiculo.descricao);
      setEditKm(String(veiculo.quilometragem));
      setEditProxRevisao(String(veiculo.km_proxima_revisao));
      setEditStatus(veiculo.status);
    }
    setEditandoVeiculo(!editandoVeiculo);
  }

  function abrirNovaManutencao() {
    setIdManutEditando(null);
    setTipo('preventiva');
    setCategoria(CATEGORIAS_MANUTENCAO[0].valor);
    setDescricao('');
    setDataManutencao(new Date().toISOString().split('T')[0]);
    setKmRealizada(String(veiculo.quilometragem));
    setCusto('');
    setConcluida(false);
    setMostrarFormManut(true);
  }

  function alternarNovaManutencao() {
    if (mostrarFormManut) {
      setMostrarFormManut(false);
      return;
    }
    abrirNovaManutencao();
  }

  function abrirEdicaoManutencao(m: Manutencao) {
    setIdManutEditando(m.id);
    setTipo(m.tipo);
    setCategoria(m.categoria);
    setDescricao(m.descricao);
    setDataManutencao(m.data_manutencao);
    setKmRealizada(String(m.km_realizada));
    setCusto(String(m.custo));
    setConcluida(m.concluida);
    setMostrarFormManut(true);
  }

  async function handleConsultarFipe() {
    try {
      onErro('');
      setCarregandoFipe(true);
      const dados = await consultarFipe(veiculo.id);
      setFipe(dados);
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao consultar FIPE.');
    } finally {
      setCarregandoFipe(false);
    }
  }

  async function handleSalvarEdicaoVeiculo(e: FormEvent) {
    e.preventDefault();
    try {
      onErro('');
      await atualizarVeiculo(veiculo.id, {
        descricao: editDescricao,
        quilometragem: Number(editKm),
        km_proxima_revisao: Number(editProxRevisao),
        status: editStatus,
      });
      setEditandoVeiculo(false);
      await onAtualizarTudo();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao atualizar veículo.');
    }
  }

  async function handleExcluirVeiculo() {
    if (!confirm(`Deseja excluir o veículo ${veiculo.placa} (${veiculo.descricao})?`)) {
      return;
    }
    try {
      onErro('');
      await excluirVeiculo(veiculo.id);
      await onVeiculoExcluido();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao excluir veículo.');
    }
  }

  async function handleSalvarManutencao(e: FormEvent) {
    e.preventDefault();
    const dados = {
      tipo,
      categoria,
      descricao,
      data_manutencao: dataManutencao,
      km_realizada: Number(kmRealizada),
      custo: Number(custo || 0),
      concluida,
    };
    try {
      onErro('');
      if (idManutEditando === null) {
        await registrarManutencao({ ...dados, veiculo_id: veiculo.id });
      } else {
        await atualizarManutencao(idManutEditando, dados);
      }
      setMostrarFormManut(false);
      setIdManutEditando(null);
      await onAtualizarTudo();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao salvar manutenção.');
    }
  }

  async function handleConcluirManutencao(id: number) {
    try {
      onErro('');
      await atualizarManutencao(id, { concluida: true });
      await onAtualizarTudo();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao concluir manutenção.');
    }
  }

  async function handleExcluirManutencao(id: number) {
    if (!confirm('Deseja excluir este registro de manutenção?')) return;
    try {
      onErro('');
      await excluirManutencao(id);
      await onAtualizarTudo();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao excluir manutenção.');
    }
  }

  return (
    <section className="painel">
      <div className="painel-cabecalho">
        <div>
          <div className="linha-titulo">
            <h2>{veiculo.placa}</h2>
            <span className={`etiqueta ${veiculo.status}`}>
              {ROTULO_STATUS[veiculo.status]}
            </span>
          </div>
          <p>
            {veiculo.descricao} • {ROTULO_TIPO_VEICULO[veiculo.tipo]} • FIPE{' '}
            {veiculo.codigo_fipe} ({veiculo.ano_fipe})
          </p>
        </div>

        <div className="acoes-topo">
          <button
            type="button"
            className="btn-secundario"
            onClick={handleConsultarFipe}
            disabled={carregandoFipe}
          >
            {carregandoFipe ? 'Consultando...' : 'Ver FIPE'}
          </button>
          <button
            type="button"
            className="btn-secundario"
            onClick={alternarEdicaoVeiculo}
          >
            {editandoVeiculo ? 'Cancelar' : 'Editar'}
          </button>
          <button
            type="button"
            className="btn-perigo"
            onClick={handleExcluirVeiculo}
          >
            Excluir
          </button>
        </div>
      </div>

      <div className="painel-corpo">
        {/* Alerta de manutenção preventiva */}
        {precisaPreventiva && (
          <div className="alerta-preventiva-painel">
            <div>
              <strong>⚠ Atenção: manutenção preventiva necessária</strong>
              <p>
                Este veículo atingiu {formatarKm(veiculo.quilometragem)} (limite de
                revisão: {formatarKm(veiculo.km_proxima_revisao)}).
              </p>
            </div>
            <button
              type="button"
              className="btn-perigo"
              onClick={abrirNovaManutencao}
            >
              Registrar preventiva
            </button>
          </div>
        )}

        {/* Resumo do veículo selecionado */}
        <div className="resumo-veiculo">
          <div className="mini-card">
            <span className="rotulo">Quilometragem</span>
            <strong>{formatarKm(veiculo.quilometragem)}</strong>
          </div>
          <div className="mini-card">
            <span className="rotulo">Próxima revisão</span>
            <strong>{formatarKm(veiculo.km_proxima_revisao)}</strong>
          </div>
          <div className="mini-card">
            <span className="rotulo">Gasto acumulado</span>
            <strong>{formatarMoeda(gastoVeiculo)}</strong>
          </div>
        </div>

        {/* Card FIPE */}
        {fipe && (
          <div className="fipe-box">
            <div>
              <span className="sobretitulo">Tabela FIPE • {fipe.mes_referencia}</span>
              <p className="fipe-modelo">
                {fipe.marca} — {fipe.modelo}
              </p>
            </div>
            <strong className="fipe-valor">{fipe.valor_fipe}</strong>
          </div>
        )}

        {/* Formulário de edição do veículo */}
        {editandoVeiculo && (
          <form className="subform" onSubmit={handleSalvarEdicaoVeiculo}>
            <h3>Editar dados do veículo</h3>
            <div className="form-grid">
              <label className="campo">
                <span>Descrição</span>
                <input
                  value={editDescricao}
                  onChange={(e) => setEditDescricao(e.target.value)}
                  required
                />
              </label>
              <label className="campo">
                <span>Km atual</span>
                <input
                  type="number"
                  min={0}
                  step="any"
                  value={editKm}
                  onChange={(e) => setEditKm(e.target.value)}
                  required
                />
              </label>
              <label className="campo">
                <span>Km próxima revisão</span>
                <input
                  type="number"
                  min={1}
                  step="any"
                  value={editProxRevisao}
                  onChange={(e) => setEditProxRevisao(e.target.value)}
                  required
                />
              </label>
              <label className="campo">
                <span>Status</span>
                <select
                  value={editStatus}
                  onChange={(e) => setEditStatus(e.target.value as StatusVeiculo)}
                >
                  <option value="disponivel">Disponível</option>
                  <option value="em_viagem">Em viagem</option>
                  <option value="revisao_necessaria">Revisão necessária</option>
                  <option value="em_manutencao">Em manutenção</option>
                </select>
              </label>
            </div>
            <div className="form-rodape">
              <button type="submit" className="btn-primario">
                Salvar alterações
              </button>
            </div>
          </form>
        )}

        {/* Cabeçalho do histórico de manutenções */}
        <div className="subsecao-cabecalho">
          <div>
            <h3>Histórico de manutenções ({manutencoes.length})</h3>
            <p>Manutenções em aberto alteram automaticamente o status do veículo.</p>
          </div>
          <button
            type="button"
            className="btn-primario"
            onClick={alternarNovaManutencao}
          >
            {mostrarFormManut ? 'Fechar' : '+ Nova manutenção'}
          </button>
        </div>

        {/* Formulário de cadastro / edição de manutenção */}
        {mostrarFormManut && (
          <form className="subform" onSubmit={handleSalvarManutencao}>
            <h3>
              {idManutEditando === null ? 'Nova manutenção' : 'Editar manutenção'}
            </h3>
            <div className="form-grid">
              <label className="campo">
                <span>Tipo</span>
                <select
                  value={tipo}
                  onChange={(e) => setTipo(e.target.value as TipoManutencao)}
                >
                  <option value="preventiva">Preventiva</option>
                  <option value="corretiva">Corretiva</option>
                </select>
              </label>

              <label className="campo">
                <span>Categoria</span>
                <select
                  value={categoria}
                  onChange={(e) => setCategoria(e.target.value as CategoriaManutencao)}
                >
                  {CATEGORIAS_MANUTENCAO.map((cat) => (
                    <option key={cat.valor} value={cat.valor}>
                      {cat.rotulo}
                    </option>
                  ))}
                </select>
              </label>

              <label className="campo campo-largo">
                <span>Descrição do serviço</span>
                <input
                  placeholder="Ex: Troca de óleo 5W30 e filtro"
                  value={descricao}
                  onChange={(e) => setDescricao(e.target.value)}
                  minLength={3}
                  required
                />
              </label>

              <label className="campo">
                <span>Data</span>
                <input
                  type="date"
                  value={dataManutencao}
                  onChange={(e) => setDataManutencao(e.target.value)}
                  required
                />
              </label>

              <label className="campo">
                <span>Km realizada</span>
                <input
                  type="number"
                  min={0}
                  step="any"
                  value={kmRealizada}
                  onChange={(e) => setKmRealizada(e.target.value)}
                  required
                />
              </label>

              <label className="campo">
                <span>Custo (R$)</span>
                <input
                  type="number"
                  min={0}
                  step="0.01"
                  placeholder="0.00"
                  value={custo}
                  onChange={(e) => setCusto(e.target.value)}
                  required
                />
              </label>

              <label className="campo-check">
                <input
                  type="checkbox"
                  checked={concluida}
                  onChange={(e) => setConcluida(e.target.checked)}
                />
                <span>Já concluída (libera veículo e atualiza revisão preventiva)</span>
              </label>
            </div>

            <div className="form-rodape">
              <button type="submit" className="btn-primario">
                {idManutEditando === null
                  ? 'Registrar manutenção'
                  : 'Salvar alterações'}
              </button>
            </div>
          </form>
        )}

        {/* Lista de manutenções */}
        {carregando ? (
          <div className="estado carregando">Carregando manutenções...</div>
        ) : manutencoes.length === 0 ? (
          <div className="estado">
            Nenhuma manutenção registrada para este veículo ainda.
          </div>
        ) : (
          <ul className="lista-manutencoes">
            {manutencoes.map((m) => (
              <li key={m.id} className="manut-item">
                <span className={`indicador ${m.concluida ? 'feito' : ''}`}>
                  {m.concluida ? '✓' : '•'}
                </span>

                <div className="veiculo-info">
                  <span className="veiculo-titulo">{m.descricao}</span>
                  <span className="veiculo-subtitulo">
                    {formatarData(m.data_manutencao)} • {m.tipo} (
                    {ROTULO_CATEGORIA_MANUTENCAO[m.categoria] ?? m.categoria}) •{' '}
                    {formatarKm(m.km_realizada)} •{' '}
                    <strong>{formatarMoeda(m.custo)}</strong>
                  </span>
                </div>

                <div className="acoes-item">
                  <span className={`etiqueta ${m.concluida ? 'concluida' : 'pendente'}`}>
                    {m.concluida ? 'Concluída' : 'Em aberto'}
                  </span>
                  {!m.concluida && (
                    <button
                      type="button"
                      className="btn-sucesso"
                      onClick={() => handleConcluirManutencao(m.id)}
                    >
                      Concluir
                    </button>
                  )}
                  <button
                    type="button"
                    className="btn-secundario btn-pequeno"
                    onClick={() => abrirEdicaoManutencao(m)}
                  >
                    Editar
                  </button>
                  <button
                    type="button"
                    className="btn-perigo-sutil"
                    onClick={() => handleExcluirManutencao(m.id)}
                  >
                    Excluir
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
