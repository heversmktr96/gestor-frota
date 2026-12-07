import { useState, type FormEvent } from 'react';
import { cadastrarVeiculo } from '../api';
import type { TipoVeiculo, Veiculo } from '../types/frota';

interface ModalNovoVeiculoProps {
  onFechar: () => void;
  onCadastrado: (veiculo: Veiculo) => Promise<void>;
  onErro: (mensagem: string) => void;
}

export default function ModalNovoVeiculo({
  onFechar,
  onCadastrado,
  onErro,
}: ModalNovoVeiculoProps) {
  const [placa, setPlaca] = useState('');
  const [descricao, setDescricao] = useState('');
  const [tipo, setTipo] = useState<TipoVeiculo>('cars');
  const [codigoFipe, setCodigoFipe] = useState('');
  const [anoFipe, setAnoFipe] = useState('');
  const [quilometragem, setQuilometragem] = useState('0');
  const [kmProximaRevisao, setKmProximaRevisao] = useState('10000');
  const [salvando, setSalvando] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    try {
      onErro('');
      setSalvando(true);
      const novo = await cadastrarVeiculo({
        placa,
        descricao,
        tipo,
        codigo_fipe: codigoFipe,
        ano_fipe: anoFipe,
        quilometragem: Number(quilometragem),
        km_proxima_revisao: Number(kmProximaRevisao),
      });
      await onCadastrado(novo);
      onFechar();
    } catch (err) {
      onErro(err instanceof Error ? err.message : 'Erro ao cadastrar veículo.');
    } finally {
      setSalvando(false);
    }
  }

  return (
    <div className="modal-fundo" onClick={onFechar}>
      <div
        className="modal-caixa"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-modal-veiculo"
      >
        <div className="painel-cabecalho">
          <div>
            <h2 id="titulo-modal-veiculo">Cadastrar novo veículo</h2>
            <p>Informe os dados básicos e o código da tabela FIPE.</p>
          </div>
          <button
            type="button"
            className="btn-secundario"
            onClick={onFechar}
          >
            Fechar
          </button>
        </div>

        <form className="painel-corpo" onSubmit={handleSubmit}>
          <div className="form-grid">
            <label className="campo">
              <span>Placa</span>
              <input
                placeholder="Ex: BRA2E19"
                value={placa}
                onChange={(e) => setPlaca(e.target.value)}
                required
              />
            </label>

            <label className="campo campo-largo">
              <span>Descrição / Modelo</span>
              <input
                placeholder="Ex: Fiat Strada Endurance 1.4"
                value={descricao}
                onChange={(e) => setDescricao(e.target.value)}
                required
              />
            </label>

            <label className="campo">
              <span>Tipo</span>
              <select
                value={tipo}
                onChange={(e) => setTipo(e.target.value as TipoVeiculo)}
              >
                <option value="cars">Carro</option>
                <option value="trucks">Caminhão</option>
                <option value="motorcycles">Moto</option>
              </select>
            </label>

            <label className="campo">
              <span>Código FIPE</span>
              <input
                placeholder="Ex: 001526-1"
                value={codigoFipe}
                onChange={(e) => setCodigoFipe(e.target.value)}
                required
              />
            </label>

            <label className="campo">
              <span>Ano FIPE</span>
              <input
                placeholder="Ex: 2023-1"
                value={anoFipe}
                onChange={(e) => setAnoFipe(e.target.value)}
                required
              />
            </label>

            <label className="campo">
              <span>Km atual</span>
              <input
                type="number"
                min={0}
                step="any"
                value={quilometragem}
                onChange={(e) => setQuilometragem(e.target.value)}
                required
              />
            </label>

            <label className="campo">
              <span>Km próxima revisão</span>
              <input
                type="number"
                min={1}
                step="any"
                value={kmProximaRevisao}
                onChange={(e) => setKmProximaRevisao(e.target.value)}
                required
              />
            </label>
          </div>

          <div className="form-rodape">
            <button
              type="button"
              className="btn-secundario"
              onClick={onFechar}
            >
              Cancelar
            </button>
            <button
              type="submit"
              className="btn-primario"
              disabled={salvando}
            >
              {salvando ? 'Salvando...' : 'Salvar veículo'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
