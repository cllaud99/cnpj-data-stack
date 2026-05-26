# 🏢 Modern Data Stack (MDS) - CNPJ Data Stack

[![dbt Version](https://img.shields.io/badge/dbt-1.11+-orange.svg)](https://github.com/dbt-labs/dbt-core)
[![Airflow Version](https://img.shields.io/badge/Airflow-3.2.1+-blue.svg)](https://airflow.apache.org/)
[![DuckDB Version](https://img.shields.io/badge/DuckDB-1.5.3+-green.svg)](https://duckdb.org/)
[![Observability](https://img.shields.io/badge/Elementary-0.23.4-brightgreen.svg)](https://elementary-data.com/)
[![BI-as-Code](https://img.shields.io/badge/Evidence-Svelte-purple.svg)](https://evidence.dev/)

Este repositório contém a implementação completa de uma **Modern Data Stack (MDS) Local & OCI** de alta volumetria projetada para processar, modelar e visualizar dados públicos de CNPJ da Receita Federal do Brasil.

O projeto foi desenhado sob os pilares de **local-first development**, **simplicidade operacional (YAGNI)** e **resiliência corporativa**, garantindo alta performance analítica com custo ocioso de nuvem próximo a zero.

---

## 🏗️ Arquitetura de Dados

A arquitetura do pipeline segue a filosofia de desacoplamento completo entre a camada de ingestão/transformação, orquestração e visualização:

```mermaid
graph TD
    subgraph Fontes de Dados [Origens / Ingestão]
        A1[Web RFB - ZIPs] -->|HTTPFS Stream| B[DuckDB Raw Lakehouse]
        A2[Faker Synthetics] -->|Fast Appender| B
    end

    subgraph Armazenamento & Modelagem [dbt-duckdb]
        B -->|stg_empresas| C1[staging]
        B -->|stg_estabelecimentos| C2[staging]
        B -->|stg_socios| C3[staging]
        
        C1 & C2 & C3 -->|Star Schema| D1[(dim_empresas)]
        C1 & C2 & C3 -->|Star Schema| D2[(fct_estabelecimentos)]
        C1 & C2 & C3 -->|Star Schema| D3[(dim_socios)]
        
        D1 & D2 -->|Consolidação| E[(dm_cnpj_analytics)]
        D1 & D2 & D3 -->|Hardware Stress| F[(stress_test_ranking)]
    end

    subgraph Orquestração & Observabilidade
        G[Airflow 3 Standalone] -->|Orquestra DAG| A1 & A2 & B
        H[Elementary Data] -->|Monitora dbt tests| I[observability_report.html]
    end

    subgraph BI-as-Code & Web Server
        E -->|DuckDB queries| J[Evidence.dev static compiler]
        J -->|Build HTML/Svelte| K[Nginx Web Server]
        I -->|Alias /observability| K
    end
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bfb,stroke:#333,stroke-width:2px
```

---

## ⚙️ Stack Tecnológica

* **Orquestrador:** Airflow 3 Standalone (SQLite backend - consumo de RAM menor que 500 MB)
* **Banco de Dados Analítico:** DuckDB (DW local-first colunar)
* **Engine de Transformação:** dbt-core & dbt-duckdb (arquitetura Star Schema Kimball)
* **Gerenciador de Dependências:** `uv` (rebuild de venv ultra-rápido em segundos)
* **Observabilidade:** Elementary Data (coleta e relatórios HTML de testes de qualidade)
* **Dashboard BI:** Evidence.dev (BI-as-Code estático em HTML/Svelte servido via Nginx)
* **Servidor Web:** Nginx (Dashboard exposto em `/` e Relatório do Elementary em `/observability`)
* **Infraestrutura:** Docker Compose (localmente) e VM ARM Always Free (Oracle Cloud)

---

## 📐 Modelo Dimensional (Kimball Star Schema)

As marts de dados analíticos foram estruturadas seguindo a modelagem dimensional clássica de Ralph Kimball:

* **`dim_empresas`**: Contém atributos corporativos decodificados das matrizes (natureza jurídica, porte) e agrega métricas pré-calculadas (ex: contagem de filiais ativas).
* **`fct_estabelecimentos`**: Tabela fatos mapeando filiais operacionais, calculando a idade (tempo de vida em anos) do estabelecimento e decodificando atividades econômicas principais (CNAE).
* **`dim_socios`**: Tabela dimensional do quadro societário decodificando tipos de sócios e qualificações.
* **`dm_cnpj_analytics`**: Tabela agregada otimizada agrupando aberturas anuais por setor e UF para visualização ultra-rápida do dashboard do Evidence.

---

## 🚀 Como Executar Localmente

### 1. Preparar o Ambiente Virtual

O gerenciador de dependências `uv` irá sincronizar e configurar o interpretador Python 3.12 de forma automatizada:

```bash
# Sincronizar o ambiente virtual e dependências
uv sync

# Ativar o ambiente virtual
source .venv/bin/activate
```

### 2. Subir a Infraestrutura (PostgreSQL & Airflow)

```bash
docker compose up -d
```

### 3. Rodar o Pipeline via CLI Mestre

Criamos um script CLI mestre unificado (`run_stack.py`) que gerencia todas as fases de forma rápida:

```bash
# Ajuda da CLI
python run_stack.py --help

# Executar o pipeline de ponta a ponta (seed, dbt run, dbt test, elementary, evidence)
python run_stack.py --all --rows 10000
```

---

## 🔍 Resiliência & Testes de Qualidade

* **Ingestão Resiliente:** A DAG principal no Airflow suporta chaveamento inteligente de fontes via `AIRFLOW_VAR_DATA_SOURCE`. Em caso de instabilidade dos servidores da Receita Federal no modo `REAL`, o pipeline aciona automaticamente um fallback resiliente para gerar dados sintéticos Faker.
* **Testes Estruturados:** Conta com 26 validações automáticas no dbt (`dbt test`) englobando chaves únicas, não nulas, integridade referencial de chaves estrangeiras, valores aceitos de UF e regras customizadas (ex: data de abertura no passado e capitais sociais não negativos).

---

## 🌐 Implantação na Nuvem (Nginx OCI)

A stack foi otimizada para rodar na VM ARM Ampere de 24 GB de RAM Always Free na Oracle Cloud. O arquivo de configuração `/airflow_project/config/nginx.conf` gerencia as rotas públicas de visualização:

- `http://<IP-DA-VM>`: Dashboard interativo Evidence.dev estático de alta velocidade (FCP < 1.5s).
- `http://<IP-DA-VM>/observability`: Painel completo de observabilidade de dados gerado pelo Elementary.
