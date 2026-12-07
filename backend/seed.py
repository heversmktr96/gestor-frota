from sqlmodel import Session, select
from database import engine, criar_db_tabelas
from models import (
    Veiculo,
    Manutencao,
    TipoVeiculo,
    StatusVeiculo,
    TipoManutencao,
)


VEICULOS_SEED = [
    {
        "placa": "BRA2E19",
        "descricao": "Fiat Strada Endurance 1.4 Flex 8V CS",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "001526-1",
        "ano_fipe": "2023-1",
        "quilometragem": 15400.0,
        "km_proxima_revisao": 20000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "ABC1D23",
        "descricao": "VW Amarok Highline CD 2.0 16V TDI 4x4",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "005340-6",
        "ano_fipe": "2015-3",
        "quilometragem": 85200.0,
        "km_proxima_revisao": 90000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "DEF4G56",
        "descricao": "Fiat Fiorino Endurance Evo 1.4 Flex",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "001531-8",
        "ano_fipe": "2022-1",
        "quilometragem": 42300.0,
        "km_proxima_revisao": 50000.0,
        "status": StatusVeiculo.EM_VIAGEM,
    },
    {
        "placa": "GHI7J89",
        "descricao": "Chevrolet Onix Plus LT 1.0 Turbo Flex",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "004501-2",
        "ano_fipe": "2023-1",
        "quilometragem": 28900.0,
        "km_proxima_revisao": 30000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "JKL0M12",
        "descricao": "Toyota Hilux CD SRV 4x4 2.8 TDI Diesel",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "002145-8",
        "ano_fipe": "2022-3",
        "quilometragem": 61500.0,
        "km_proxima_revisao": 60000.0,
        "status": StatusVeiculo.REVISAO_NECESSARIA,
    },
    {
        "placa": "NOP3Q45",
        "descricao": "Renault Master 2.3 dCi Extra Furgao 16V",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "025198-4",
        "ano_fipe": "2021-3",
        "quilometragem": 94100.0,
        "km_proxima_revisao": 100000.0,
        "status": StatusVeiculo.EM_MANUTENCAO,
    },
    {
        "placa": "RST6U78",
        "descricao": "Hyundai HB20 Sense Plus 1.0 Flex 12V",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "015235-8",
        "ano_fipe": "2024-1",
        "quilometragem": 11200.0,
        "km_proxima_revisao": 20000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "VWX9Y01",
        "descricao": "VW Saveiro Robust 1.6 Total Flex 8V",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "005459-3",
        "ano_fipe": "2022-1",
        "quilometragem": 53800.0,
        "km_proxima_revisao": 60000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "ZAB2C34",
        "descricao": "Fiat Toro Freedom 1.3 T270 4x2 Flex",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "001538-5",
        "ano_fipe": "2023-1",
        "quilometragem": 34700.0,
        "km_proxima_revisao": 40000.0,
        "status": StatusVeiculo.EM_VIAGEM,
    },
    {
        "placa": "CDE5F67",
        "descricao": "Ford Ranger XLS 2.2 4x4 CD Diesel",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "003382-0",
        "ano_fipe": "2021-3",
        "quilometragem": 78400.0,
        "km_proxima_revisao": 80000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "FGH8I90",
        "descricao": "Chevrolet S10 Pick-Up LT 2.8 TDI 4x4 CD",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "004395-8",
        "ano_fipe": "2022-3",
        "quilometragem": 49900.0,
        "km_proxima_revisao": 50000.0,
        "status": StatusVeiculo.REVISAO_NECESSARIA,
    },
    {
        "placa": "IJK1L23",
        "descricao": "Renault Kangoo Express 1.6 16V",
        "tipo": TipoVeiculo.CARRO,
        "codigo_fipe": "025122-4",
        "ano_fipe": "2018-1",
        "quilometragem": 112500.0,
        "km_proxima_revisao": 120000.0,
        "status": StatusVeiculo.EM_MANUTENCAO,
    },
    {
        "placa": "LMN4O56",
        "descricao": "Mercedes-Benz Accelo 815 2p (diesel)",
        "tipo": TipoVeiculo.CAMINHAO,
        "codigo_fipe": "509062-8",
        "ano_fipe": "2020-3",
        "quilometragem": 145000.0,
        "km_proxima_revisao": 150000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "OPQ7R89",
        "descricao": "VW Delivery 9.170 4x2 2p (diesel)",
        "tipo": TipoVeiculo.CAMINHAO,
        "codigo_fipe": "515137-6",
        "ano_fipe": "2021-3",
        "quilometragem": 118300.0,
        "km_proxima_revisao": 120000.0,
        "status": StatusVeiculo.EM_VIAGEM,
    },
    {
        "placa": "STU0V12",
        "descricao": "Iveco Daily 35-150 Furgao 3.0 16V",
        "tipo": TipoVeiculo.CAMINHAO,
        "codigo_fipe": "511079-3",
        "ano_fipe": "2022-3",
        "quilometragem": 67200.0,
        "km_proxima_revisao": 70000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "WXY3Z45",
        "descricao": "Mercedes-Benz Atego 1419 4x2 2p (diesel)",
        "tipo": TipoVeiculo.CAMINHAO,
        "codigo_fipe": "509068-7",
        "ano_fipe": "2019-3",
        "quilometragem": 210400.0,
        "km_proxima_revisao": 210000.0,
        "status": StatusVeiculo.REVISAO_NECESSARIA,
    },
    {
        "placa": "PNE6A78",
        "descricao": "Honda NXR 160 Bros ESDD",
        "tipo": TipoVeiculo.MOTO,
        "codigo_fipe": "811131-6",
        "ano_fipe": "2023-1",
        "quilometragem": 18600.0,
        "km_proxima_revisao": 20000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "MOT9B01",
        "descricao": "Honda CG 160 Cargo",
        "tipo": TipoVeiculo.MOTO,
        "codigo_fipe": "811139-1",
        "ano_fipe": "2022-1",
        "quilometragem": 31200.0,
        "km_proxima_revisao": 35000.0,
        "status": StatusVeiculo.EM_VIAGEM,
    },
    {
        "placa": "YMH2C34",
        "descricao": "Yamaha XTZ 150 Crosser Z",
        "tipo": TipoVeiculo.MOTO,
        "codigo_fipe": "827098-8",
        "ano_fipe": "2023-1",
        "quilometragem": 14100.0,
        "km_proxima_revisao": 15000.0,
        "status": StatusVeiculo.DISPONIVEL,
    },
    {
        "placa": "HND5D67",
        "descricao": "Honda Biz 125 ES",
        "tipo": TipoVeiculo.MOTO,
        "codigo_fipe": "811044-1",
        "ano_fipe": "2021-1",
        "quilometragem": 24800.0,
        "km_proxima_revisao": 25000.0,
        "status": StatusVeiculo.EM_MANUTENCAO,
    },
]


