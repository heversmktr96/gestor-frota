from sqlmodel import Session, select
from database import engine, criar_db_tabelas
from models import Veiculo, TipoVeiculo, StatusVeiculo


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


def popular_veiculos() -> None:
    criar_db_tabelas()
    inseridos = 0
    ignorados = 0

    with Session(engine) as session:
        for dados in VEICULOS_SEED:
            placa = dados["placa"].upper()
            existente = session.exec(
                select(Veiculo).where(Veiculo.placa == placa)
            ).first()

            if existente:
                ignorados += 1
                continue

            veiculo = Veiculo(**{**dados, "placa": placa})
            session.add(veiculo)
            inseridos += 1

        session.commit()

    print(f"Seed concluído: {inseridos} veículos inseridos, {ignorados} já existiam.")


if __name__ == "__main__":
    popular_veiculos()
