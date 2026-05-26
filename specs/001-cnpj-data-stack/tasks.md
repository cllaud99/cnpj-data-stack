# Tasks: CNPJ Data Stack

**Input**: Design documents from `/specs/001-cnpj-data-stack/`
**Prerequisites**: [plan.md](file:///home/pontes/mds/specs/001-cnpj-data-stack/plan.md) (required), [spec.md](file:///home/pontes/mds/specs/001-cnpj-data-stack/spec.md) (required for user stories), [research.md](file:///home/pontes/mds/specs/001-cnpj-data-stack/research.md), [data-model.md](file:///home/pontes/mds/specs/001-cnpj-data-stack/data-model.md)

**Tests**: Testes analíticos nativos (`dbt test`) e de qualidade integrados são obrigatórios para validar a integridade relacional.

**Organization**: As tarefas estão estruturadas rigorosamente em fases, isolando a infraestrutura inicial, a fundação analítica e as histórias de usuários para desenvolvimento independente.

---

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Tarefas paralelizáveis (sem dependência direta de arquivos pendentes).
- **[Story]**: Identificador da User Story correspondente (`[US1]`, `[US2]`, `[US3]`).
- Todas as tarefas possuem caminhos de arquivos exatos e são testáveis de forma autocontida.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Inicialização do repositório, estrutura de pastas analíticas e controle de dependências via UV.

- [x] T001 Criar as pastas do projeto para dbt, orquestrador, BI e bootstrap de dados conforme estrutura definida em [plan.md](file:///home/pontes/mds/specs/001-cnpj-data-stack/plan.md)
- [x] T002 Inicializar o gerenciador de pacotes e dependências Python no arquivo [pyproject.toml](file:///home/pontes/mds/pyproject.toml) usando o `uv`
- [x] T003 [P] Configurar regras básicas de linting e formatadores no arquivo [pyproject.toml](file:///home/pontes/mds/pyproject.toml)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Configuração da infraestrutura básica que serve de alicerce para todas as histórias de usuários (Docker Compose, schemas SQL brutos e profiles de conexão).

**⚠️ CRITICAL**: Nenhuma história de usuário pode ser iniciada antes da conclusão desta fase.

- [x] T004 Criar o arquivo [docker-compose.yml](file:///home/pontes/mds/docker-compose.yml) configurando o PostgreSQL (porta 5432) e o Airflow 3 standalone otimizado para ARM64
- [x] T005 Criar o script DDL de tabelas Raw transacionais da Receita Federal em [bootstrap/init_db.sql](file:///home/pontes/mds/bootstrap/init_db.sql)
- [x] T006 [P] Inicializar as diretivas do projeto dbt em [dbt_project/dbt_project.yml](file:///home/pontes/mds/dbt_project/dbt_project.yml)
- [x] T007 [P] Configurar as credenciais e o caminho do arquivo do DW DuckDB em [dbt_project/profiles.yml](file:///home/pontes/mds/dbt_project/profiles.yml)
- [x] T008 Configurar as importações de pacotes de observabilidade em [dbt_project/packages.yml](file:///home/pontes/mds/dbt_project/packages.yml)

**Checkpoint**: Fundação pronta - a implementação das user stories analíticas pode agora começar.

---

## Phase 3: User Story 1 - Processamento Analítico Real (Priority: P1) 🎯 MVP

**Goal**: Executar o download, leitura streaming inteligente via HTTPFS do DuckDB de arquivos zipados de CNPJ reais e modelar staging/marts no dbt-duckdb.

**Independent Test**: Ativar a ingestão no modo `REAL`, verificar a criação do arquivo `data/warehouse.duckdb` e testar se os modelos dbt staging e marts compilam com sucesso e passam nos testes.

### Implementation for User Story 1

- [x] T009 [US1] Implementar a modelagem de limpeza e tipagem de dados das matrizes em [dbt_project/models/staging/stg_empresas.sql](file:///home/pontes/mds/dbt_project/models/staging/stg_empresas.sql)
- [x] T010 [P] [US1] Implementar a modelagem e concatenação do CNPJ completo das filiais em [dbt_project/models/staging/stg_estabelecimentos.sql](file:///home/pontes/mds/dbt_project/models/staging/stg_estabelecimentos.sql)
- [x] T011 [P] [US1] Implementar a modelagem e tratamento do quadro societário em [dbt_project/models/staging/stg_socios.sql](file:///home/pontes/mds/dbt_project/models/staging/stg_socios.sql)
- [x] T012 [US1] Definir as validações básicas e testes de nulidade de staging no arquivo de esquema [dbt_project/models/staging/schema.yml](file:///home/pontes/mds/dbt_project/models/staging/schema.yml)
- [x] T013 [US1] Criar a mart dimensional de empresas e agregação de filiais ativas em [dbt_project/models/marts/dim_empresas.sql](file:///home/pontes/mds/dbt_project/models/marts/dim_empresas.sql) (depende de T009, T010)
- [x] T014 [P] [US1] Criar a mart de fatos históricos de abertura de estabelecimentos em [dbt_project/models/marts/fct_estabelecimentos.sql](file:///home/pontes/mds/dbt_project/models/marts/fct_estabelecimentos.sql) (depende de T010)
- [x] T015 [P] [US1] Desenvolver a tabela agregada de alta performance analítica em [dbt_project/models/marts/dm_cnpj_analytics.sql](file:///home/pontes/mds/dbt_project/models/marts/dm_cnpj_analytics.sql) (depende de T013, T014)
- [x] T016 [US1] Configurar os testes estruturados de chaves únicas e integridade relacional das marts em [dbt_project/models/marts/schema.yml](file:///home/pontes/mds/dbt_project/models/marts/schema.yml)

**Checkpoint**: User Story 1 completamente funcional, populada com dados analíticos reais e testada.

---

## Phase 4: User Story 2 - Teste de Estresse de Larga Escala (Priority: P2)

**Goal**: Criar um script gerador sintético de CNPJs massivos e estruturar a orquestração enxuta do Airflow 3 standalone com testes de carga e monitoramento.

**Independent Test**: Configurar o modo `SYNTHETIC`, disparar a geração de 20M+ de registros, rodar a DAG completa do Airflow 3 e verificar que o DuckDB processa os joins do dbt na OCI sem falhas e gerando os relatórios do Elementary.

### Implementation for User Story 2

- [x] T017 [US2] Desenvolver o script de sementeira e geração de dados Faker massivos em [bootstrap/seed_data.py](file:///home/pontes/mds/bootstrap/seed_data.py)
- [x] T018 [US2] Criar a query analítica pesada de window functions para estressar a memória de 24 GB em [dbt_project/models/marts/stress_test_ranking.sql](file:///home/pontes/mds/dbt_project/models/marts/stress_test_ranking.sql)
- [x] T019 [US2] Implementar a DAG do Airflow 3 usando TaskFlow API que coordena ingestão, dbt e compilação do relatório do Elementary em [airflow_project/dags/cnpj_pipeline.py](file:///home/pontes/mds/airflow_project/dags/cnpj_pipeline.py)

**Checkpoint**: O pipeline pode ser estressado e monitorado ponta a ponta de forma automatizada pelo Airflow.

---

## Phase 5: User Story 3 - Visualização Pública de Resultados (Priority: P3)

**Goal**: Desenvolver o dashboard analítico em Evidence.dev lendo o DuckDB local e configurar o Nginx para servi-lo na web de forma aberta a partir da OCI.

**Independent Test**: Compilar o dashboard com Evidence e testar se ele é servido de forma pública e ultra-rápida via porta HTTP no Nginx da Oracle VM.

### Implementation for User Story 3

- [x] T020 [US3] Estruturar as métricas, cartões de KPI e gráficos da página analítica em [evidence_project/pages/index.md](file:///home/pontes/mds/evidence_project/pages/index.md)
- [x] T021 [P] [US3] Escrever os SQLs analíticos de consulta do dashboard em [evidence_project/queries/cnpj_metrics.sql](file:///home/pontes/mds/evidence_project/queries/cnpj_metrics.sql)
- [x] T022 [US3] Configurar as diretivas de servidor web e caminhos do Nginx em [airflow_project/config/nginx.conf](file:///home/pontes/mds/airflow_project/config/nginx.conf)
- [x] T023 [US3] Criar o script CLI mestre integrado para builds e automações em [run_stack.py](file:///home/pontes/mds/run_stack.py)

**Checkpoint**: Visualização analítica pública e relatórios operacionais ativos de forma performática na nuvem da Oracle.

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Polimento estético, documentação final de portfólio e preparação de placeholders para a v2 (Dagster).

- [x] T024 [P] Atualizar a documentação do projeto detalhando o portfólio de ponta a ponta em [README.md](file:///home/pontes/mds/README.md)
- [x] T025 Criar os arquivos de placeholders de infraestrutura do Dagster em [dagster_project/assets.py](file:///home/pontes/mds/dagster_project/assets.py) e [dagster_project/definitions.py](file:///home/pontes/mds/dagster_project/definitions.py) para o próximo post (v2)
- [x] T026 Realizar a rodada final de testes e auditorias de qualidade descritas em [quickstart.md](file:///home/pontes/mds/specs/001-cnpj-data-stack/quickstart.md)

---

## Dependencies & Execution Order

### Phase Dependencies

* **Setup (Phase 1):** Inicia de imediato sem pré-requisitos.
* **Foundational (Phase 2):** Depende da conclusão do Setup. Bloqueia todas as demais entregas analíticas.
* **User Stories (Phases 3 a 5):** Rodam após a conclusão da Phase 2.
  * *Estratégia:* Desenvolvimento incremental: US1 (MVP) -> US2 (Automação e Carga) -> US3 (BI Público).
* **Polish (Phase N):** Roda ao final do desenvolvimento de todas as histórias.

### Parallel Opportunities

* Em **Phase 1**, as tarefas T002 e T003 de setup de ambiente rodam em paralelo.
* Em **Phase 2**, as configurações dbt (T006, T007) rodam em paralelo com o setup Postgres/Airflow.
* Em **Phase 3 (dbt)**, a modelagem de staging das três tabelas (T009, T010, T011) e suas marts (T013, T014, T015) podem ser programadas de forma paralela.

---

## Parallel Example: User Story 1

```bash
# Programar as tabelas staging paralelamente:
Model: "stg_empresas.sql" -> Tratamento de matriz
Model: "stg_estabelecimentos.sql" -> Tratamento de filiais
Model: "stg_socios.sql" -> Tratamento de QSA
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Concluir a Phase 1 (Ambiente virtual e UV).
2. Concluir a Phase 2 (Docker com Postgres e perfis analíticos dbt).
3. Concluir a Phase 3 (Modelagem completa real no dbt-duckdb).
4. **Validar MVP:** Rodar testes e compilação do DW físico e garantir integridade absoluta.
5. Iniciar os posts parciais de linhagem e modelagem.

### Incremental Delivery

* **Incremento 1:** Ingestão real populando DuckDB local via dbt (MVP).
* **Incremento 2:** Pipeline automatizada no Airflow 3 + Relatório interativo do Elementary + Gerador sintético de estresse de RAM.
* **Incremento 3:** Painel BI público compilado servido via Nginx na Oracle Cloud.
* **Incremento 4 (v2):** Introdução do orquestrador Dagster na v2 do repositório.
