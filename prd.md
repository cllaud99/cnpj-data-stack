# Product Requirements Document (PRD)
## Projeto: Stack de Dados Moderna (MDS) Local Completa para Portfólio & LinkedIn

Este documento define os requisitos e a arquitetura para subir uma **Stack de Dados Moderna (MDS) 100% Local**, projetada para ser executada em uma única máquina (via Docker e Python/UV) e servir de base para um post de alto impacto e engajamento no LinkedIn. 

O objetivo é demonstrar proficiência em engenharia de dados moderna, boas práticas de desenvolvimento (Analytics Engineering), orquestração declarativa, observabilidade e visualização de dados baseada em código (BI-as-Code).

---

## 1. Visão Geral e Objetivos

* **Objetivo Geral:** Construir e orquestrar um pipeline de dados ponta a ponta (End-to-End) utilizando as tecnologias mais quentes e eficientes do mercado de dados atual, rodando de forma leve e rápida localmente.
* **Objetivo de Marketing (LinkedIn):** Criar um post visualmente deslumbrante (com gráficos de linhagem, painéis modernos e relatórios de observabilidade) e tecnicamente robusto para atrair recrutadores e profissionais da área.
* **Foco Técnico:** Orquestração baseada em ativos (Software-Defined Assets), transformação robusta, qualidade de dados automatizada e BI moderno orientado a código.

---

## 2. Arquitetura de Dados (Mermaid)

O fluxo de dados segue a arquitetura moderna de ELT local:

```mermaid
flowchart LR
    subgraph Fontes ["1. Fontes de Dados (Docker)"]
        PG[(PostgreSQL DB)]
    end

    subgraph Orquestracao ["Orquestração & Governança (Dagster)"]
        DAG[Dagster Daemon & UI]
    end

    subgraph Armazenamento ["2. Ingestão & DW (DuckDB)"]
        ING[duckdb_postgres_scanner] --> DDB[(warehouse.duckdb)]
    end

    subgraph Transformacao ["3. Analytics Engineering (dbt)"]
        DBT[dbt-duckdb]
        STG[Staging Models] --> MRT[Marts / Analytics]
    end

    subgraph Qualidade ["4. Observabilidade & Qualidade"]
        ELEM[Elementary Data]
        CHECKS[Dagster Asset Checks]
    end

    subgraph Visualizacao ["5. Data Viz / BI-as-Code"]
        EVI[Evidence.dev Dashboard]
    end

    %% Relacionamentos de Fluxo
    PG -->|Ingestão Rápida| ING
    DDB --> DBT
    DBT --> STG
    STG --> MRT
    MRT -->|Query Direta| EVI
    
    %% Controle do Orquestrador
    DAG -.->|Orquestra & Monitora| PG
    DAG -.->|Executa & Captura Linhagem| DBT
    DAG -.->|Executa| CHECKS
    DBT -.->|Gera Métricas| ELEM
```

---

## 3. Componentes da Stack

Para garantir que a stack seja a **mais completa possível**, selecionamos componentes líderes em suas categorias que interagem de forma nativa:

| Camada | Tecnologia | Papel na Stack | Diferencial para o LinkedIn |
| :--- | :--- | :--- | :--- |
| **Fonte de Dados** | **PostgreSQL (Docker)** | Banco transacional (OLTP) rodando localmente com dados de e-commerce sintéticos realistas. | Demonstra uso de Docker e cenários reais de produção. |
| **Ingestão** | **DuckDB (postgres_scanner)** | Leitura ultra-rápida direto do Postgres e escrita no Data Warehouse local. | Ingestão moderna "zero-copy" e de baixíssima latência, sem overhead de JVM. |
| **Data Warehouse** | **DuckDB** | Nosso DW analítico (OLAP) local em arquivo único (`data/warehouse.duckdb`). | A tecnologia de dados mais comentada no LinkedIn atualmente pela sua velocidade e simplicidade. |
| **Transformação** | **dbt-core + dbt-duckdb** | Limpeza, modelagem dimensional (Star Schema) e regras de negócio. | Organização profissional do projeto (Staging/Marts), uso de macros e testes integrados. |
| **Orquestração** | **Dagster** | Orquestrador moderno baseado em ativos físicos (Software-Defined Assets) em vez de apenas tasks. | O lineage graph (grafo de linhagem) do Dagster é lindo para prints no LinkedIn e mostra maestria em engenharia moderna. |
| **Data Quality** | **dbt-tests & Dagster Asset Checks** | Testes de integridade, unicidade e regras de negócio em tempo de execução. | Mostra cuidado com governança de dados e garantia de qualidade (Data Quality). |
| **Observability** | **Elementary Data** | Monitoramento do dbt que gera relatórios HTML interativos e dashboards de saúde das tabelas. | O relatório interativo do Elementary deixa qualquer recrutador impressionado com a sua maturidade operacional. |
| **Visualização / BI** | **Evidence.dev** | BI baseado em Markdown + SQL (BI-as-Code) que compila para um site estático super veloz. | Fuja do óbvio (PowerBI/Metabase). O Evidence gera dashboards extremamente elegantes, dignos de produtos premium da Web. |

