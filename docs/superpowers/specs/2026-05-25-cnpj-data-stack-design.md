# Design Document: Stack de Dados Moderna (MDS) Local & OCI para CNPJ
**Data:** 25 de Maio de 2026  
**Autor:** Antigravity & pontes  
**Status:** Aprovado em Brainstorming (Fase 1: Airflow 3 + DuckDB + dbt + Elementary + Evidence)  
**Objetivo:** Construir um pipeline de dados analítico moderno rodando em uma instância Always Free da Oracle Cloud (OCI) de 24 GB de RAM, gerando um portfólio altamente visual e compartilhável para o LinkedIn.

---

## 1. Arquitetura do Sistema e Fluxo de Dados

A arquitetura do pipeline unificado (Abordagem A) foi desenhada para operar de forma desacoplada de orquestradores e com suporte a dados reais e sintéticos.

```mermaid
flowchart TD
    subgraph Origens ["1. Fontes de Dados (Docker / Web)"]
        PG[(PostgreSQL DB)]
        WEB[RFB Open Data ZIPs]
    end

    subgraph Orquestrador ["Orquestração (Airflow 3)"]
        AF[Airflow Standalone Daemon]
    end

    subgraph Ingestao ["2. Ingestão Inteligente"]
        GEN[Fake Data Generator]
        HTTPFS[DuckDB httpfs Scanner]
    end

    subgraph Armazenamento ["3. Data Warehouse (DuckDB)"]
        DDB[(warehouse.duckdb)]
    end

    subgraph Analytics ["4. Transformação & Qualidade (dbt)"]
        DBT[dbt-core + dbt-duckdb]
        STG[Staging Models]
        MRT[Marts Models]
        ELEM[Elementary Data Package]
    end

    subgraph BI ["5. Visualização Pública"]
        EVI[Evidence.dev static compilation]
        NGINX[Nginx Web Server]
    end

    %% Fluxos de dados
    PG -->|Leitura Real| HTTPFS
    WEB -->|Leitura Real ZIP| HTTPFS
    GEN -->|Leitura Sintética Stress| HTTPFS
    HTTPFS -->|Gravação física| DDB
    DDB --> DBT
    DBT --> STG
    STG --> MRT
    MRT --> ELEM
    MRT -->|Query direta local| EVI
    EVI -->|Compila HTML estático| NGINX
    
    %% Controle
    AF -.->|TaskFlow CLI| GEN
    AF -.->|TaskFlow CLI| DBT
    AF -.->|Trigger EDR CLI| ELEM
    AF -.->|Trigger Build| EVI
```

---

## 2. Divisão de Fases e Orquestradores

Para viabilizar um desenvolvimento ágil e criar conteúdos sequenciais de alta relevância (posts em série):

* **Fase 1 (Atual - Post 1 no LinkedIn):** Foco total no **Airflow 3+** operando no modo enxuto `standalone` na instância da OCI.
* **Fase 2 (Futura - Post 2 no LinkedIn):** Migração/Duplicação da orquestração para o **Dagster (Software-Defined Assets)**, aproveitando exatamente as mesmas tabelas físicas e transformações dbt criadas na Fase 1.
* **Estrutura de Pastas:** O repositório conterá diretórios reservados para ambas as ferramentas desde o início, mantendo o design limpo e desacoplado.

---

## 3. Modelo e Volume de Dados (CNPJ)

O projeto processará as tabelas públicas da Receita Federal baseadas no formato oficial de dados abertos.

### Tabelas Raw (Origem):
1. **`raw_empresas`**: Dados cadastrais da matriz das empresas (CNPJ Básico, Razão Social, Natureza Jurídica, Capital Social).
2. **`raw_estabelecimentos`**: Filiais e dados geográficos/operacionais (CNPJ Básico + Ordem + DV, Matriz/Filial, Situação Cadastral, Data de Abertura, UF, CNAE Principal).
3. **`raw_socios`**: Composição societária (CNPJ Básico, Tipo de Sócio, Nome do Sócio, CPF/CNPJ mascarado).

### Modelagem dbt (Destino):
* **Camada Staging:** Limpeza de nulos, tipagem estrita de dados de CNPJ, formatação de capital social como valor de precisão numérica e padronização das siglas de estados (UF).
* **Camada Marts (Star Schema):**
  * `dim_empresas`: Dados das empresas consolidados com informações consolidadas de capital social.
  * `fct_estabelecimentos`: Fato principal rastreando cada filial aberta, sua localização, atividade econômica principal e tempo de vida ativo.
  * `dm_cnpj_analytics`: Tabela de agregação final consolidando estatísticas de aberturas de empresas por ano, estado e setor econômico, servindo de base de alta velocidade para o BI.

### Stress-Test (24 GB RAM):
O script gerador sintético (`seed_data.py`) será parametrizado para opcionalmente gerar de **20.000.000 a 50.000.000 de linhas** na tabela de estabelecimentos, forçando joins de tabelas hash massivos no DuckDB durante a execução das marts para medir tempos de resposta reais da VM da OCI.

---

## 4. Camadas de Visualização e Observabilidade

### Observabilidade (Elementary Data)
* Um relatório de integridade (`report.html`) será gerado na pasta `data/` após as rodadas do dbt. Ele exibirá:
  * Histórico de tempo de compilação de cada modelo.
  * Painel de testes do dbt (unicidade, integridade referencial, e testes de formato).
  * Volumetria histórica gerada.

### Visualização (Evidence.dev)
* O dashboard de BI analítico será construído sob os conceitos de *BI-as-Code* (Markdown + SQL).
* **Hospedagem Pública:** O Evidence compilará em arquivos HTML estáticos na VM da OCI, que serão servidos de forma pública pelo servidor web **Nginx** na porta padrão HTTP.
* **Layout Premium:**
  * Painel resumido com KPIs de empresas ativas, capital social total nacional e regional.
  * Gráficos interativos modernos (evolução histórica de abertura de empresas, setores econômicos dominantes).
  * Painel de Benchmark do DuckDB: Uma seção exibindo a telemetria do teste de performance da VM OCI 24GB.

---

## 5. Estrutura de Diretórios Final

```text
mds/
├── pyproject.toml           # Dependências Python gerenciadas via UV
├── docker-compose.yml       # PostgreSQL (Source) + Airflow 3 standalone
├── run_stack.py             # Script CLI master
│
├── bootstrap/
│   ├── init_db.sql          # DDL para criação das tabelas Raw no Postgres
│   └── seed_data.py         # Script gerador de dados sintéticos massivos
│
├── dbt_project/             # Analytics Engineering (dbt Core)
│   ├── dbt_project.yml
│   ├── profiles.yml         # Perfil apontando para o DuckDB local
│   ├── models/
│   │   ├── staging/         # stg_empresas.sql, stg_estabelecimentos.sql, stg_socios.sql
│   │   └── marts/           # dim_empresas.sql, fct_estabelecimentos.sql, dm_cnpj_analytics.sql
│   └── packages.yml         # Inclusão do elementary-data
│
├── dagster_project/         # [Fase 2] Espaço reservado para o orquestrador Dagster
│   ├── assets.py
│   └── definitions.py
│
├── airflow_project/         # [Fase 1] Espaço do orquestrador Airflow 3
│   ├── dags/
│   │   └── cnpj_pipeline.py # DAG TaskFlow API rodando Ingestão, dbt e EDR reports
│   └── config/
│
└── evidence_project/        # BI-as-Code
    ├── evidence.settings.json
    ├── pages/
    │   └── index.md         # Painel analítico de CNPJs
    └── queries/
```
