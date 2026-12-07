import random
import httpx
from sqlmodel import Session, select
from database import engine, criar_db_tabelas
from models import (
    Veiculo,
    Manutencao,
    TipoVeiculo,
    StatusVeiculo,
    TipoManutencao,
)

FIPE_BASE = "https://fipe.parallelum.com.br/api/v2"

# Definição dos 28 alvos:
# (grupo, tipo, marca_busca, palavras_modelo, ano_minimo, placa, km_atual, km_prox_revisao, status)
ALVOS_FROTA = [
    # --- 8 PICKUPS / CAMIONETES (>= 2015: Toyota, VW, Fiat) ---
    ("Pickup", TipoVeiculo.CARRO, "toyota", ["hilux"], 2015, "PCK1A01", 68400.0, 70000.0, StatusVeiculo.DISPONIVEL),
    ("Pickup", TipoVeiculo.CARRO, "toyota", ["hilux"], 2015, "PCK1A02", 92100.0, 90000.0, StatusVeiculo.REVISAO_NECESSARIA),
    ("Pickup", TipoVeiculo.CARRO, "vw", ["amarok"], 2015, "PCK2B03", 84500.0, 90000.0, StatusVeiculo.DISPONIVEL),
    ("Pickup", TipoVeiculo.CARRO, "vw", ["saveiro"], 2015, "PCK2B04", 51200.0, 60000.0, StatusVeiculo.EM_VIAGEM),
    ("Pickup", TipoVeiculo.CARRO, "vw", ["saveiro"], 2015, "PCK2B05", 73900.0, 80000.0, StatusVeiculo.EM_MANUTENCAO),
    ("Pickup", TipoVeiculo.CARRO, "fiat", ["strada"], 2015, "BRA2E19", 15400.0, 20000.0, StatusVeiculo.DISPONIVEL),
    ("Pickup", TipoVeiculo.CARRO, "fiat", ["strada"], 2015, "PCK3C07", 44800.0, 50000.0, StatusVeiculo.DISPONIVEL),
    ("Pickup", TipoVeiculo.CARRO, "fiat", ["toro"], 2015, "PCK3C08", 36200.0, 40000.0, StatusVeiculo.EM_VIAGEM),

    # --- 8 HATCHBACKS (>= 2015: Renault, Fiat) ---
    ("Hatch", TipoVeiculo.CARRO, "renault", ["kwid"], 2015, "HTC1D09", 22400.0, 30000.0, StatusVeiculo.DISPONIVEL),
    ("Hatch", TipoVeiculo.CARRO, "renault", ["kwid"], 2015, "HTC1D10", 39800.0, 40000.0, StatusVeiculo.REVISAO_NECESSARIA),
    ("Hatch", TipoVeiculo.CARRO, "renault", ["sandero"], 2015, "HTC1D11", 64100.0, 70000.0, StatusVeiculo.DISPONIVEL),
    ("Hatch", TipoVeiculo.CARRO, "renault", ["sandero"], 2015, "HTC1D12", 81300.0, 90000.0, StatusVeiculo.EM_MANUTENCAO),
    ("Hatch", TipoVeiculo.CARRO, "fiat", ["argo"], 2015, "HTC2E13", 19500.0, 20000.0, StatusVeiculo.DISPONIVEL),
    ("Hatch", TipoVeiculo.CARRO, "fiat", ["argo"], 2015, "HTC2E14", 31700.0, 40000.0, StatusVeiculo.EM_VIAGEM),
    ("Hatch", TipoVeiculo.CARRO, "fiat", ["mobi"], 2015, "HTC2E15", 27900.0, 30000.0, StatusVeiculo.DISPONIVEL),
    ("Hatch", TipoVeiculo.CARRO, "fiat", ["uno"], 2015, "HTC2E16", 58600.0, 60000.0, StatusVeiculo.DISPONIVEL),

    # --- 8 MOTOS (>= 2015: Honda Titan/Bros, Yamaha Factor/Crosser) ---
    ("Moto", TipoVeiculo.MOTO, "honda", ["titan"], 2015, "MOT1F17", 18400.0, 20000.0, StatusVeiculo.DISPONIVEL),
    ("Moto", TipoVeiculo.MOTO, "honda", ["titan"], 2015, "MOT1F18", 29700.0, 30000.0, StatusVeiculo.EM_VIAGEM),
    ("Moto", TipoVeiculo.MOTO, "honda", ["bros"], 2015, "MOT1F19", 21500.0, 25000.0, StatusVeiculo.DISPONIVEL),
    ("Moto", TipoVeiculo.MOTO, "honda", ["bros"], 2015, "MOT1F20", 34900.0, 35000.0, StatusVeiculo.EM_MANUTENCAO),
    ("Moto", TipoVeiculo.MOTO, "yamaha", ["factor"], 2015, "MOT2G21", 14200.0, 15000.0, StatusVeiculo.DISPONIVEL),
    ("Moto", TipoVeiculo.MOTO, "yamaha", ["factor"], 2015, "MOT2G22", 26800.0, 30000.0, StatusVeiculo.EM_VIAGEM),
    ("Moto", TipoVeiculo.MOTO, "yamaha", ["crosser"], 2015, "MOT2G23", 16900.0, 20000.0, StatusVeiculo.DISPONIVEL),
    ("Moto", TipoVeiculo.MOTO, "yamaha", ["crosser"], 2015, "MOT2G24", 30200.0, 30000.0, StatusVeiculo.REVISAO_NECESSARIA),

    # --- 4 CAMINHÕES COMUNS (>= 2010) ---
    ("Caminhão", TipoVeiculo.CAMINHAO, "mercedes", ["accelo"], 2010, "CAM1H25", 142000.0, 150000.0, StatusVeiculo.DISPONIVEL),
    ("Caminhão", TipoVeiculo.CAMINHAO, "mercedes", ["atego"], 2010, "CAM1H26", 198500.0, 200000.0, StatusVeiculo.EM_VIAGEM),
    ("Caminhão", TipoVeiculo.CAMINHAO, "volkswagen", ["delivery"], 2010, "CAM2I27", 115400.0, 120000.0, StatusVeiculo.DISPONIVEL),
    ("Caminhão", TipoVeiculo.CAMINHAO, "ford", ["cargo"], 2010, "CAM3J28", 176800.0, 180000.0, StatusVeiculo.EM_MANUTENCAO),
]