---

## 4. O Cenário de Negócios (E-Commerce)

Para o post fazer sentido, utilizaremos um cenário de negócios rico: um **E-commerce de Eletrônicos & Livros**.
O banco de dados de origem (Postgres) conterá 3 tabelas principais:
1. `raw_customers`: Cadastro de clientes com dados demográficos e data de criação.
2. `raw_orders`: Pedidos com status (paid, pending, returned, cancelled), ID do cliente e data do pedido.
3. `raw_payments`: Transações financeiras com método de pagamento (credit_card, pix, boleto) e valor pago.

### Modelo Dimensional Alvo (no DuckDB via dbt):
* **`dim_customers`**: Dados limpos de clientes enriquecidos com métricas agregadas (total de pedidos, ticket médio, valor total gasto - CLV).
* **`fct_orders`**: Pedidos consolidados com dados de pagamento acoplados, tempo de entrega e status limpos.
* **`dm_sales_performance`**: Data Mart agregando vendas diárias por categoria de cliente e método de pagamento para consumo direto do BI.

---

## 5. Estrutura de Diretórios Recomendada

Para manter o projeto limpo e seguindo padrões de nível de produção:

```text
mds/
├── .gitignore
├── README.md
├── pyproject.toml           # Dependências gerenciadas via UV
├── docker-compose.yml       # PostgreSQL de origem
├── run_stack.py             # Script master de execução de ponta a ponta
│
├── bootstrap/               # Scripts de setup inicial e semente de dados
│   ├── init_db.sql          # Criação das tabelas raw no Postgres
│   └── seed_data.py         # Script Python para gerar dados sintéticos ricos
│
├── dagster_project/         # Código do Orquestrador (Dagster)
│   ├── __init__.py
│   ├── assets.py            # Definição dos ativos (Ingestão & dbt)
│   └── definitions.py       # Configurações do Dagster
│
├── dbt_project/             # Código do Analytics Engineering (dbt)
│   ├── dbt_project.yml
│   ├── profiles.yml         # Configuração de conexão com o DuckDB
│   ├── models/
│   │   ├── staging/         # Limpeza e renomeação (stg_customers, etc)
│   │   └── marts/           # Modelagem dimensional (dim_customers, fct_orders)
│   └── tests/               # Testes customizados de regras de negócio
│
└── evidence_project/        # Código do Dashboard (Evidence.dev)
    ├── evidence.settings.json
    ├── pages/
    │   ├── index.md         # Dashboard Principal (Métricas Executivas)
    │   └── clientes.md      # Visão de CLV e comportamento
    └── queries/             # SQLs consumidos pelas páginas
```

---

## 6. Plano de Conteúdo para o LinkedIn (Como engajar)

Para extrair o máximo valor dessa stack no post do LinkedIn, sugerimos dividir a publicação em partes ou criar um post único tipo "Carrossel" contendo:

1. **Imagem 1: O "Gancho" (Hook):** "Montei uma Stack de Dados de nível enterprise rodando localmente na minha máquina com DuckDB, dbt, Dagster, Elementary e Evidence! 🚀"
2. **Imagem 2: O Grafo de Linhagem do Dagster:** Print da UI do Dagster mostrando as tabelas do Postgres integrando com o DuckDB e as transformações dbt rodando com Asset Checks verdes.
3. **Imagem 3: O Dashboard do Evidence:** Print do dashboard super limpo e elegante mostrando os KPIs de vendas e CLV.
4. **Imagem 4: O Relatório do Elementary:** Print da aba de testes do Elementary mostrando a qualidade de dados integrada de forma profissional.
5. **Texto explicativo:** 
   * Explicar o porquê de cada ferramenta (ex: DuckDB para velocidade, dbt para modelagem de engenharia, Dagster para controle baseado em ativos em vez de DAGs legadas).
   * Compartilhar o link do repositório no GitHub (super organizado com README).
   * Refletir sobre como a Engenharia de Analytics evoluiu para focar em código, reprodutibilidade e eficiência local.

---

## 7. Próximos Passos de Execução

1. **Subir o Postgres no Docker** e popular com o gerador de dados sintéticos (`seed_data.py`).
2. **Configurar o ambiente virtual com `uv`** instalando as dependências do Dagster, dbt-duckdb e Elementary.
3. **Escrever as transformações dbt** (`staging` e `marts`) conectadas ao DuckDB.
4. **Criar a orquestração no Dagster** para ler do Postgres e disparar o dbt de forma sequencial.
5. **Instalar o Evidence.dev** e criar o dashboard interativo consumindo o arquivo DuckDB.
6. **Gerar os relatórios do Elementary** para validação final de Data Quality.
