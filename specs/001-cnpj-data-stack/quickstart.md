# Quickstart Guide: CNPJ Data Stack

Este guia rápido explica como preparar o ambiente, subir os serviços e rodar o pipeline analítico de CNPJ localmente ou na nuvem da Oracle Cloud (OCI Always Free ARM VM).

---

## 1. Pré-requisitos do Sistema

* **Gerenciador de Pacotes Python:** `uv` (já instalado e configurado no sistema).
* **Infraestrutura:** `docker` e `docker-compose` instalados e ativos.
* **Rede (OCI Ingress Rules):** Portas abertas no Painel OCI:
  * Port `80` (Acesso público ao dashboard Evidence via Nginx).
  * Port `8080` (Acesso privado ao painel do Airflow, opcional).

---

## 2. Preparação do Ambiente & Instalação

1. **Instalar dependências Python locais usando UV:**
   O UV criará o ambiente virtual isolado `.venv` e instalará o Airflow 3, dbt e dependências em segundos:
   ```bash
   uv sync
   ```

2. **Ativar o ambiente virtual:**
   ```bash
   source .venv/bin/activate
   ```

---

## 3. Subindo a Infraestrutura (Postgres + Airflow)

1. **Construir e iniciar os containers no Docker:**
   ```bash
   docker compose up -d
   ```
   *Isso subirá:*
   * `postgres-source`: Banco de dados relacional transacional de CNPJs na porta `5432`.
   * `airflow-standalone`: Orquestrador consolidado na porta `8080`.

2. **Verificar os serviços ativos:**
   ```bash
   docker compose ps
   ```

---

## 4. Popular o Banco de Dados (Gerador de Carga / Ingestão)

1. **Inicializar as Tabelas Raw no Postgres:**
   ```bash
   docker exec -i postgres-source psql -U postgres -d postgres < bootstrap/init_db.sql
   ```

2. **Gerar dados sintéticos para o Teste de Estresse (Opcional - Modo Carga):**
   ```bash
   python bootstrap/seed_data.py --rows 10000000
   ```
   *(Este comando gera 10 milhões de registros faker realistas simulando o layout da Receita Federal).*

---

## 5. Rodando o Pipeline via Airflow (Fase 1)

1. **Acessar o Painel do Airflow:**
   Abra o navegador em `http://<seu-ip-da-oracle>:8080` (ou `http://localhost:8080`).
   *As credenciais padrão de standalone estarão printadas nos logs do container do Airflow:*
   ```bash
   docker compose logs airflow-standalone | grep -i password
   ```

2. **Disparar a DAG:**
   Ative a DAG `cnpj_pipeline`. Você pode rodar com a variável de ambiente `DATA_SOURCE = "SYNTHETIC"` para estressar a memória de 24 GB de RAM, ou `DATA_SOURCE = "REAL"` para puxar dados diretamente das fontes da web.

---

## 6. Compilação do BI & Configuração do Nginx (Evidence.dev)

1. **Compilar o site estático no Evidence:**
   O pipeline do Airflow faz isso automaticamente, mas você pode disparar manualmente para testar:
   ```bash
   cd evidence_project
   npm run build
   ```

2. **Servir via Nginx na OCI:**
   Instale o Nginx na sua VM e aponte a pasta `/var/www/html` ou crie uma rota para a pasta `/home/pontes/mds/evidence_project/build`.

3. **Verificar Acesso:**
   Acesse `http://<seu-ip-da-oracle>` direto no seu celular ou navegador sem precisar de nenhuma senha para ver o painel rodar instantaneamente em produção!
