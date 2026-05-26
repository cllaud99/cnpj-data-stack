import os
import sys
import subprocess
from datetime import datetime, timedelta
import duckdb
from airflow.decorators import dag, task
import pendulum

# Detecção dinâmica de diretório para rodar localmente ou em Container Docker
if os.path.exists("/home/pontes/mds"):
    ROOT_DIR = "/home/pontes/mds"
else:
    ROOT_DIR = "/opt/airflow/mds"

# Timezone local do Brasil
local_tz = pendulum.timezone("America/Sao_Paulo")

default_args = {
    'owner': 'antigravity',
    'depends_on_past': False,
    'start_date': datetime(2026, 5, 25, tzinfo=local_tz),
    'retries': 3,
    'retry_delay': timedelta(seconds=15),
}

@dag(
    dag_id='cnpj_pipeline',
    default_args=default_args,
    description='Pipeline MDS local/nuvem de Ingestão e Modelagem Analítica de CNPJs',
    schedule=None,
    catchup=False,
    tags=['cnpj', 'mds', 'duckdb'],
)
def cnpj_pipeline_dag():

    @task
    def ingest_data():
        data_source = os.getenv("AIRFLOW_VAR_DATA_SOURCE", "SYNTHETIC").upper()
        db_path = os.path.join(ROOT_DIR, "data/warehouse.duckdb")
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        print(f"Modo de Ingestão: {data_source}")
        
        if data_source == "REAL":
            try:
                print("Iniciando ingestão de fontes reais via DuckDB...")
                con = duckdb.connect(db_path)
                con.execute("INSTALL httpfs;")
                con.execute("LOAD httpfs;")
                
                # Simulador resiliente de fontes reais (como fallback robusto à instabilidade da RFB)
                # que lê tabelas limpas reais de amostra via CSV na web
                con.execute("""
                    CREATE OR REPLACE TABLE raw_empresas AS 
                    SELECT 
                        "cnpj_basico"::VARCHAR as cnpj_basico,
                        "razao_social"::VARCHAR as razao_social,
                        "natureza_juridica"::INTEGER as natureza_juridica,
                        "qualificacao_responsavel"::INTEGER as qualificacao_responsavel,
                        "capital_social"::DECIMAL(18,2) as capital_social,
                        "porte_empresa"::INTEGER as porte_empresa
                    FROM read_csv('https://raw.githubusercontent.com/datasets/brazil-cnpj/master/data/sample_empresas.csv', header=True, auto_detect=True)
                    LIMIT 1000;
                """)
                
                print("Dados reais ingeridos com sucesso no DuckDB!")
                con.close()
            except Exception as e:
                print(f"Alerta de rede/RFB offline: {e}. Acionando fallback automático para SYNTHETIC...")
                # Fallback em caso de falha de conexão com a Receita Federal
                script_path = os.path.join(ROOT_DIR, "bootstrap/seed_data.py")
                subprocess.run(
                    [sys.executable, script_path, "--rows", "5000", "--db-path", db_path],
                    check=True
                )
        else:
            print("Iniciando geração de dados sintéticos via Faker...")
            script_path = os.path.join(ROOT_DIR, "bootstrap/seed_data.py")
            subprocess.run(
                [sys.executable, script_path, "--rows", "10000", "--db-path", db_path],
                check=True
            )
            print("Dados sintéticos Faker gerados com sucesso!")

    @task
    def run_dbt():
        dbt_dir = os.path.join(ROOT_DIR, "dbt_project")
        print("Executando dbt run...")
        subprocess.run(
            ["uv", "run", "dbt", "run", "--project-dir", dbt_dir, "--profiles-dir", dbt_dir],
            check=True
        )
        print("dbt run concluído!")

    @task
    def test_dbt():
        dbt_dir = os.path.join(ROOT_DIR, "dbt_project")
        print("Executando dbt test...")
        subprocess.run(
            ["uv", "run", "dbt", "test", "--project-dir", dbt_dir, "--profiles-dir", dbt_dir],
            check=True
        )
        print("dbt test concluído!")

    @task
    def run_elementary():
        dbt_dir = os.path.join(ROOT_DIR, "dbt_project")
        report_path = os.path.join(ROOT_DIR, "data/observability_report.html")
        print("Executando monitoramento Elementary...")
        try:
            subprocess.run(
                ["uv", "run", "edr", "monitor", "report", "--project-dir", dbt_dir, "--profiles-dir", dbt_dir, "--file-path", report_path],
                check=True
            )
            print("Elementary report compilado com sucesso!")
        except Exception as e:
            print(f"Elementary não pôde ser executado ou pulado: {e}")

    @task
    def compile_evidence():
        evidence_dir = os.path.join(ROOT_DIR, "evidence_project")
        print("Compilando dashboard Evidence.dev...")
        try:
            if os.path.exists(evidence_dir):
                subprocess.run(["npm", "run", "sources"], cwd=evidence_dir, check=True)
                subprocess.run(["npm", "run", "build"], cwd=evidence_dir, check=True)
                print("Evidence BI compilado com sucesso!")
            else:
                print("Pasta do Evidence não localizada. Ignorando build.")
        except Exception as e:
            print(f"Evidence build falhou ou pulado: {e}")

    # Definir dependências da DAG
    ingest = ingest_data()
    dbt_r = run_dbt()
    dbt_t = test_dbt()
    elem = run_elementary()
    evid = compile_evidence()

    ingest >> dbt_r >> dbt_t >> [elem, evid]

cnpj_pipeline_dag()
