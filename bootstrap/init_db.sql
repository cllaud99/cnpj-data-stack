-- DDL para criação das tabelas RAW no banco de dados transacional de origem (PostgreSQL)

-- Dropar tabelas se já existirem
DROP TABLE IF EXISTS raw_socios CASCADE;
DROP TABLE IF EXISTS raw_estabelecimentos CASCADE;
DROP TABLE IF EXISTS raw_empresas CASCADE;

-- Criar tabela raw_empresas
CREATE TABLE raw_empresas (
    cnpj_basico VARCHAR(8) PRIMARY KEY,
    razao_social VARCHAR(255),
    natureza_juridica INTEGER,
    qualificacao_responsavel INTEGER,
    capital_social DECIMAL(18, 2),
    porte_empresa INTEGER
);

-- Criar tabela raw_estabelecimentos
CREATE TABLE raw_estabelecimentos (
    cnpj VARCHAR(14) PRIMARY KEY,
    cnpj_basico VARCHAR(8) REFERENCES raw_empresas(cnpj_basico),
    cnpj_ordem VARCHAR(4),
    cnpj_dv VARCHAR(2),
    identificador_matriz_filial INTEGER,
    nome_fantasia VARCHAR(255),
    situacao_cadastral INTEGER,
    data_situacao_cadastral DATE,
    data_inicio_atividade DATE,
    cnae_fiscal_principal VARCHAR(7),
    uf VARCHAR(2),
    municipio INTEGER
);

-- Criar tabela raw_socios
CREATE TABLE raw_socios (
    cnpj_basico VARCHAR(8) REFERENCES raw_empresas(cnpj_basico),
    identificador_socio INTEGER,
    nome_socio VARCHAR(255),
    cnpj_cpf_socio VARCHAR(14),
    qualificacao_socio INTEGER,
    PRIMARY KEY (cnpj_basico, nome_socio, qualificacao_socio)
);