# Manutenções vinculadas pela placa do veículo
MANUTENCOES_SEED = [
    # BRA2E19 - Fiat Strada (2 manutenções concluídas)
    {
        "placa": "BRA2E19",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo",
        "descricao": "Troca de óleo 5W30 sintético, filtro de óleo e filtro de ar",
        "data_manutencao": "2026-09-12",
        "km_realizada": 10000.0,
        "custo": 420.00,
        "concluida": True,
    },
    {
        "placa": "BRA2E19",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "freios",
        "descricao": "Substituição de pastilhas de freio dianteiras e fluido DOT 4",
        "data_manutencao": "2026-11-03",
        "km_realizada": 14800.0,
        "custo": 580.00,
        "concluida": True,
    },
    # ABC1D23 - VW Amarok (2 manutenções concluídas)
    {
        "placa": "ABC1D23",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "revisao_geral",
        "descricao": "Revisão dos 80.000 km: filtros de diesel, óleo e alinhamento",
        "data_manutencao": "2026-10-15",
        "km_realizada": 80000.0,
        "custo": 1650.00,
        "concluida": True,
    },
    {
        "placa": "ABC1D23",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "pneus",
        "descricao": "Troca do par de pneus dianteiros ATR 245/70 R16 e balanceamento",
        "data_manutencao": "2026-11-20",
        "km_realizada": 84500.0,
        "custo": 2180.00,
        "concluida": True,
    },
    # GHI7J89 - Chevrolet Onix Plus
    {
        "placa": "GHI7J89",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo",
        "descricao": "Troca de óleo Dexos 1 Gen3 e filtro de cabine",
        "data_manutencao": "2026-08-22",
        "km_realizada": 20000.0,
        "custo": 490.00,
        "concluida": True,
    },
    # JKL0M12 - Toyota Hilux
    {
        "placa": "JKL0M12",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "suspensao",
        "descricao": "Troca de amortecedores dianteiros e buchas da barra estabilizadora",
        "data_manutencao": "2026-10-28",
        "km_realizada": 58900.0,
        "custo": 2450.00,
        "concluida": True,
    },
    # NOP3Q45 - Renault Master (EM MANUTENÇÃO - 1 concluída + 1 em aberto)
    {
        "placa": "NOP3Q45",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo",
        "descricao": "Troca de óleo 15W40 diesel e filtro separador de água",
        "data_manutencao": "2026-09-30",
        "km_realizada": 90000.0,
        "custo": 790.00,
        "concluida": True,
    },
    {
        "placa": "NOP3Q45",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "motor",
        "descricao": "Reparo na bomba injetora e substituição de bicos injetores",
        "data_manutencao": "2026-12-05",
        "km_realizada": 94100.0,
        "custo": 3850.00,
        "concluida": False,
    },
    # VWX9Y01 - VW Saveiro
    {
        "placa": "VWX9Y01",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "revisao_geral",
        "descricao": "Revisão preventiva 50.000 km: velas, cabos, correia dentada e óleo",
        "data_manutencao": "2026-11-10",
        "km_realizada": 50000.0,
        "custo": 1320.00,
        "concluida": True,
    },
    # IJK1L23 - Renault Kangoo (EM MANUTENÇÃO - em aberto)
    {
        "placa": "IJK1L23",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "eletrica",
        "descricao": "Recondicionamento do alternador e troca da bateria 60Ah",
        "data_manutencao": "2026-12-06",
        "km_realizada": 112500.0,
        "custo": 1150.00,
        "concluida": False,
    },
    # LMN4O56 - Mercedes-Benz Accelo 815 (Caminhão)
    {
        "placa": "LMN4O56",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "revisao_geral",
        "descricao": "Revisão pesada 140.000 km: lubrificação de eixo, filtros e freio a ar",
        "data_manutencao": "2026-11-14",
        "km_realizada": 140000.0,
        "custo": 3290.00,
        "concluida": True,
    },
    # STU0V12 - Iveco Daily (Caminhão)
    {
        "placa": "STU0V12",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "freios",
        "descricao": "Troca de discos, pastilhas e lonas de freio traseiras",
        "data_manutencao": "2026-11-25",
        "km_realizada": 66400.0,
        "custo": 1940.00,
        "concluida": True,
    },
    # PNE6A78 - Honda Bros 160 (Moto)
    {
        "placa": "PNE6A78",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo",
        "descricao": "Troca de óleo Mobil 10W30, filtro de ar e lubrificação da relação",
        "data_manutencao": "2026-11-18",
        "km_realizada": 18000.0,
        "custo": 115.00,
        "concluida": True,
    },
    # HND5D67 - Honda Biz 125 (Moto EM MANUTENÇÃO - em aberto)
    {
        "placa": "HND5D67",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "transmissao",
        "descricao": "Troca completa do kit relação (coroa, pinhão e corrente) e pneu traseiro",
        "data_manutencao": "2026-12-06",
        "km_realizada": 24800.0,
        "custo": 410.00,
        "concluida": False,
    },
]


