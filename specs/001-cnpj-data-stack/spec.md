# Feature Specification: CNPJ Data Stack

**Feature Branch**: `001-cnpj-data-stack`  
**Created**: 2026-05-25  
**Status**: Draft  
**Input**: User description: "Criar uma stack de dados moderna local e na Oracle Cloud (OCI) para processamento em lote da base de dados de CNPJs usando PostgreSQL no Docker, DuckDB como Data Warehouse, dbt-core para modelagem dimensional, Airflow 3 standalone como orquestrador, Elementary para observabilidade e Evidence.dev para o dashboard de BI."

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Processamento Analítico Real (Priority: P1)

Como Analytics Engineer, eu quero que o pipeline extraia e modele a base de CNPJ real diretamente das fontes oficiais brasileiras para que eu possa gerar análises de mercado autênticas sem lidar com processos manuais de download e descompactação de gigabytes de arquivos.

**Why this priority**: Este é o fluxo de dados principal de produção do projeto, provendo a base real de inteligência analítica.

**Independent Test**: Pode ser testado ativando a flag `DATA_SOURCE = "REAL"` no Airflow e verificando se os ZIPs de estabelecimentos/empresas são consumidos diretamente da internet para o DuckDB e modelados com sucesso.

**Acceptance Scenarios**:

1. **Given** que o banco PostgreSQL transacional de origem contém as tabelas DDL corretas, **When** a pipeline é acionada no modo `REAL`, **Then** o DuckDB faz a leitura do ZIP via HTTP e popula a tabela de estabelecimentos limpa com 100% de sucesso.
2. **Given** as tabelas staging populadas, **When** o comando `dbt run` é disparado, **Then** as tabelas dimensionais (`dim_empresas`, `fct_estabelecimentos`) são geradas fisicamente no arquivo `warehouse.duckdb`.

---

### User Story 2 - Teste de Estresse de Larga Escala (Priority: P2)

Como Engenheiro de Dados, eu quero gerar dinamicamente entre 20 e 50 milhões de registros sintéticos no formato oficial do CNPJ e rodar transformações analíticas pesadas (joins, window functions) para colocar a instância de 24 GB de RAM da Oracle Cloud à prova e medir a performance sob carga severa.

**Why this priority**: Permite demonstrar habilidades em testes de estresse, benchmarks de processamento analítico local e gerenciamento avançado de memória.

**Independent Test**: Pode ser testado ativando a flag `DATA_SOURCE = "SYNTHETIC"` no Airflow e verificando os tempos de materialização das marts e a saturação controlada de CPU/RAM.

**Acceptance Scenarios**:

1. **Given** a flag `SYNTHETIC` ativada, **When** o pipeline de bootstrap é disparado, **Then** são inseridos de forma performática 20M+ de registros em conformidade exata com o schema da Receita Federal.
2. **Given** 20M+ de registros ingeridos no DuckDB, **When** o dbt executa as marts com joins complexos e ordenações, **Then** a transformação conclui com sucesso utilizando o paralelismo de CPU sem estourar o limite de 24 GB de RAM.

---

### User Story 3 - Visualização Pública de Resultados (Priority: P3)

Como recrutador ou profissional da área, eu quero acessar uma URL pública (IP da VM na OCI) e interagir com gráficos analíticos modernos, mapas de distribuição e telemetria de performance da pipeline de dados, de forma instantânea e sem barreiras de login.

**Why this priority**: É a vitrine do projeto (BI-as-Code portátil) que atrai o engajamento direto e a validação do portfólio no LinkedIn.

**Independent Test**: Pode ser testado abrindo o navegador no IP público e porta HTTP mapeada no servidor Nginx da OCI e navegando pelas páginas estáticas geradas pelo Evidence.

**Acceptance Scenarios**:

1. **Given** a conclusão bem-sucedida das transformações do dbt, **When** a compilação do Evidence é acionada, **Then** o servidor Nginx disponibiliza de imediato a página `index.html` estática atualizada.
2. **Given** a visualização do painel no navegador, **When** o usuário clica nas métricas e filtros, **Then** os gráficos respondem instantaneamente sem latências de rede ou dependência de queries dinâmicas no banco.

---

### Edge Cases

