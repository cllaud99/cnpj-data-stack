# Research Notes: CNPJ Data Stack

Este documento consolida as pesquisas técnicas, decisões arquiteturais e melhores práticas para a execução da Stack de Dados de CNPJ local e na OCI.

---

## 1. DuckDB HTTPFS para Arquivos ZIP de CNPJ
* **Decisão:** Usar a extensão `httpfs` do DuckDB para ler os arquivos CSV diretamente de URLs públicas contidas dentro de arquivos `.zip`.
* **Como funciona:**
  ```sql
  INSTALL httpfs;
  LOAD httpfs;
  SELECT * FROM read_csv('https://dadosabertos.rfb.gov.br/CNPJ/Estabelecimentos0.zip', 
      header=True, 
      delim=';', 
      compression='zip');
  ```
* **Racional:** Evita o download prévio e descompactação de arquivos brutos que somados ultrapassam 40 GB. O DuckDB processa em streaming consumindo apenas a banda necessária e gravando de forma colunar e comprimida diretamente no `warehouse.duckdb`.
* **Alternativas consideradas:** Download via script Python + `zipfile` para descompactar em disco rígido antes de ler. Rejeitado pelo alto consumo de armazenamento SSD local e lentidão operacional.

---

## 2. Airflow 3 Standalone no Docker (Baixo Uso de RAM)
* **Decisão:** Rodar o Airflow 3 consolidado em modo `standalone` em um único container leve com banco de metadados SQLite.
* **Como funciona:**
  Subiremos um container baseado na imagem oficial `apache/airflow:latest` (compatível com ARM64 para rodar perfeitamente na OCI Ampere) executando o comando entrypoint `airflow standalone`. Este comando inicia o scheduler, o webserver e o triggerer em threads controladas dentro do mesmo processo.
* **Racional:** O compose clássico de produção do Airflow requer CeleryWorkers, Redis, Postgres dedicado e consome mais de 3 GB de RAM ocioso. O modo standalone SQLite reduz o overhead ocioso para cerca de **400 MB a 600 MB de RAM**, preservando toda a potência da VM de 24 GB de RAM livre para processar os dados massivos.
* **Alternativas consideradas:** Docker Compose multi-servidor clássico do Airflow (rejeitado por alto consumo de RAM ociosa); Dagster local (ótima opção, mas selecionada especificamente como a Fase 2/v2 do projeto).

---

## 3. Elementary Data integrado ao dbt-duckdb
* **Decisão:** Instalar o pacote dbt `elementary` e usar a CLI `edr monitor report` para coletar testes em tempo de execução no arquivo do DuckDB.
* **Como funciona:**
  O dbt cria um schema separado no arquivo analítico local (ex: `warehouse.duckdb.elementary`). Como o arquivo DuckDB suporta conexões de processos simultâneos em modo de leitura (mas escrita única por processo), a DAG executará:
  1. `dbt run` e `dbt test` (escreve no DuckDB e grava metadados e histórico de testes do Elementary).
  2. `edr monitor report --project-dir dbt_project --profiles-dir dbt_project` (lê os metadados gerados e compila em `data/observability_report.html`).
* **Racional:** O Elementary fornece a melhor visualização open-source de testes analíticos do mercado de forma totalmente gratuita, rodando nativamente no arquivo do DuckDB sem necessitar de SaaS pagos.
* **Alternativas consideradas:** SODA Core (ótimo, mas exige escrever especificações de teste duplicadas fora do dbt. O Elementary aproveita 100% os testes nativos do dbt).

---

## 4. Evidence.dev + Nginx na OCI Ampere (ARM64)
* **Decisão:** Usar a CLI do Evidence para compilar o dashboard analítico em HTML estático Svelte de altíssima velocidade e usar o **Nginx** local na OCI para expor na porta `80`.
* **Como funciona:**
  Sempre que as transformações analíticas concluírem, a DAG do Airflow dispara:
  ```bash
  npm run sources
  npm run build
  ```
  Isso gera uma pasta estática em `evidence_project/build/`. O arquivo de configuração do Nginx na OCI estará configurado para servir este diretório diretamente:
  ```nginx
  server {
      listen 80;
      server_name localhost;
      location / {
          root /home/pontes/mds/evidence_project/build;
          index index.html;
      }
  }
  ```
* **Racional:** O site estático servido pelo Nginx carrega instantaneamente para usuários do LinkedIn (sem lag de queries dinâmicas) e consome quase 0% de CPU/RAM na VM da OCI, tornando a aplicação pública altamente performática e resiliente.
* **Alternativas consideradas:** Streamlit (Python interativo). Rejeitado porque o Streamlit executa queries dinâmicas em tempo real que exigiriam manter uma conexão ativa de escrita/leitura com o DuckDB para cada usuário que acessar o site na internet, gerando lentidão e riscos de travamento de arquivo do banco DuckDB.
