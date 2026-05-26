# Implementation Plan: CNPJ Data Stack

**Branch**: `001-cnpj-data-stack` | **Date**: 2026-05-25 | **Spec**: [spec.md](file:///home/pontes/mds/specs/001-cnpj-data-stack/spec.md)
**Input**: Feature specification from `/specs/001-cnpj-data-stack/spec.md`

## Summary

O objetivo deste projeto é construir e implantar uma **Stack de Dados Moderna (MDS) Local & OCI** de alta volumetria focada na base pública de CNPJs da Receita Federal. O pipeline de dados fará a ingestão em lote nas modalidades Real (baixando os arquivos zipados diretamente da web via HTTPFS) e Sintética (gerando de 20M a 50M de registros realistas com Faker para estresse de hardware), persistirá no banco analítico DuckDB, efetuará transformações dimensionais (Kimball Star Schema) com dbt-core, monitorará a saúde com observabilidade avançada via Elementary e exibirá os resultados em um dashboard interativo público hospedado na nuvem Oracle (OCI Free Tier Ampere ARM) usando Evidence.dev compilado e servido via Nginx. Todo o processo será orquestrado usando o Airflow 3 standalone em container único para poupar RAM.

## Technical Context

**Language/Version**: Python >=3.12  
**Primary Dependencies**: `apache-airflow`, `dbt-core`, `dbt-duckdb`, `duckdb`, `faker`, `pandas`, `elementary-data`, `@evidence-dev/duckdb`, `nginx`  
**Storage**: DuckDB (`data/warehouse.duckdb` como DW analítico), PostgreSQL (Docker - Fonte OLTP de origem)  
**Testing**: `dbt test` (validando integridade relacional), `elementary` (observabilidade e logs de qualidade)  
**Target Platform**: Oracle Cloud Infrastructure (OCI Always Free ARM VM, 4 cores, 24 GB RAM, Ubuntu Linux)  
**Project Type**: Data Pipeline / Analytics Stack  
**Performance Goals**: Processamento e modelagem fim a fim de 20M+ de registros em menos de 10 minutos na VM da OCI.  
**Constraints**: Pegada de memória ociosa do Airflow standalone menor que 800 MB de RAM.  
**Scale/Scope**: Carga analítica stress-test de 20M a 50M de linhas de CNPJs. Dashboard público aberto sem autenticação.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

O projeto adere aos princípios de simplicidade operacional, reprodutibilidade baseada em código e local-first:
* **YAGNI & Eficiência local:** Uso do DuckDB para eliminar custos/overhead de bancos analíticos pesados.
* **Declarative / Code-first:** dbt para transformações de dados em SQL com controle de versão e testes.
* **Orquestração Enxuta:** Uso do Airflow standalone para economizar RAM.
* **Observabilidade nativa:** Elementary monitora diretamente os testes estruturados do dbt.

*Status:* **APROVADO** (Nenhuma violação aos princípios constitucionais de dados detectada).

## Project Structure

### Documentation (this feature)

```text
specs/001-cnpj-data-stack/
├── plan.md              # Este arquivo (Plano de Implementação)
├── research.md          # Resultados de pesquisa (Fase 0)
├── data-model.md        # Especificações do Modelo de Dados (Fase 1)
└── quickstart.md        # Instruções rápidas de execução (Fase 1)
```

### Source Code (repository root)

```text
bootstrap/
├── init_db.sql          # Estrutura do PostgreSQL de origem
└── seed_data.py         # Script gerador de dados Faker

dbt_project/             # Modelos analíticos dbt Core
├── dbt_project.yml
├── profiles.yml         # Conexão DuckDB
├── packages.yml         # Elementary import
└── models/
    ├── staging/         # Limpeza e padronização (stg_*)
    └── marts/           # Dimensões e Fatos analíticos (dim_*, fct_*)

airflow_project/         # Orquestrador Airflow 3
├── dags/
│   └── cnpj_pipeline.py # DAG TaskFlow API principal
└── config/

dagster_project/         # [Fase 2] Placeholder estrutural
├── assets.py
└── definitions.py

evidence_project/        # BI-as-Code (Evidence.dev)
├── pages/
│   └── index.md         # Dashboard de visualização
└── queries/

docker-compose.yml       # postgres-source + airflow-standalone
pyproject.toml           # Gerenciamento via UV
```

**Structure Decision**: A estrutura modular separa explicitamente a lógica de modelagem analítica (dbt), orquestração (Airflow/Dagster), visualização (Evidence) e infraestrutura (docker-compose). Isso garante o desacoplamento arquitetural completo de cada componente.

## Complexity Tracking

Nenhuma violação aos princípios constitucionais. O uso de dois orquestradores (Fase 1: Airflow e Fase 2: Dagster) foi explicitamente modelado de forma isolada e desacoplada da lógica do pipeline (`dbt` e `ingestion`), justificando o design de dois módulos estruturados.
