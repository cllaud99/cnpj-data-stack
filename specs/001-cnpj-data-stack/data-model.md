# Data Model Specification: CNPJ Data Stack

Este documento especifica o esquema físico, relacionamentos, tipos de dados, regras de validação e modelagem dimensional (Star Schema) no DW DuckDB.

---

## 1. Modelo de Origem (PostgreSQL / RAW Lakehouse)

As tabelas de origem simulam as colunas oficiais publicadas pela Receita Federal para dados de CNPJ.

### `raw_empresas`
* **Descrição:** Dados cadastrais básicos de cada empresa matriz.
* **Esquema:**
  * `cnpj_basico` (VARCHAR(8), Primary Key): Identificador de 8 dígitos de raiz do CNPJ.
  * `razao_social` (VARCHAR): Nome empresarial legal registrado.
  * `natureza_juridica` (INTEGER): Código numérico da natureza jurídica (ex: 2062 para LTDA).
  * `qualificacao_responsavel` (INTEGER): Código do cargo do responsável legal.
  * `capital_social` (DECIMAL(18,2)): Capital social declarado da empresa.
  * `porte_empresa` (INTEGER): Código de porte (Microempresa, EPP, Médio/Grande).

### `raw_estabelecimentos`
* **Descrição:** Filiais físicas e dados demográficos operacionais.
* **Esquema:**
  * `cnpj` (VARCHAR(14), Primary Key): CNPJ completo com 14 dígitos.
  * `cnpj_basico` (VARCHAR(8), Foreign Key -> raw_empresas): Relacionamento com a raiz.
  * `cnpj_ordem` (VARCHAR(4)): Número de ordem da filial (ex: 0001).
  * `cnpj_dv` (VARCHAR(2)): Dígitos verificadores do CNPJ.
  * `identificador_matriz_filial` (INTEGER): 1 para Matriz, 2 para Filial.
  * `nome_fantasia` (VARCHAR): Nome comercial.
  * `situacao_cadastral` (INTEGER): Código de situação (2 = Ativa, 8 = Baixada).
  * `data_situacao_cadastral` (DATE): Data da última mudança de situação cadastral.
  * `data_inicio_atividade` (DATE): Data de abertura do estabelecimento.
  * `cnae_fiscal_principal` (VARCHAR): Código CNAE principal de atividade econômica.
  * `uf` (VARCHAR(2)): Sigla da Unidade Federativa da federação (estado).
  * `municipio` (INTEGER): Código IBGE do município.

### `raw_socios`
* **Descrição:** Quadro de Sócios e Administradores (QSA).
* **Esquema:**
  * `cnpj_basico` (VARCHAR(8), Foreign Key -> raw_empresas): Relacionamento com a raiz.
  * `identificador_socio` (INTEGER): 1 = Pessoa Jurídica, 2 = Pessoa Física, 3 = Estrangeiro.
  * `nome_socio` (VARCHAR): Nome completo do sócio.
  * `cnpj_cpf_socio` (VARCHAR): CPF ou CNPJ mascarado do sócio.
  * `qualificacao_socio` (INTEGER): Código de qualificação societária (ex: 49 = Sócio-Administrador).

---

## 2. Camada dbt Staging (`staging`)

A camada staging efetua limpeza simples, renomeação de colunas e coerção estrita de tipos no DuckDB.

* **`stg_empresas`**:
  * Remove espaços em branco das Razões Sociais.
  * Trata capitais sociais nulos substituindo por `0.00`.
  * Filtra registros corrompidos com CNPJ básico inválido (não contendo 8 caracteres numéricos).
* **`stg_estabelecimentos`**:
  * Reconstrói o CNPJ completo de 14 dígitos concatenando `cnpj_basico`, `cnpj_ordem` e `cnpj_dv` e garante que tenha exatamente 14 caracteres.
  * Converte a coluna `uf` para maiúsculo estrito.
  * Converte códigos de situação cadastral para nomes legíveis (`Ativa`, `Baixada`, `Suspensa`).
* **`stg_socios`**:
  * Mascara nomes nulos ou desnecessários.
  * Padroniza tipos numéricos.

---

## 3. Camada dbt Marts (Modelo Dimensional Star Schema)

As marts criam tabelas prontas para consumo imediato do BI no Evidence, otimizando queries analíticas complexas.

```mermaid
erDiagram
    dim_empresas ||--o{ fct_estabelecimentos : "possui um ou mais"
    dim_socios }o--|| dim_empresas : "pertence a"
    dm_cnpj_analytics }o--|| fct_estabelecimentos : "agrega"

    dim_empresas {
        varchar cnpj_basico PK
        varchar razao_social
        varchar natureza_juridica_descricao
        decimal capital_social
        varchar porte_descricao
        integer total_filiais_ativas
    }

    fct_estabelecimentos {
        varchar cnpj PK
        varchar cnpj_basico FK
        varchar tipo_estabelecimento "Matriz / Filial"
        varchar nome_fantasia
        varchar situacao_cadastral
        date data_abertura
        varchar uf
        varchar cnae_principal_codigo
        varchar cnae_principal_descricao
        integer tempo_vida_anos
    }

    dim_socios {
        varchar cnpj_basico FK
        varchar tipo_socio
        varchar nome_socio
        varchar cargo_socio
    }

    dm_cnpj_analytics {
        integer ano_abertura
        varchar uf
        varchar cnae_principal_descricao
        integer total_aberturas
        decimal capital_social_medio
    }
```

### `dim_empresas`
* **Campos:** `cnpj_basico` (PK), `razao_social`, `natureza_juridica_descricao`, `capital_social`, `porte_descricao`, `total_filiais_ativas`.
* **Regras de Negócio:** Calcula em tempo de execução o total de filiais ativas pertencentes àquela empresa matriz e decodifica os inteiros de natureza jurídica e porte para strings amigáveis.

### `fct_estabelecimentos`
* **Campos:** `cnpj` (PK), `cnpj_basico` (FK), `tipo_estabelecimento`, `nome_fantasia`, `situacao_cadastral`, `data_abertura`, `uf`, `cnae_principal_codigo`, `cnae_principal_descricao`, `tempo_vida_anos`.
* **Regras de Negócio:** Calcula a idade da empresa em anos a partir da data de abertura. Associa a descrição da CNAE com base em uma tabela dimensional estática de CNAEs.

### `dm_cnpj_analytics` (Data Mart Consolidado)
* **Campos:** `ano_abertura`, `uf`, `cnae_principal_descricao`, `total_aberturas`, `capital_social_medio`.
* **Regras de Negócio:** Agrupamento analítico pré-calculado contendo o histórico anual de novas aberturas mapeadas por estado e setor para servir o dashboard estático do Evidence de forma ultra-veloz.

---

## 4. Regras de Qualidade & Validação (dbt Tests)

Para garantir integridade analítica absoluta:

| Tabela | Campo | Tipo de Teste | Objetivo |
| :--- | :--- | :--- | :--- |
| `stg_estabelecimentos` | `cnpj` | `unique` & `not_null` | Chave primária física do estabelecimento. |
| `stg_estabelecimentos` | `cnpj` | `relationships` -> `stg_empresas` | Integridade relacional de filiais com suas matrizes. |
| `stg_estabelecimentos` | `uf` | `accepted_values` | Apenas as 27 siglas de estados brasileiros válidas são aceitas. |
| `fct_estabelecimentos` | `data_abertura` | Teste customizado | Garantir que nenhuma data de abertura seja futura (> data atual). |
| `dim_empresas` | `capital_social` | Teste customizado | Garantir que o capital social seja maior ou igual a zero. |
