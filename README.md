# Gestor de Frota

Aplicação web para cadastro de **veículos** de uma empresa e registro das **manutenções** realizadas e seus custos, com consulta do valor de referência na **tabela FIPE**.

- **Backend:** API REST com [FastAPI](https://fastapi.tiangolo.com/) e [SQLModel](https://sqlmodel.tiangolo.com/), persistência em SQLite.
- **Frontend:** [React](https://react.dev/) + [Vite](https://vite.dev/) + TypeScript, com gráfico feito em [Recharts](https://recharts.org/).

Projeto desenvolvido como **Trabalho Final** da disciplina de **Programação Avançada (turma 2026.2)** do curso de **Bacharelado em Engenharia Mecatrônica** do **IFCE – Campus Fortaleza** (proposta 20 – Gestão de frota de veículos).

---

## Como executar

A aplicação tem duas partes que rodam ao mesmo tempo, cada uma em um terminal:

| Parte    | Pasta       | Endereço              |
| -------- | ----------- | --------------------- |
| Backend  | `backend/`  | http://127.0.0.1:8000 |
| Frontend | `frontend/` | http://localhost:5173 |

### Pré-requisitos

- [Python](https://www.python.org/downloads/) **3.12** ou superior
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (recomendado) **ou** `pip`
- [Node.js](https://nodejs.org/) **20** ou superior (com `npm`)

## Executando com Docker

O projeto utiliza dois contêineres independentes: **Backend (FastAPI + SQLite)** na porta `8000` e **Frontend (React + Nginx)** na porta `5173`.

### Pré-requisitos

- [Docker](https://www.docker.com/) instalado e em execução (Docker Engine no Linux ou Docker Desktop no Windows).

### Opção A: Executando tudo com Docker Compose (Recomendado)

Na raiz do projeto, execute:

```bash
docker compose up -d --build
```

Com os contêineres no ar, acesse:

| Recurso                           | URL                         |
| --------------------------------- | --------------------------- |
| Interface Web (Frontend)          | http://localhost:5173       |
| API (Backend)                     | http://localhost:8000       |
| Documentação interativa (Swagger) | http://localhost:8000/docs  |

Comandos úteis no dia a dia:

```bash
# Popular o banco SQLite dentro do contêiner do backend (opcional)
docker compose exec backend python seed.py

# Acompanhar os logs dos contêineres
docker compose logs -f

# Parar e remover os contêineres
docker compose down
```

### Opção B: Executando os contêineres manualmente (Docker CLI)

Caso prefira construir e rodar cada imagem separadamente a partir da raiz do projeto:

```bash
# 1. Build e execução do Backend (contexto na raiz para acessar pyproject.toml)
docker build -f backend/Dockerfile -t gestor-frota-api:1.0 .
docker run -d --name api-fastapi -p 8000:8000 gestor-frota-api:1.0

# 2. Build e execução do Frontend (multi-stage: build com Node 22 + Nginx)
docker build -t gestor-frota-web:1.0 ./frontend
docker run -d --name web-react -p 5173:80 gestor-frota-web:1.0
```

Para parar e remover os contêineres criados manualmente:

```bash
docker stop api-fastapi web-react
docker rm api-fastapi web-react
```

---


### 1. Backend

#### Opção 1: usando `uv` (recomendado)

```bash
# Na raiz do projeto: instala as dependências (cria o ambiente virtual .venv)
uv sync

# Entra na pasta do backend e inicia o servidor com recarregamento automático
cd backend
uv run fastapi dev main.py
```

#### Opção 2: usando `pip` e `venv`

```bash
# Na raiz do projeto: cria e ativa o ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

# Instala as dependências
pip install "fastapi[standard]" sqlmodel httpx

# Entra na pasta do backend e inicia o servidor
cd backend
fastapi dev main.py
```

> **Importante:** o servidor precisa ser iniciado **de dentro da pasta `backend/`**, porque os módulos são importados a partir dela (`from database import ...`).

#### Acessando a API

| Recurso                           | URL                         |
| --------------------------------- | --------------------------- |
| API                               | http://127.0.0.1:8000       |
| Documentação interativa (Swagger) | http://127.0.0.1:8000/docs  |
| Documentação alternativa (ReDoc)  | http://127.0.0.1:8000/redoc |

### 2. Frontend

Em **outro terminal**, com o backend já rodando:

```bash
cd frontend

# Instala as dependências (cria a pasta node_modules)
npm install

# Inicia o servidor de desenvolvimento do Vite
npm run dev
```

Depois, abra http://localhost:5173 no navegador.

O frontend acessa a API em `http://localhost:8000` (constante `API_URL` em `frontend/src/api.ts`). O backend libera essa origem pelo `CORSMiddleware` configurado em `backend/main.py`.

### Banco de dados (`frota.db`)

A aplicação usa um banco SQLite no arquivo `backend/frota.db`. Ele **não é versionado** (está no `.gitignore`); basta iniciar o servidor uma vez, pois na inicialização `criar_db_tabelas()` cria o arquivo e todas as tabelas.

Para popular o banco com uma frota inicial de veículos (carros, motos e caminhões com códigos FIPE válidos) e manutenções de exemplo, execute:

```bash
cd backend
uv run python seed.py
```

> **Atenção:** `criar_db_tabelas()` só cria tabelas que ainda não existem e **não altera** tabelas existentes. Se você mudou os modelos e já tinha um `frota.db` antigo, apague o arquivo e reinicie o servidor:
>
> ```bash
> rm backend/frota.db       # Linux/macOS
> # del backend\frota.db    # Windows
> ```
>
> Isso apaga todos os dados cadastrados.

---


## Estrutura do projeto

```
gestor-frota/
├── .dockerignore            # Arquivos ignorados no build das imagens Docker
├── .gitignore               # Arquivos ignorados pelo Git (.venv, node_modules, *.db...)
├── .python-version          # Versão do Python usada no projeto (3.12)
├── docker-compose.yml       # Orquestração dos contêineres de backend e frontend
├── pyproject.toml           # Metadados e dependências do backend (uv)
├── uv.lock                  # Trava de versões das dependências Python
├── README.md                # Documentação do projeto
├── backend/
│   ├── Dockerfile           # Imagem Docker do backend (Python 3.12 + uv + Uvicorn)
│   ├── main.py              # Ponto de entrada: cria a aplicação, CORS e registra as rotas
│   ├── database.py          # Conexão com o SQLite e dependência de sessão (SessionDep)
│   ├── models.py            # Tabelas e esquemas de validação (SQLModel)
│   ├── seed.py              # Script opcional para popular o banco com dados de exemplo
│   ├── frota.db             # Banco SQLite (gerado na inicialização, não versionado)
│   └── modules/
│       ├── veiculo/
│       │   └── routes.py    # CRUD de veículos e consulta à API FIPE
│       └── manutencao/
│           └── routes.py    # CRUD de manutenções e regras de status do veículo
└── frontend/
    ├── Dockerfile           # Imagem Docker multi-stage (Node 22 + Nginx)
    ├── index.html           # Página HTML raiz
    ├── package.json         # Dependências e scripts do frontend (React, Recharts, Vite)
    ├── package-lock.json    # Trava de versões das dependências Node
    ├── vite.config.ts       # Configuração do Vite
    ├── tsconfig.json        # Configuração do TypeScript
    └── src/
        ├── main.tsx         # Ponto de entrada: monta o <App /> na página
        ├── App.tsx          # Componente principal: menu lateral, estados e carga de dados
        ├── App.css          # Estilos da aplicação
        ├── api.ts           # Funções que chamam a API (fetch)
        ├── types/
        │   └── frota.ts     # Tipos TypeScript equivalentes aos modelos do backend
        └── components/
            ├── Dashboard.tsx          # Visão geral: resumo, alertas e gráficos
            ├── VeiculoCard.tsx        # Card da lista de veículos (com alerta preventivo)
            ├── PainelManutencoes.tsx  # Detalhes do veículo, FIPE e manutenções
            ├── TelaManutencoes.tsx    # Visão geral de todas as manutenções da frota
            └── ModalNovoVeiculo.tsx   # Modal para cadastro de novo veículo
```

Em `models.py`, cada entidade é separada em camadas: **Base** (campos e validações), **Create** (dados para cadastro), **Update** (todos os campos opcionais, para atualização parcial) e a **tabela** (`table=True`).

---

## Modelagem

Relacionamento **1:N**: um veículo possui várias manutenções (`manutencao.veiculo_id` → `veiculo.id`).

### Tabela `veiculo`

| Campo                | Tipo  | Observação                                                       |
| -------------------- | ----- | ---------------------------------------------------------------- |
| `placa`              | str   | única; 7 a 8 caracteres; salva em maiúsculas                     |
| `descricao`          | str   | mínimo de 2 caracteres                                           |
| `tipo`               | str   | `cars`, `trucks` ou `motorcycles` (usado na API FIPE)            |
| `codigo_fipe`        | str   | ex.: `005340-6`                                                  |
| `ano_fipe`           | str   | código do ano; ex.: `2015-3`                                     |
| `quilometragem`      | float | não negativa                                                     |
| `km_proxima_revisao` | float | maior que zero; padrão `10000`                                   |
| `status`             | str   | `disponivel`, `em_viagem`, `revisao_necessaria`, `em_manutencao` |

### Tabela `manutencao`

| Campo             | Tipo  | Observação                                                                                                                    |
| ----------------- | ----- | ----------------------------------------------------------------------------------------------------------------------------- |
| `tipo`            | str   | `preventiva` ou `corretiva`                                                                                                   |
| `categoria`       | str   | `oleo_e_filtros`, `pneus`, `alinhamento`, `freios`, `correias_e_motor`, `arrefecimento`, `suspensao`, `eletrica` ou `outros` |
| `descricao`       | str   | serviço realizado; mínimo de 3 caracteres                                                                                     |
| `data_manutencao` | date  | padrão: data de hoje                                                                                                          |
| `km_realizada`    | float | não negativa                                                                                                                  |
| `custo`           | float | em reais; não negativo                                                                                                        |
| `concluida`       | bool  | padrão `false`                                                                                                                |
| `veiculo_id`      | int   | FK → `veiculo`                                                                                                                |

### Regras de negócio

- Ao registrar uma manutenção **não concluída**, o veículo passa para `em_manutencao`.
- Quando uma manutenção é **concluída**, o veículo volta para `disponivel`. Se ela for **preventiva**, a próxima revisão é recalculada para `km_realizada + 10000`.

---

## Endpoints

### Veículos (`/veiculos`)

| Método   | Rota                          | Descrição                                   |
| -------- | ----------------------------- | ------------------------------------------- |
| `POST`   | `/veiculos/`                  | Cadastra um veículo                         |
| `GET`    | `/veiculos/`                  | Lista os veículos                           |
| `GET`    | `/veiculos/{veiculo_id}`      | Busca um veículo pelo Id                    |
| `PUT`    | `/veiculos/{veiculo_id}`      | Atualiza parcialmente um veículo            |
| `DELETE` | `/veiculos/{veiculo_id}`      | Remove um veículo                           |
| `GET`    | `/veiculos/{veiculo_id}/fipe` | Consulta o valor do veículo na tabela FIPE  |

### Manutenções (`/manutencoes`)

| Método   | Rota                            | Descrição                                               |
| -------- | ------------------------------- | ------------------------------------------------------- |
| `POST`   | `/manutencoes/`                 | Registra uma manutenção                                 |
| `GET`    | `/manutencoes/`                 | Lista manutenções (filtro opcional `?veiculo_id=`)      |
| `PUT`    | `/manutencoes/{manutencao_id}`  | Atualiza parcialmente / conclui uma manutenção          |
| `DELETE` | `/manutencoes/{manutencao_id}`  | Remove uma manutenção                                   |

### Consulta FIPE (API externa)

O frontend chama `GET /veiculos/{veiculo_id}/fipe`. O backend usa o `tipo`, o `codigo_fipe` e o `ano_fipe` do veículo para consultar a [API FIPE da Parallelum](https://deividfortuna.github.io/fipe/v2/) com `httpx.AsyncClient`:

```
GET https://fipe.parallelum.com.br/api/v2/{tipo}/{codigo_fipe}/years/{ano_fipe}
```

e devolve somente os campos de interesse: `marca`, `modelo`, `valor_fipe` e `mes_referencia`. A consulta é feita apenas quando o usuário clica em **Ver FIPE** (a API gratuita permite 500 consultas por dia).

Possíveis erros:

| Status | Quando acontece                                                        |
| ------ | ---------------------------------------------------------------------- |
| `404`  | Veículo não encontrado, ou código FIPE/ano inexistente na tabela FIPE  |
| `502`  | A API FIPE está inacessível, demorou mais de 8 segundos ou deu erro    |

### Exemplos de requisição

Cadastrar um veículo:

```bash
curl -X POST http://127.0.0.1:8000/veiculos/ \
  -H "Content-Type: application/json" \
  -d '{"placa": "ABC1D23", "descricao": "Picape do setor de manutenção", "tipo": "cars", "codigo_fipe": "005340-6", "ano_fipe": "2015-3", "quilometragem": 85000, "km_proxima_revisao": 90000}'
```

Registrar uma manutenção:

```bash
curl -X POST http://127.0.0.1:8000/manutencoes/ \
  -H "Content-Type: application/json" \
  -d '{"veiculo_id": 1, "tipo": "preventiva", "categoria": "oleo_e_filtros", "descricao": "Troca de óleo e filtro", "km_realizada": 85000, "custo": 350.0}'
```

Consultar o valor FIPE:

```bash
curl http://127.0.0.1:8000/veiculos/1/fipe
```

---

## Funcionalidades do frontend

- **Menu lateral** com navegação entre *Visão Geral*, *Veículos* e *Manutenções* (sem depender de biblioteca extra de rotas).
- **Visão Geral (`Dashboard`):** cards de métricas, **alertas de manutenção preventiva** (veículos com `quilometragem >= km_proxima_revisao`), **gráfico de barras** de custo total por veículo e gráfico de distribuição por status.
- **Veículos:** busca por placa/modelo, filtro por todos os status, alerta visual de manutenção preventiva nos cards, cadastro em modal, edição e exclusão.
- **Detalhes do veículo (`PainelManutencoes`):** botão **Ver FIPE** (exibindo marca, modelo, valor e mês de referência), alerta de revisão preventiva com atalho para registro, e CRUD completo de manutenções (cadastrar, editar, concluir e excluir).
- **Manutenções (`TelaManutencoes`):** tabela geral com filtros por situação e por tipo.
- Tratamento e exibição de mensagens de erro vindas da API (ex.: placa repetida, código FIPE inexistente).

---

## Conceitos abordados

- Criação de APIs REST com FastAPI
- Modelagem de dados e ORM com SQLModel
- Validação de dados com Pydantic (`Field`, `min_length`, `ge`, `gt`, `Enum`)
- Injeção de dependências (sessão do banco de dados)
- Relacionamento 1:N entre tabelas (um veículo possui várias manutenções)
- Atualização parcial com `model_dump(exclude_unset=True)`
- Tratamento de erros com `HTTPException`
- Consumo de API externa com `httpx.AsyncClient` e `async`/`await`
- CORS para integração entre frontend e backend
- Componentes, props e estado (`useState`, `useEffect`) no React
- Requisições HTTP com `fetch` no frontend
- Gráficos com Recharts
- Containerização com Docker (build *multi-stage* com Nginx) e Docker Compose