* **Queda ou lentidão severa dos servidores do Governo (Modo REAL):** O pipeline no Airflow deve disparar alertas amigáveis e re-tentativas (retries) automáticas controladas antes de falhar formalmente, permitindo chaveamento manual para o modo sintético em caso de indisponibilidade persistente.
* **Gargalo de I/O em disco temporário (spill-to-disk):** Caso a geração de dados fakes ultrapasse a RAM física disponível na instância OCI, o DuckDB deve gerenciar a partição temporária em disco mantendo o processamento ativo sem corromper o arquivo `.duckdb` final.

---

## Requirements *(mandatory)*

### Functional Requirements

* **FR-001**: O sistema MUST suportar um seletor dinâmico (`DATA_SOURCE = "REAL" / "SYNTHETIC"`) configurável nas variáveis de ambiente da DAG do Airflow.
* **FR-002**: A camada de ingestão MUST utilizar a extensão `httpfs` do DuckDB para processar arquivos CSV zipados de forma direta por fluxo (stream), sem a necessidade de baixar e descompactar fisicamente dezenas de gigabytes de dados no disco local.
* **FR-003**: O gerador de dados sintéticos MUST simular o layout de colunas oficial da Receita Federal para que as transformações dbt rodem transparentemente sob qualquer tipo de fonte.
* **FR-004**: O pipeline MUST ser estruturado com dbt-core e dbt-duckdb para modular as tabelas na arquitetura analítica (Staging → Marts).
* **FR-005**: O pipeline MUST executar testes dbt integrados (`dbt test`) para verificar chaves únicas e não nulas nas dimensões críticas.
* **FR-006**: O orquestrador Airflow MUST rodar em modo standalone consolidado para minimizar seu consumo de RAM a menos de 800 MB de RAM ativa.
* **FR-007**: O sistema MUST gerar relatórios interativos HTML com Elementary Data após cada execução de teste de qualidade de dados.
* **FR-008**: O BI MUST compilar páginas estáticas baseadas em Markdown e SQL (BI-as-Code via Evidence.dev) e disponibilizá-las via servidor web Nginx na instância da OCI.

### Key Entities *(include if feature involves data)*

* **Empresas (Dimensão)**: Representa a raiz jurídica da organização no Brasil.
  * *Atributos chave*: `cnpj_basico` (8 dígitos, ID de relacionamento), `razao_social`, `natureza_juridica`, `capital_social` (precisão decimal de capital investido).
* **Estabelecimentos (Fato/Dimensão)**: Representa cada filial física operacional ou matriz ativa/inativa.
  * *Atributos chave*: `cnpj` (14 dígitos completo, chave única), `cnpj_basico` (join com Empresas), `uf` (Sigla do Estado), `situacao_cadastral` (Ativa, Baixada), `data_abertura` (data cronológica), `cnae` (Atividade econômica principal).
* **Sócios (Relacionamento)**: Detalha a composição societária das organizações.
  * *Atributos chave*: `cnpj_basico`, `tipo_socio` (Pessoa física ou jurídica), `nome_socio`, `qualificacao_socio`.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

* **SC-001**: A pipeline completa (ingestão e transformações dbt) com carga pesada de estresse (20M+ de linhas sintéticas) MUST rodar em menos de 10 minutos na VM Always Free de 24 GB de RAM na Oracle Cloud.
* **SC-002**: O consumo de memória RAM ociosa do orquestrador Airflow standalone na OCI MUST manter-se abaixo de 800 MB de RAM constante.
* **SC-003**: O dashboard analítico compilado estaticamente via Evidence e servido pelo Nginx MUST ter tempo de carregamento inicial (First Contentful Paint) menor que 1.5 segundos para os visualizadores públicos da internet.
* **SC-004**: 100% das chaves primárias e integridades referenciais descritas nas marts dbt MUST ser validadas e monitoradas com relatórios verdes capturados pelo Elementary Data.

---

## Assumptions

* **A-001**: O usuário possui acesso de administrador à sua instância Always Free da Oracle Cloud (OCI ARM Ampere) e capacidade de abrir portas de rede (como 80/8080) nas regras de segurança do OCI Ingress.
* **A-002**: O gerenciador de pacotes rápido `uv` será usado para a criação simplificada e ágil do ambiente de execução de dependências locais de Python.
* **A-003**: O desenvolvimento inicial e testes locais são facilitados por um ambiente Linux compatível (Ubuntu/WSL).
* **A-004**: A orquestração do Dagster (Fase 2) terá suas pastas de estrutura mantidas vazias ou com placeholders iniciais para preservar o isolamento simples do escopo da Fase 1 (Airflow 3).
