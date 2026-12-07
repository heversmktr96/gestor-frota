import {
  formatarKm,
  ROTULO_STATUS,
  ROTULO_TIPO_VEICULO,
  type Veiculo,
} from '../types/frota';

interface VeiculoCardProps {
  veiculo: Veiculo;
  selecionado: boolean;
  onSelecionar: (id: number) => void;
}

export default function VeiculoCard({
  veiculo,
  selecionado,
  onSelecionar,
}: VeiculoCardProps) {
  const precisaPreventiva =
    veiculo.status !== 'em_manutencao' &&
    (veiculo.quilometragem >= veiculo.km_proxima_revisao ||
      veiculo.status === 'revisao_necessaria');

  const disponivel = veiculo.status === 'disponivel' && !precisaPreventiva;

  return (
    <li
      className={`veiculo-card ${selecionado ? 'selecionado' : ''}`}
      onClick={() => onSelecionar(veiculo.id)}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onSelecionar(veiculo.id);
        }
      }}
    >
      <div className="veiculo-card-topo">
        <span className={`indicador ${disponivel ? 'feito' : ''}`}>
          {disponivel ? '✓' : '!'}
        </span>

        <div className="veiculo-info">
          <span className="veiculo-titulo">
            {veiculo.placa} • {veiculo.descricao}
          </span>
          <span className="veiculo-subtitulo">
            {ROTULO_TIPO_VEICULO[veiculo.tipo]} • {formatarKm(veiculo.quilometragem)}
          </span>
        </div>

        <span className={`etiqueta ${veiculo.status}`}>
          {ROTULO_STATUS[veiculo.status]}
        </span>
      </div>

      {precisaPreventiva && (
        <div className="alerta-preventiva-card">
          ⚠ Precisa de manutenção preventiva (revisão: {formatarKm(veiculo.km_proxima_revisao)})
        </div>
      )}
    </li>
  );
}