def popular_banco() -> None:
    criar_db_tabelas()
    veiculos_inseridos = 0
    veiculos_ignorados = 0
    manutencoes_inseridas = 0
    manutencoes_ignoradas = 0

    with Session(engine) as session:
        mapa_veiculos: dict[str, Veiculo] = {}

        # 1. Cadastra os veículos sem duplicar placas existentes
        for dados in VEICULOS_SEED:
            placa = dados["placa"].upper()
            existente = session.exec(
                select(Veiculo).where(Veiculo.placa == placa)
            ).first()

            if existente:
                mapa_veiculos[placa] = existente
                veiculos_ignorados += 1
                continue

            veiculo = Veiculo.model_validate({**dados, "placa": placa})
            session.add(veiculo)
            session.flush()  # Garante que veiculo.id seja gerado antes das manutenções
            mapa_veiculos[placa] = veiculo
            veiculos_inseridos += 1

        # 2. Cadastra as manutenções vinculadas (1:N) e aplica a regra de status
        for item in MANUTENCOES_SEED:
            placa = item["placa"].upper()
            veiculo = mapa_veiculos.get(placa)
            if not veiculo or veiculo.id is None:
                continue

            ja_existe = session.exec(
                select(Manutencao).where(
                    Manutencao.veiculo_id == veiculo.id,
                    Manutencao.descricao == item["descricao"],
                )
            ).first()

            if ja_existe:
                manutencoes_ignoradas += 1
                continue

            dados_manut = {k: v for k, v in item.items() if k != "placa"}
            dados_manut["veiculo_id"] = veiculo.id

            manutencao = Manutencao.model_validate(dados_manut)

            # Mantém consistência com a regra de negócio da API
            if not manutencao.concluida:
                veiculo.status = StatusVeiculo.EM_MANUTENCAO
            elif (
                manutencao.concluida
                and manutencao.tipo == TipoManutencao.PREVENTIVA
                and manutencao.km_realizada + 10000 > veiculo.km_proxima_revisao
            ):
                veiculo.km_proxima_revisao = manutencao.km_realizada + 10000

            session.add(manutencao)
            session.add(veiculo)
            manutencoes_inseridas += 1

        session.commit()

    print(
        f"Seed concluído!
"
        f"- Veículos: {veiculos_inseridos} inseridos, {veiculos_ignorados} já existiam.
"
        f"- Manutenções: {manutencoes_inseridas} inseridas, {manutencoes_ignoradas} já existiam."
    )


if __name__ == "__main__":
    popular_banco()