# Manutenções de exemplo vinculadas (categorias exatas do enum do models.py)
MANUTENCOES_SEED = [
    {
        "placa": "BRA2E19",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo_e_filtros",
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
    {
        "placa": "PCK1A01",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo_e_filtros",
        "descricao": "Revisão 60.000 km: troca de óleo diesel, filtro separador e alinhamento",
        "data_manutencao": "2026-10-10",
        "km_realizada": 60000.0,
        "custo": 1490.00,
        "concluida": True,
    },
    {
        "placa": "PCK2B03",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "pneus",
        "descricao": "Troca de 4 pneus ATR 245/70 R16 e balanceamento",
        "data_manutencao": "2026-11-18",
        "km_realizada": 82000.0,
        "custo": 3680.00,
        "concluida": True,
    },
    {
        "placa": "PCK2B05",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "suspensao",
        "descricao": "Troca de amortecedores dianteiros, pivôs e buchas da bandeja",
        "data_manutencao": "2026-12-05",
        "km_realizada": 73900.0,
        "custo": 1750.00,
        "concluida": False,
    },
    {
        "placa": "HTC1D11",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "correias_e_motor",
        "descricao": "Substituição do kit correia dentada, tensor e bomba d'água",
        "data_manutencao": "2026-10-25",
        "km_realizada": 60000.0,
        "custo": 1120.00,
        "concluida": True,
    },
    {
        "placa": "HTC1D12",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "arrefecimento",
        "descricao": "Troca do radiador, válvula termostática e aditivo orgânico",
        "data_manutencao": "2026-12-06",
        "km_realizada": 81300.0,
        "custo": 980.00,
        "concluida": False,
    },
    {
        "placa": "HTC2E13",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "alinhamento",
        "descricao": "Alinhamento 3D, balanceamento e rodízio de pneus",
        "data_manutencao": "2026-11-14",
        "km_realizada": 18000.0,
        "custo": 190.00,
        "concluida": True,
    },
    {
        "placa": "MOT1F17",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo_e_filtros",
        "descricao": "Troca de óleo 10W30, limpeza de centrífugo e regulagem de válvulas",
        "data_manutencao": "2026-11-21",
        "km_realizada": 18000.0,
        "custo": 110.00,
        "concluida": True,
    },
    {
        "placa": "MOT1F20",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "outros",
        "descricao": "Substituição do kit relação completo e retentores da bengala",
        "data_manutencao": "2026-12-06",
        "km_realizada": 34900.0,
        "custo": 430.00,
        "concluida": False,
    },
    {
        "placa": "MOT2G23",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "freios",
        "descricao": "Troca de pastilha de freio dianteira e lona traseira",
        "data_manutencao": "2026-11-08",
        "km_realizada": 15000.0,
        "custo": 165.00,
        "concluida": True,
    },
    {
        "placa": "CAM1H25",
        "tipo": TipoManutencao.PREVENTIVA,
        "categoria": "oleo_e_filtros",
        "descricao": "Revisão pesada 140.000 km: óleo do motor, câmbio, diferencial e filtros",
        "data_manutencao": "2026-11-12",
        "km_realizada": 140000.0,
        "custo": 3450.00,
        "concluida": True,
    },
    {
        "placa": "CAM3J28",
        "tipo": TipoManutencao.CORRETIVA,
        "categoria": "eletrica",
        "descricao": "Reparo no módulo de injeção eletrônica e chicote do motor",
        "data_manutencao": "2026-12-05",
        "km_realizada": 176800.0,
        "custo": 4200.00,
        "concluida": False,
    },
]


def buscar_veiculos_fipe_reais() -> list[dict]:
    random.seed(42)  # Mantém escolhas reproduzíveis
    cache_marcas: dict[str, list[dict]] = {}
    cache_modelos: dict[tuple[str, str], list[dict]] = {}
    usados_por_grupo: dict[str, set[str]] = {}
    veiculos_prontos: list[dict] = []

    with httpx.Client(timeout=20.0) as client:
        for (
            grupo,
            tipo,
            marca_busca,
            palavras_modelo,
            ano_minimo,
            placa,
            km,
            km_rev,
            status,
        ) in ALVOS_FROTA:
            # 1. Busca todas as marcas do tipo (cars, motorcycles, trucks)
            if tipo.value not in cache_marcas:
                resp = client.get(f"{FIPE_BASE}/{tipo.value}/brands")
                resp.raise_for_status()
                cache_marcas[tipo.value] = resp.json()

            marca = next(
                (
                    m
                    for m in cache_marcas[tipo.value]
                    if marca_busca in m["name"].lower()
                ),
                None,
            )
            if not marca:
                raise RuntimeError(f"Marca '{marca_busca}' não encontrada para {tipo.value}")

            brand_id = marca["code"]

            # 2. Busca modelos da marca e filtra pelas palavras-chave
            chave_modelo = (tipo.value, brand_id)
            if chave_modelo not in cache_modelos:
                resp_m = client.get(f"{FIPE_BASE}/{tipo.value}/brands/{brand_id}/models")
                resp_m.raise_for_status()
                cache_modelos[chave_modelo] = resp_m.json()

            candidatos = [
                mod
                for mod in cache_modelos[chave_modelo]
                if any(p in mod["name"].lower() for p in palavras_modelo)
            ]
            if not candidatos:
                raise RuntimeError(f"Nenhum modelo encontrado para {palavras_modelo}")

            # 3. Tenta encontrar uma combinação (modelo + ano >= ano_minimo) válida
            encontrado = None
            ano_escolhido = ""
            usados = usados_por_grupo.setdefault(f"{marca_busca}-{palavras_modelo[0]}", set())

            for modelo in candidatos:
                model_id = modelo["code"]
                resp_anos = client.get(
                    f"{FIPE_BASE}/{tipo.value}/brands/{brand_id}/models/{model_id}/years"
                )
                if resp_anos.status_code != 200:
                    continue

                anos_validos = []
                for item_ano in resp_anos.json():
                    try:
                        ano_num = int(item_ano["code"].split("-")[0])
                    except ValueError:
                        continue
                    if ano_minimo <= ano_num < 32000:
                        anos_validos.append(item_ano["code"])

                if not anos_validos:
                    continue

                ano_candidato = random.choice(anos_validos)
                assinatura = f"{model_id}:{ano_candidato}"
                if assinatura in usados and len(candidatos) > 1:
                    continue

                resp_det = client.get(
                    f"{FIPE_BASE}/{tipo.value}/brands/{brand_id}/models/{model_id}/years/{ano_candidato}"
                )
                if resp_det.status_code != 200:
                    continue

                detalhe = resp_det.json()
                usados.add(assinatura)
                encontrado = detalhe
                ano_escolhido = ano_candidato
                break

            if not encontrado:
                raise RuntimeError(
                    f"Não foi possível encontrar ano >= {ano_minimo} para {marca_busca} {palavras_modelo}"
                )

            ano_num_str = ano_escolhido.split("-")[0]
            veiculos_prontos.append(
                {
                    "placa": placa,
                    "descricao": f"{encontrado['brand']} {encontrado['model']} ({ano_num_str})",
                    "tipo": tipo,
                    "codigo_fipe": encontrado["codeFipe"].strip(),
                    "ano_fipe": ano_escolhido,
                    "quilometragem": km,
                    "km_proxima_revisao": km_rev,
                    "status": status,
                }
            )
            print(
                f"[{grupo:8}] {placa} -> {encontrado['brand']} {encontrado['model']} "
                f"| Ano: {ano_num_str} | FIPE: {encontrado['codeFipe'].strip()} ({ano_escolhido})"
            )

    return veiculos_prontos


def popular_banco() -> None:
    print("Consultando API FIPE para montar frota com 28 veículos reais...\n")
    veiculos_seed = buscar_veiculos_fipe_reais()

    criar_db_tabelas()
    placas_validas = {v["placa"].upper() for v in veiculos_seed}
    inseridos = 0
    atualizados = 0
    manut_inseridas = 0

    with Session(engine) as session:
        # Remove veículos antigos de testes anteriores que não fazem parte desta frota de 28
        todos_existentes = session.exec(select(Veiculo)).all()
        for v_antigo in todos_existentes:
            if v_antigo.placa.upper() not in placas_validas:
                manuts_antigas = session.exec(
                    select(Manutencao).where(Manutencao.veiculo_id == v_antigo.id)
                ).all()
                for m in manuts_antigas:
                    session.delete(m)
                session.delete(v_antigo)
        session.flush()

        mapa_veiculos: dict[str, Veiculo] = {}

        # Insere ou atualiza os 28 veículos
        for dados in veiculos_seed:
            placa = dados["placa"].upper()
            existente = session.exec(
                select(Veiculo).where(Veiculo.placa == placa)
            ).first()

            if existente:
                existente.descricao = dados["descricao"]
                existente.tipo = dados["tipo"]
                existente.codigo_fipe = dados["codigo_fipe"]
                existente.ano_fipe = dados["ano_fipe"]
                existente.quilometragem = dados["quilometragem"]
                existente.km_proxima_revisao = dados["km_proxima_revisao"]
                existente.status = dados["status"]
                session.add(existente)
                mapa_veiculos[placa] = existente
                atualizados += 1
            else:
                veiculo = Veiculo.model_validate({**dados, "placa": placa})
                session.add(veiculo)
                session.flush()
                mapa_veiculos[placa] = veiculo
                inseridos += 1

        # Insere as manutenções de exemplo (1:N)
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
                continue

            dados_manut = {k: v for k, v in item.items() if k != "placa"}
            dados_manut["veiculo_id"] = veiculo.id
            manutencao = Manutencao.model_validate(dados_manut)

            if not manutencao.concluida:
                veiculo.status = StatusVeiculo.EM_MANUTENCAO

            session.add(manutencao)
            session.add(veiculo)
            manut_inseridas += 1

        session.commit()

    print("\nSeed finalizado!")
    print(f"- Total na frota: {len(veiculos_seed)} veículos ({inseridos} novos, {atualizados} atualizados).")
    print(f"- Manutenções inseridas: {manut_inseridas}.")


if __name__ == "__main__":
    popular_banco()